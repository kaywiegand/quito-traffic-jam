import pandas as pd
import numpy as np
import wgnd as wg 





def evaluate_with_cross_val(model, X, y):
    # Wir definieren eine Pipeline: Erst Skalieren, dann Modell
    # (PCA könnten wir hier optional als Zwischenschritt einbauen)
    pipe = Pipeline([
        ('scaler', StandardScaler()), 
        ('regressor', model)
    ])
    
    # 5-fache Kreuzvalidierung
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(pipe, X, y, cv=kf, scoring='neg_mean_absolute_error')
    
    mae_mean = -scores.mean()
    print(f"Cross-Validated MAE: {mae_mean:.2f} (+/- {scores.std():.2f})")
    return mae_mean




# --- HILFSFUNKTIONEN ---


def add_interaction_features(df):
    """Kombiniert Raum und Zeit zu relativen Signalen (Staudichte)."""
    df = df.copy()
    
    # 1. Congestion Proxy: Wie 'langsam' plant das System die Fahrt?
    # (Kombination aus geschätzter Zeit und Distanz)
    # Ein niedriger Wert deutet auf erwarteten dichten Verkehr hin.
    safe_time = df['trip_estimated'].replace(0, np.nan)
    df['planned_efficiency'] = df['distance_m'] / safe_time
    df['planned_efficiency'] = df['planned_efficiency'].fillna(df['planned_efficiency'].median())
    
    # 2. Peak-Distance Interaction
    # 5km am Mittag sind "schlimmer" als 5km nachts.
    df['weighted_peak_dist'] = df['distance_m'] * df['is_midday_peak']
    
    # 3. Center-Proximity Weighting
    # Je näher am Zentrum UND je länger die Strecke, desto höher das wait_sec Risiko.
    # (Invertierte Distanz: 1/dist_to_center)
    df['center_impact_score'] = df['distance_km'] / (df['dist_to_center'] + 0.1)
    
    return df


def haversine_distance(lat1, lon1, lat2, lon2):
    """Berechnet die Entfernung in km (Luftlinie)."""
    R = 6371.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dlambda/2)**2
    return R * 2 * np.arcsin(np.sqrt(a))

def add_avg_speed_feature(df):
    # Berechnung: Geschwindigkeit = Weg / Zeit
    # Wir nutzen trip_estimated (Sekunden) und distance_m
    # Um Division durch Null zu vermeiden, addieren wir 1 Sekunde
    df['avg_estimated_speed'] = df['distance_m'] / (df['trip_estimated'] + 1)
    
    # Optional: Haversine Distanz (Luftlinie) hinzufügen, falls noch nicht geschehen
    # df['haversine_dist_km'] = ... 
    
    return df

# --- MODULE ---

def cleanup_features(df, features_to_keep=None):
    """
    Finaler Filterschritt: Entfernt Hilfsvariablen und Redundanzen.
    """
    df = df.copy()
    
    # 1. Spalten, die wir für Berechnungen brauchten, aber NICHT ins Modell sollen:
    # 'month', 'hour' etc. sind jetzt in den binären Flags (is_midday_peak etc.) enthalten.
    # 'trip_estimated' fliegt raus wegen 0.91 Korrelation zu distance_m.
    cols_to_drop = [
        'pickup_datetime', 
        'vendor_id', 
        'store_and_fwd_flag'
        #'trip_estimated', 
        #'month', 
        #'hour', 
        #'day_of_week'
        #,
        #'pickup_latitude', 'pickup_longitude', # Koordinaten sind jetzt in 'dist_to_center'
        #'dropoff_latitude', 'dropoff_longitude'
    ]
    
    df = df.drop(columns=[c for c in cols_to_drop if c in df.columns], errors='ignore')

    # 2. Whitelist-Filterung (Falls du im Notebook eine Liste definierst)
    if features_to_keep is not None:
        # Sicherstellen, dass nur existierende Spalten gefiltert werden
        existing_cols = [c for c in features_to_keep if c in df.columns]
        df = df[existing_cols]
        
    return df
    
