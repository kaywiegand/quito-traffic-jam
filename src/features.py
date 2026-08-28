"""Canonical feature engineering for quito-traffic-jam.

Replaces the earlier split between `features.py` and `features_1.py`, which
produced the same quantities under different names (`est_speed_kmh` vs.
`estimated_speed_kmh`, `distance_km` vs. `distance_m`) and disagreed on the
airport definition. That drift made the model sweep and the shipped champion
non-comparable.

Everything that learns a parameter from data -- the pickup clustering and the
median used to fill missing speeds -- is fitted in `fit()` on the training
split only and reused in `transform()`. The old modules fitted both inside the
transform, so train and test each got their own KMeans and their own median.

    fe = TripFeatures().fit(X_train)
    X_train_feat = fe.transform(X_train)
    X_test_feat  = fe.transform(X_test)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

# Plaza Grande
QUITO_CENTER = (-0.2202, -78.5121)
# Mariscal Sucre International (UIO), Tababela
QUITO_AIRPORT = (-0.125, -78.358)
AIRPORT_RADIUS_KM = 2.0

RUSH_HOURS = (7, 8, 9, 16, 17, 18)
RAINY_MONTHS = (10, 11, 12, 1, 2, 3, 4, 5)
SUMMER_MONTHS = (7, 8)
MIDDAY_PEAK_HOUR = 12
MORNING_LOW_HOUR = 10

COMPASS_DEGREES = {"N": 0.0, "NE": 45.0, "E": 90.0, "SE": 135.0,
                   "S": 180.0, "SW": 225.0, "W": 270.0, "NW": 315.0}


def haversine_distance(lat1, lon1, lat2, lon2):
    """Great-circle distance in kilometres. Accepts scalars or Series."""
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 6371.0 * 2 * np.arcsin(np.sqrt(a))


def bearing_degrees(delta_lat, delta_lon):
    """Direction of travel in degrees (0 = north, clockwise).

    The old modules stored this as a compass string ('SW'), which no estimator
    accepts -- every feature set containing it crashed.
    """
    deg = np.degrees(np.arctan2(delta_lon, delta_lat))
    return np.where(np.isclose(delta_lat, 0) & np.isclose(delta_lon, 0), np.nan, deg % 360)


class TripFeatures:
    """Fit-transform feature engineering with no train/test leakage."""

    def __init__(self, n_clusters: int = 15, random_state: int = 42):
        self.n_clusters = n_clusters
        self.random_state = random_state
        self.kmeans_: KMeans | None = None
        self.speed_median_: float | None = None
        self.vendor_categories_: list[str] | None = None
        self.feature_names_: list[str] | None = None

    # ── fit ────────────────────────────────────────────────────────────────
    def fit(self, df: pd.DataFrame) -> "TripFeatures":
        self.kmeans_ = KMeans(n_clusters=self.n_clusters,
                              random_state=self.random_state, n_init=10)
        self.kmeans_.fit(df[["pickup_latitude", "pickup_longitude"]])

        speed = self._raw_speed(df)
        self.speed_median_ = float(speed.median())

        self.vendor_categories_ = sorted(df["vendor_id"].astype(str).unique())

        self.feature_names_ = list(self.transform(df).columns)
        return self

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return self.fit(df).transform(df)

    # ── transform ──────────────────────────────────────────────────────────
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.kmeans_ is None:
            raise RuntimeError("TripFeatures.transform() called before fit()")

        out = df.copy()
        out = self._temporal(out)
        out = self._spatial(out)
        out = self._physics(out)
        out = self._interactions(out)
        out = self._vendor(out)
        return out

    # ── blocks ─────────────────────────────────────────────────────────────
    @staticmethod
    def _temporal(df: pd.DataFrame) -> pd.DataFrame:
        dt = pd.to_datetime(df["pickup_datetime"])
        df["hour"] = dt.dt.hour
        df["day_of_week"] = dt.dt.dayofweek
        df["month"] = dt.dt.month
        df["is_midday_peak"] = (df["hour"] == MIDDAY_PEAK_HOUR).astype(int)
        df["is_morning_low"] = (df["hour"] == MORNING_LOW_HOUR).astype(int)
        df["is_rushhour"] = df["hour"].isin(RUSH_HOURS).astype(int)
        df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
        df["is_rainy_season"] = df["month"].isin(RAINY_MONTHS).astype(int)
        df["is_summer_holiday"] = df["month"].isin(SUMMER_MONTHS).astype(int)
        return df

    def _spatial(self, df: pd.DataFrame) -> pd.DataFrame:
        df["dist_to_center"] = haversine_distance(
            df["pickup_latitude"], df["pickup_longitude"], *QUITO_CENTER)
        df["haversine_dist_km"] = haversine_distance(
            df["pickup_latitude"], df["pickup_longitude"],
            df["dropoff_latitude"], df["dropoff_longitude"])

        # One airport definition for both ends, so pickup and dropoff are
        # measured the same way -- the old modules used a radius in one module
        # and a bounding box in the other.
        pickup_to_airport = haversine_distance(
            df["pickup_latitude"], df["pickup_longitude"], *QUITO_AIRPORT)
        dropoff_to_airport = haversine_distance(
            df["dropoff_latitude"], df["dropoff_longitude"], *QUITO_AIRPORT)
        df["is_airport_pickup"] = (pickup_to_airport < AIRPORT_RADIUS_KM).astype(int)
        df["is_airport_dropoff"] = (dropoff_to_airport < AIRPORT_RADIUS_KM).astype(int)
        df["is_airport_trip"] = (df["is_airport_pickup"] | df["is_airport_dropoff"]).astype(int)

        df["delta_lat"] = df["dropoff_latitude"] - df["pickup_latitude"]
        df["delta_lon"] = df["dropoff_longitude"] - df["pickup_longitude"]
        df["direction_deg"] = bearing_degrees(df["delta_lat"], df["delta_lon"])

        df["pickup_cluster"] = self.kmeans_.predict(
            df[["pickup_latitude", "pickup_longitude"]])
        return df

    @staticmethod
    def _raw_speed(df: pd.DataFrame) -> pd.Series:
        safe_time = df["trip_estimated"].replace(0, np.nan)
        return ((df["distance_m"] / 1000.0) / (safe_time / 3600)).clip(0, 100)

    def _physics(self, df: pd.DataFrame) -> pd.DataFrame:
        df["distance_km"] = df["distance_m"] / 1000.0
        # Median comes from the training split, never from the frame being
        # transformed -- that was leakage item 3 in the 03_modelling audit.
        df["estimated_speed_kmh"] = self._raw_speed(df).fillna(self.speed_median_)
        safe_time = df["trip_estimated"].replace(0, np.nan)
        df["planned_efficiency"] = (df["distance_m"] / (safe_time + 1)).fillna(0)
        return df

    @staticmethod
    def _interactions(df: pd.DataFrame) -> pd.DataFrame:
        df["weighted_rush_dist"] = df["distance_km"] * df["is_rushhour"]
        df["center_impact_score"] = df["distance_km"] / (df["dist_to_center"] + 0.1)
        return df

    def _vendor(self, df: pd.DataFrame) -> pd.DataFrame:
        vendor = df["vendor_id"].astype(str)
        for cat in self.vendor_categories_:
            df[f"vendor_{cat}"] = (vendor == cat).astype(int)
        return df
