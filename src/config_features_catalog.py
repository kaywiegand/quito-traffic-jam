"""
Zentraler Feature-Baukasten für Quito-Taxi.
Strukturiert nach logischen Bausteinen (Hypothesen).
"""

# --- 1. DIE BAUSTEINE (ATOMARE GRUPPEN) ---

# Hypothese: Die Basis-Physik (Zeit/Weg) erklärt den Großteil.
BLOCK_PHYSICS = ['distance_km', 'trip_estimated']

# Hypothese: Es gibt tägliche/stündliche Pendler-Muster.
BLOCK_TEMPORAL_DAILY = ['hour', 'day_of_week', 'is_weekend', 'is_rushhour']

# Hypothese: Regenzeit und Ferien verändern das Verkehrsaufkommen.
BLOCK_TEMPORAL_SEASONAL = ['month', 'is_rainy_season', 'is_summer_holiday']

# Hypothese: Bestimmte Viertel und Richtungen sind chronisch verstopft.
BLOCK_SPATIAL_CITY = ['dist_to_center', 'pickup_cluster', 'direction_deg']

# Hypothese: Der Flughafen folgt einer völlig eigenen Logik.
BLOCK_SPATIAL_AIRPORT = ['is_airport_pickup', 'is_airport_dropoff', 'is_airport_trip']

# Hypothese: Die berechnete Fließgeschwindigkeit ist der beste Stau-Proxy.
BLOCK_TRAFFIC_SPEED = ['estimated_speed_kmh', 'planned_efficiency', 'center_impact_score']

# Hypothese: Verschiedene Anbieter haben unterschiedliche Abwicklungszeiten.
BLOCK_VENDOR = ['vendor_Quito', 'vendor_Quito Cabify Lite', 'vendor_Quito Cabify Executive']


# --- 2. DER EXPERIMENT-KATALOG (ZUSAMMENGESETZTE MENÜS) ---

