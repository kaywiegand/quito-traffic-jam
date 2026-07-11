import pandas as pd
import numpy as np
import wgnd as wg 
from sklearn.cluster import KMeans
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# --- EVALUATION ---

def evaluate_with_cross_val(model, X, y):
    """
    Führt eine 5-fache Kreuzvalidierung inkl. Skalierung durch.
    Nutzt MAE als robuste Metrik gegen Stau-Ausreißer.
    """
    pipe = Pipeline([
        ('scaler', StandardScaler()), 
        ('regressor', model)
    ])
    
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(pipe, X, y, cv=kf, scoring='neg_mean_absolute_error')
    
    mae_mean = -scores.mean()
    print(f"Cross-Validated MAE: {mae_mean:.2f} (+/- {scores.std():.2f})")
    return mae_mean

# --- HILFSFUNKTIONEN (INTERNAL) ---

def haversine_distance(lat1, lon1, lat2, lon2):
    """Berechnet die Entfernung in km (Luftlinie) zwischen zwei Punkten."""
    R = 6371.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dlambda/2)**2
    return R * 2 * np.arcsin(np.sqrt(a))

def get_detailed_direction(lat_diff, lon_diff):
    """Extrahiert die Fahrtrichtung als einer von 8 Sektoren (Windrose)."""
    if abs(lat_diff) < 0.001 and abs(lon_diff) < 0.001: 
        return 'Short'
    angle = np.degrees(np.arctan2(lat_diff, lon_diff)) % 360
    directions = ['E', 'NE', 'N', 'NW', 'W', 'SW', 'S', 'SE']
    return directions[int((angle + 22.5) % 360 // 45)]

# --- FEATURE MODULE ---

def add_temporal_features(df):
    """Zeit-Logik: Peaks, Wochentage und Saisonalität."""
    df = df.copy()
    dt = pd.to_datetime(df['pickup_datetime'])
    
    df['hour'] = dt.dt.hour
    df['day_of_week'] = dt.dt.dayofweek
    df['month'] = dt.dt.month
    
    df['is_midday_peak'] = (df['hour'] == 12).astype(int)
    df['is_morning_low'] = (df['hour'] == 10).astype(int)
    df['is_rushhour'] = df['hour'].isin([7, 8, 9, 16, 17, 18]).astype(int)
    
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    df['is_rainy_season'] = df['month'].isin([10, 11, 12, 1, 2, 3, 4, 5]).astype(int)
    df['is_summer_holiday'] = df['month'].isin([7, 8]).astype(int)
    
    return df

def add_spatial_features(df, n_clusters=15):
    """Raum-Logik: Zentrum-Distanz, Airport-OHE, Windrose und Clustering."""
    df = df.copy()
    
    # 1. Distanz zum Stadtzentrum
    uio_center_lat, uio_center_lon = -0.2202, -78.5121
    df['dist_to_center'] = haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 
                                              uio_center_lat, uio_center_lon)
    
    # 2. Erweiterte Airport-Logik mit One-Hot-Encoding
    def is_in_airport_zone(lat, lon):
        return (-0.15 < lat < -0.10) and (-78.38 < lon < -78.33)
    
    df['airport_type'] = 'City'
    mask_from = df.apply(lambda r: is_in_airport_zone(r['pickup_latitude'], r['pickup_longitude']), axis=1)
    mask_to = df.apply(lambda r: is_in_airport_zone(r['dropoff_latitude'], r['dropoff_longitude']), axis=1)
    
    df.loc[mask_from, 'airport_type'] = 'From Airport'
    df.loc[mask_to, 'airport_type'] = 'To Airport'
    
    # OHE für Airport erzeugen
    airport_dummies = pd.get_dummies(df['airport_type'], prefix='airport', dtype=int)
    df = pd.concat([df, airport_dummies], axis=1)
    df['is_airport_trip'] = (mask_from | mask_to).astype(int)
    
    # 3. Fahrtrichtung (Windrose)
    df['delta_lat'] = df['dropoff_latitude'] - df['pickup_latitude']
    df['delta_lon'] = df['dropoff_longitude'] - df['pickup_longitude']
    df['direction_8'] = df.apply(lambda r: get_detailed_direction(r['delta_lat'], r['delta_lon']), axis=1)
    
    # 4. Geografisches Clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df['pickup_cluster'] = kmeans.fit_predict(df[['pickup_latitude', 'pickup_longitude']])
    
    return df

def add_derived_physics(df):
    """Physikalische Einheiten und Geschwindigkeits-Proxies."""
    df = df.copy()
    df['distance_km'] = df['distance_m'] / 1000.0
    
    safe_time = df['trip_estimated'].replace(0, np.nan)
    df['est_speed_kmh'] = (df['distance_km'] / (safe_time / 3600)).clip(0, 100)
    df['est_speed_kmh'] = df['est_speed_kmh'].fillna(df['est_speed_kmh'].median())
    df['planned_efficiency'] = df['distance_m'] / (safe_time + 1)
    
    return df

def add_interaction_features(df):
    """Kombiniert Raum- und Zeit-Signale."""
    df = df.copy()
    df['weighted_rush_dist'] = df['distance_km'] * df['is_rushhour']
    df['center_impact_score'] = df['distance_km'] / (df['dist_to_center'] + 0.1)
    return df

def add_vendor_features(df):
    """One-Hot-Encoding für vendor_id."""
    df = df.copy()
    df['vendor_id'] = df['vendor_id'].astype(str)
    vendor_dummies = pd.get_dummies(df['vendor_id'], prefix='vendor', dtype=int)
    df = pd.concat([df, vendor_dummies], axis=1)
    return df

# --- PIPELINE STEPS ---

def engineer_features(df, n_clusters=15, print_status=True):
    """SCHRITT 1: Anreicherung."""
    if print_status:
        wg.print_title('Starting Feature Engineering...')
    df_eng = df.copy()
    
    df_eng = add_temporal_features(df_eng)
    df_eng = add_spatial_features(df_eng, n_clusters=n_clusters)
    df_eng = add_derived_physics(df_eng)
    df_eng = add_interaction_features(df_eng)
    df_eng = add_vendor_features(df_eng)
    
    if print_status:
        print(f"Features enriched. Final Count: {df_eng.shape[1]}")
    return df_eng

def cleanup_features(df, features_to_keep=None, print_status=True):
    """SCHRITT 2: Finaler Filter. Entfernt Text-Spalten nach OHE."""
    if print_status:
        wg.print_title('Starting Feature Cleanup...')
    df = df.copy()
    
    cols_to_drop = [
        'pickup_datetime', 
        'store_and_fwd_flag', 
        'delta_lat', 'delta_lon',
        'distance_m' # Wir nutzen distance_km
    ]
    
    # Automatischer Drop der Text-Spalten nach OHE
    if any(col.startswith('vendor_') for col in df.columns):
        cols_to_drop.append('vendor_id')
    if any(col.startswith('airport_') for col in df.columns):
        cols_to_drop.append('airport_type')
    
    # direction_8 bleibt vorerst für Analyse, außer es wird explizit gefiltert
    df = df.drop(columns=[c for c in cols_to_drop if c in df.columns], errors='ignore')

    if features_to_keep is not None:
        existing_cols = [c for c in features_to_keep if c in df.columns]
        df = df[existing_cols]
        
    if print_status:
        print(f"Cleanup finished. Final Feature Count: {df.shape[1]}")
        print(f"Features: {list(df.columns)}")
        
    return df