def add_temporal_features(df):
    """Zeit-Logik: 12-Uhr-Peak, 10-Uhr-Loch und Saisonalität."""
    df = df.copy()
    dt = pd.to_datetime(df['pickup_datetime'])
    
    df['hour'] = dt.dt.hour
    df['day_of_week'] = dt.dt.dayofweek
    df['month'] = dt.dt.month
    
    # Erkenntnis: Peak um 12:00 Uhr
    df['is_midday_peak'] = (df['hour'] == 12).astype(int)
    
    # Erkenntnis: Minimum um 10:00 Uhr
    df['is_morning_low'] = (df['hour'] == 10).astype(int)
    
    # Wochenende & Saison (Regenzeit Okt-Mai laut Szenario)
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    df['is_rainy_season'] = df['month'].isin([10, 11, 12, 1, 2, 3, 4, 5]).astype(int)
    df['is_summer_holiday'] = df['month'].isin([7, 8]).astype(int)
    
    return df

def add_spatial_features(df):
    """Raum-Logik: Distanz zum Zentrum und Flughafen-Check."""
    df = df.copy()
    
    # 1. Distanz zum Stadtzentrum (Plaza Grande, Quito)
    uio_center_lat, uio_center_lon = -0.2202, -78.5121
    df['dist_to_center'] = haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 
                                              uio_center_lat, uio_center_lon)
    
    # 2. Flughafen Quito (UIO) Check
    uio_airport_lat, uio_airport_lon = -0.125, -78.358
    dist_to_uio = haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 
                                     uio_airport_lat, uio_airport_lon)
    df['is_airport_trip'] = (dist_to_uio < 2.0).astype(int)
    
    # 3. Luftlinie der Fahrt
    df['haversine_dist_km'] = haversine_distance(df['pickup_latitude'], df['pickup_longitude'],
                                                 df['dropoff_latitude'], df['dropoff_longitude'])
    return df

def add_derived_physics(df):
    """Physikalische Einheiten und Geschwindigkeiten."""
    df = df.copy()
    
    # Umrechnung in km
    df['distance_km'] = df['distance_m'] / 1000
    
    # Geschwindigkeits-Feature (wichtiges Signal, aber trip_estimated wird später gedroppt)
    # Division durch Null vermeiden
    safe_time = df['trip_estimated'].replace(0, np.nan)
    df['estimated_speed_kmh'] = df['distance_km'] / (safe_time / 3600)
    df['estimated_speed_kmh'] = df['estimated_speed_kmh'].fillna(df['estimated_speed_kmh'].median())
    
    return df

# --- HAUPTFUNKTION (ORCHESTRIERUNG) ---

def engineer_features(df, features_to_keep=None):
    """
    Orchestriert das Feature Engineering und gibt einen Report aus.
    """
    # --- REPORT: INITIAL ---
    wg.print_title('Initial Features:')
    print(f"Count: {df.shape[1]}")
    print(" - " + "\n - ".join(df.columns))
    wg.print_seperator()

    df_eng = df.copy()
    
    # 1. Module aufrufen
    df_eng = add_temporal_features(df_eng)
    df_eng = add_spatial_features(df_eng)
    df_eng = add_derived_physics(df_eng)
    df_eng = add_interaction_features(df_eng)
    df_eng = add_avg_speed_feature(df_eng)
    
    # 2. Finaler Filter-Schritt (Cleanup)
    #df_final = cleanup_features(df_eng, features_to_keep=features_to_keep)
    
    df_final = df_eng
    
    # --- REPORT: FINAL ---
    wg.print_title('Enriched & Cleaned Features (Final):')
    print(f"Count: {df_final.shape[1]}")
    print(" - " + "\n - ".join(df_final.columns))
    wg.print_seperator()
    print("\n") # Abstand für die nächste Zelle
    
    return df_final