features_catalog = {
    # Nur die nackte Physik (Baseline)
    "baseline_pure": BLOCK_PHYSICS,

    # Physik + Zeit-Muster
    "model_time_aware": BLOCK_PHYSICS + BLOCK_TEMPORAL_DAILY,

    # Physik + Geografische Zonen
    "model_geo_aware": BLOCK_PHYSICS + BLOCK_SPATIAL_CITY + BLOCK_SPATIAL_AIRPORT,

    # Der "Speed-Expert" (Fokus auf Effizienz-Features)
    "model_efficiency_expert": BLOCK_PHYSICS + BLOCK_TRAFFIC_SPEED,

    # --- CHAMPION SETS ---

    # "The Sharp Predictor": Fokus auf Geo-Intelligenz und Geschwindigkeit
    "champion_geo_speed": (
        ['distance_km', 'estimated_speed_kmh'] + 
        BLOCK_SPATIAL_CITY + 
        BLOCK_SPATIAL_AIRPORT + 
        ['is_rushhour']
    ),

    # "The Everything Model": Alle logischen Bausteine kombiniert
    "champion_all_in": (
        BLOCK_PHYSICS + 
        BLOCK_TEMPORAL_DAILY + 
        BLOCK_TEMPORAL_SEASONAL + 
        BLOCK_SPATIAL_CITY + 
        BLOCK_SPATIAL_AIRPORT + 
        BLOCK_TRAFFIC_SPEED + 
        BLOCK_VENDOR
    ),

    # 1. Urban Pulse: Konzentriert sich auf den täglichen Stau-Rhythmus
    "mix_urban_pulse": [
        'distance_km', 'is_rushhour', 'pickup_cluster', 'estimated_speed_kmh'
    ],

    # 2. Airport Expert: Nur Features, die am Flughafen wirklich "ziehen"
    "mix_airport_expert": [
        'distance_km', 'is_airport_pickup', 'direction_deg', 'planned_efficiency'
    ],

    # 3. Topo-Direction: Fokus auf die Geografie von Quito (Berghänge/Zentrum)
    "mix_topo_direction": [
        'distance_km', 'dist_to_center', 'direction_deg', 'center_impact_score'
    ],

    # 4. Environment: Wetter, Zeit und genereller Flow
    "mix_environment": [
        'distance_km', 'is_rainy_season', 'hour', 'is_weekend', 'estimated_speed_kmh'
    ],

    # --- DEINE CHAMPIONS (Bleiben als Referenz) ---
    "champion_geo_speed": [
        'distance_km', 'estimated_speed_kmh', 'pickup_cluster', 
        'direction_deg', 'is_airport_pickup', 'is_rushhour'
    ],

    # --- MODERNE MIXE ---
    "champion_geo_speed": ['distance_km', 'estimated_speed_kmh', 'pickup_cluster', 'direction_deg', 'is_airport_pickup', 'is_rushhour'],
    "mix_urban_pulse": ['distance_km', 'is_rushhour', 'pickup_cluster', 'estimated_speed_kmh'],
    "mix_topo_direction": ['distance_km', 'dist_to_center', 'direction_deg', 'center_impact_score'],
    
    # --- KORRIGIERTE LEGACY KATALOGE ---
    "smart_interactions": ['distance_km', 'planned_efficiency', 'weighted_rush_dist', 'center_impact_score', 'is_airport_trip'],
    "efficiency_proxy": ['distance_km', 'estimated_speed_kmh'],

    "base_physics": ['distance_km'],
    
    "temporal_peaks": ['distance_km', 'is_midday_peak', 'is_morning_low'],
    
    "spatial_structure": ['distance_km', 'dist_to_center', 'is_airport_trip'],
    
    "efficiency_proxy": ['distance_km', 'estimated_speed_kmh'],
    
    "hybrid_smart": [
        'distance_km', 
        'is_midday_peak', 
        'is_morning_low', 
        'is_weekend', 
        'dist_to_center', 
        'is_airport_trip',
        'estimated_speed_kmh'
    ],
    
    "full_seasonal": [
        'distance_km', 
        'is_midday_peak', 
        'is_morning_low', 
        'is_weekend', 
        'is_rainy_season', 
        'is_summer_holiday', 
        'dist_to_center', 
        'estimated_speed_kmh'
    ],
    
    "smart_interactions": [
        'distance_km', 
        'planned_efficiency', 
        'weighted_rush_dist', 
        'center_impact_score',
        'is_airport_trip'
    ],

    "all": [
        'pickup_longitude', 'pickup_latitude', 'dropoff_longitude', 'dropoff_latitude', 
        'trip_estimated', 'distance_km', 'hour', 'day_of_week', 'month', 
        'is_midday_peak', 'is_morning_low', 'is_weekend', 'is_rainy_season', 
        'is_summer_holiday', 'dist_to_center', 'is_airport_trip', 'haversine_dist_km', 
        'estimated_speed_kmh', 'planned_efficiency', 'weighted_rush_dist', 'center_impact_score'
    ],

    "141_Champion_Full": [
        'distance_km', 'trip_estimated', 'dist_to_center', 
        'is_midday_peak', 'is_morning_low', 'is_weekend', 
        'is_rainy_season', 'is_airport_trip', 'estimated_speed_kmh',
        'haversine_dist_km', 'pickup_latitude', 'pickup_longitude',
        'dropoff_latitude', 'dropoff_longitude'
    ],
    
    # Alias auf hybrid_smart -- identische Spaltenliste, entstanden beim
    # Experimentieren. Bleibt bestehen: die Sweep-Ergebnisse in
    # data/processed/ fuehren beide Namen, ein Entfernen wuerde jede
    # 280-Lauf-Zahl im Projekt ungueltig machen.
    "145_Stable_Hybrid": [
        'distance_km', 'is_midday_peak', 'is_morning_low', 
        'is_weekend', 'dist_to_center', 'is_airport_trip', 
        'estimated_speed_kmh'
    ],
    
    "165_Minimal": [
        'distance_km', 'trip_estimated', 'dist_to_center', 'is_midday_peak'
    ],
    
    "Recovery_Test": [
        'distance_km', 'trip_estimated', 'dist_to_center', 'is_midday_peak', 'estimated_speed_kmh'
    ],

    "geo": [
        'pickup_longitude', 'pickup_latitude', 'dropoff_longitude', 'dropoff_latitude'
    ],
    
    "distance": [
        'dist_to_center', 'is_airport_trip', 'haversine_dist_km', 'distance_km', 'weighted_rush_dist'
    ],
 
    "temporal_all": [
        'hour', 'day_of_week', 'month', 'is_midday_peak', 'is_morning_low',
        'is_weekend', 'is_rainy_season', 'is_summer_holiday'
    ], 
        
    "temporal_day": [
        'hour', 'day_of_week', 'is_midday_peak', 'is_morning_low', 'is_weekend'
    ], 

    "temporal_year": [
        'month', 'is_rainy_season', 'is_summer_holiday'
    ], 
                 
    "mixed_engineered": [
        'estimated_speed_kmh', 'planned_efficiency', 'weighted_rush_dist', 'center_impact_score'
    ]
    
}

def get_block(name):
    """Gibt eine Liste von Features für einen spezifischen Baustein zurück."""
    blocks = {
        "physics": BLOCK_PHYSICS,
        "daily": BLOCK_TEMPORAL_DAILY,
        "seasonal": BLOCK_TEMPORAL_SEASONAL,
        "city": BLOCK_SPATIAL_CITY,
        "airport": BLOCK_SPATIAL_AIRPORT,
        "speed": BLOCK_TRAFFIC_SPEED,
        "vendor": BLOCK_VENDOR
    }
    return blocks.get(name, [])





