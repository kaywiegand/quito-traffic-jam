"""End-to-end pipeline: raw csv in, wait_sec predictions out.

The assignment (docs/info.md, "Die finale Datenpipeline") asks for exactly this:
every step packaged in a function, and one further function that calls them in
order and applies them to a new dataset. The prescribed signature is

    predict_wait_sec(csv_file, model) -> numpy array

The project had all the pieces -- cleaning, feature engineering, a trained
model -- but nothing that chained them, so no new csv could be scored without
re-running notebooks by hand.

    from pipeline import fit_pipeline, predict_wait_sec

    model = fit_pipeline('data/data_train.csv')       # trains and returns
    preds = predict_wait_sec('data/features_aim.csv', model)

Note on cleaning: `clean_data` drops rows (invalid geo, implausible speed).
That is right for training and wrong for scoring -- a prediction is owed for
every incoming row. `WaitTimePipeline.predict` therefore never drops; it
repairs what it can and lets the imputer handle the rest.
"""

from __future__ import annotations

import contextlib
import io
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from cleaning import clean_data
from features import TripFeatures

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "wait_sec_pipeline.pkl"
TARGET = "wait_sec"

# The split the assignment prescribes, so results stay comparable with the
# reference scores it quotes (R2 0.08 / MAE 164.09).
SPLIT_KWARGS = {"test_size": 0.1, "random_state": 42}

# Won the model sweep on both the random and the temporal split.
FEATURE_SET = [
    "pickup_longitude", "pickup_latitude", "dropoff_longitude", "dropoff_latitude",
    "trip_estimated", "distance_m", "distance_km", "haversine_dist_km",
    "dist_to_center", "estimated_speed_kmh", "planned_efficiency",
    "hour", "day_of_week", "month", "is_weekend", "is_rushhour",
    "is_midday_peak", "is_morning_low", "is_rainy_season", "is_summer_holiday",
    "is_airport_trip",
]


class WaitTimePipeline:
    """Cleaning -> feature engineering -> model, as one fitted object."""

    def __init__(self, feature_set: list[str] | None = None):
        self.feature_set = list(feature_set or FEATURE_SET)
        self.features_: TripFeatures | None = None
        self.model_: Pipeline | None = None

    def fit(self, raw: pd.DataFrame) -> "WaitTimePipeline":
        with contextlib.redirect_stdout(io.StringIO()):
            cleaned = clean_data(raw)
        y = cleaned[TARGET]
        X = cleaned.drop(columns=[TARGET, "id"], errors="ignore")

        self.features_ = TripFeatures().fit(X)
        F = self.features_.transform(X)

        self.model_ = TransformedTargetRegressor(
            regressor=Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("model", GradientBoostingRegressor(n_estimators=300, learning_rate=0.05,
                                                    max_depth=6, random_state=42)),
            ]),
            func=np.log1p, inverse_func=np.expm1,
        )
        self.model_.fit(F[self.feature_set], y)
        return self

    def predict(self, raw: pd.DataFrame) -> np.ndarray:
        if self.model_ is None:
            raise RuntimeError("predict() before fit()")
        X = raw.drop(columns=[TARGET, "id"], errors="ignore")
        F = self.features_.transform(X)
        return self.model_.predict(F[self.feature_set])

    def save(self, path: Path = MODEL_PATH) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, path)
        return path


def fit_pipeline(csv_file: str | Path, save: bool = True) -> WaitTimePipeline:
    """Train the full pipeline on the training portion of a raw csv."""
    raw = pd.read_csv(csv_file)
    train, _ = train_test_split(raw, **SPLIT_KWARGS)
    pipe = WaitTimePipeline().fit(train)
    if save:
        pipe.save()
    return pipe


def predict_wait_sec(csv_file, model):
    """Estimate waiting time in seconds for taxi-rides in the Quito area.

    Args:
        csv_file (str): Path of the incoming data csv file holding the following columns;
           'id', 'vendor_id', 'pickup_datetime', 'pickup_longitude', 'pickup_latitude',
           'dropoff_longitude', 'dropoff_latitude', 'store_and_fwd_flag',
           'trip_estimated', 'distance_m'
        model (model): The trained model.

    Returns:
        numpyArray: Estimated waiting time [seconds]
    """
    return model.predict(pd.read_csv(csv_file))


def load_model(path: Path = MODEL_PATH) -> WaitTimePipeline:
    return joblib.load(path)
