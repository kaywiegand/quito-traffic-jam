from collections import namedtuple

import wgnd as wg

# City bounds from the assignment (docs/info.md): only trips inside this box are
# considered relevant for the prediction. Previously in a separate utils module
# that held nothing else anyone used.
CityBounds = namedtuple("CityBounds", ["name", "lat_min", "lat_max", "lon_min", "lon_max"])
QUITO = CityBounds("Quito", -0.4, 0.05, -78.6, -78.3)


def get_logic_outlier_mask(df, min_dist=1500, max_wait=600):
    """
    Markiert statistische Ausreißer basierend auf der Logik:
    Kurze Distanz (< 1.5km) bei gleichzeitig extrem hoher Wartezeit (> 10 Min).
    
    Diese Werte sind physikalisch möglich (z.B. Totalsperrung), aber für das 
    Modell schwer zu lernen, da sie das normale Rauschen massiv übertönen.
    """
    mask_short_dist = df['distance_m'] < min_dist
    mask_extreme_wait = df['wait_sec'] > max_wait
    
    return mask_short_dist & mask_extreme_wait

def get_invalid_geo_mask(df):
    """Gibt True für Zeilen außerhalb der Stadtgrenzen zurück."""
    mask_pickup = (
        df['pickup_latitude'].between(QUITO.lat_min, QUITO.lat_max) &
        df['pickup_longitude'].between(QUITO.lon_min, QUITO.lon_max)
    )
    mask_dropoff = (
        df['dropoff_latitude'].between(QUITO.lat_min, QUITO.lat_max) &
        df['dropoff_longitude'].between(QUITO.lon_min, QUITO.lon_max)
    )
    # Wir wollen die Ungültigen, also invertieren wir die gültige Schnittmenge
    return ~(mask_pickup & mask_dropoff)

def get_invalid_speed_mask(df):
    """Berechnet Geschwindigkeit und markiert physikalisch unplausible Werte."""
    # Beispiel-Logik: Distanz / Zeit. Achtung: trip_estimated muss > 0 sein
    # Wir nehmen hier km/h zur besseren Greifbarkeit
    speed_kmh = (df['distance_m'] / 1000) / (df['trip_estimated'] / 3600)
    # Schwelle bewusst bei 120 und nicht beim Tempolimit der Aufgabe (50 km/h
    # Stadt, 70 km/h Richtung Flughafen): speed_kmh ist die GEPLANTE
    # Geschwindigkeit aus distance_m / trip_estimated, keine gefahrene. Sie
    # streut durch Routen- und Schaetzfehler nach oben. Bei 120 fallen 2 von
    # 15.657 Zeilen weg, bei 50 waeren es 488 -- also 3 % plausibler Fahrten,
    # nur weil die Planung optimistisch war. Die Regel faengt Messfehler ab,
    # nicht Regelverstoesse.
    mask_too_fast = speed_kmh > 120
    mask_too_slow = speed_kmh < 1   # Stillstand oder Fehler
    return mask_too_fast | mask_too_slow

def get_invalid_time_mask(df, min_seconds=1):
    """
    Markiert ungültige Zeitwerte.
    Standard: Alles <= 0 Sekunden ist ein Fehler.
    """
    return df['trip_estimated'] < min_seconds

def get_invalid_dist_mask(df, min_meters=100):
    """
    Markiert Fahrten, die zu kurz sind.
    Standard: Alles unter 100m wird als Fehlmessung/Abbruch gewertet.
    """
    return df['distance_m'] < min_meters


def clean_data(df, drop_cols=True):
    """Führt alle Cleaning-Schritte modular durch."""
    # 1. Initiale Kopie
    df_clean = df.copy()
    
    # 2. Masken abrufen (basierend auf der Kopie)
    mask_fail_geo   = get_invalid_geo_mask(df_clean)
    mask_fail_time  = get_invalid_time_mask(df_clean, min_seconds=1)
    mask_fail_dist  = get_invalid_dist_mask(df_clean, min_meters=100)
    mask_fail_speed = get_invalid_speed_mask(df_clean)
    
    # Kombinierter Filter für Zeilen-Fails
    any_fail = mask_fail_geo | mask_fail_time | mask_fail_speed | mask_fail_dist
    
    # 3. ZEILEN-REINIGUNG (Fails entfernen)
    df_clean = df_clean[~any_fail].copy()
    
    # 4. DUPLIKATE ENTFERNEN
    cnt_before_dupes = df_clean.shape[0]
    df_clean = df_clean.drop_duplicates()
    cnt_after_dupes = df_clean.shape[0]
    cnt_dupes_found = cnt_before_dupes - cnt_after_dupes

    # 5. SPALTEN-REINIGUNG
    if drop_cols:
        to_drop = ['store_and_fwd_flag']
        df_clean = df_clean.drop(columns=to_drop, errors='ignore')

    # --- Reporting ---
    wg.print_header(f"Cleaning Report")
    print()
    
    wg.print_title("Fails Count (Rows)")
    print(f"Geo-Fails:       {mask_fail_geo.sum():>5}")
    print(f"Time-Fails:      {mask_fail_time.sum():>5}")
    print(f"Distance-Fails:  {mask_fail_dist.sum():>5}")
    print(f"Speed-Fails:     {mask_fail_speed.sum():>5}")
    print(f"Duplicates:      {cnt_dupes_found:>5}")

    wg.print_title("Columns")
    print(f"Updated count:     {df_clean.shape[1]}")
    print(f"Updated names:")
    print('   - ' + '\n   - '.join(df_clean.columns))
    
    cnt_raw = df.shape[0]
    cnt_new = df_clean.shape[0]
    cnt_dif = cnt_raw - cnt_new
    pct_remaining = (cnt_new / cnt_raw) * 100

    wg.print_title("Summary Stats")
    print(f"Initial rows:     {cnt_raw}")
    print(f"Updated rows:     {cnt_new}")
    print(f"Total removed:    {cnt_dif}")
    print(f"Retention Rate:   {pct_remaining:.2f}%")
    print(f"Churn Rate:       {(100-pct_remaining):.2f}%")
    print()
    wg.print_footer()
    
    # Hier war der Fehler: Du musst df_clean zurückgeben!
    return df_clean

