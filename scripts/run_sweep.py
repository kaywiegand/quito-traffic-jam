"""Model x feature-set sweep -> data/processed/model_runs.csv

Rebuilds the tracker table that 04_evaluating.ipynb consumes. Replaces the old
notebooks/exports/ dump, which sat outside data/, was never versioned, and was
lost in the July cleanup -- taking every aggregate chart with it.

Run from the project root:

    python3 scripts/run_sweep.py [--quick]

--quick runs a 3-set smoke test instead of the full catalog.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import config_features_catalog as feature_catalog
import config_models_catalog as model_catalog
import features as fe
from features import haversine_distance
from utils_tracker import ModelTracker

OUT_PATH = PROJECT_ROOT / "data" / "processed" / "model_runs.csv"

COMPASS_DEGREES = {
    "N": 0.0, "NE": 45.0, "E": 90.0, "SE": 135.0,
    "S": 180.0, "SW": 225.0, "W": 270.0, "NW": 315.0,
}


def build_frames() -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
    """Engineer train/test features exactly as the feature catalog expects."""
    data = PROJECT_ROOT / "data"
    X_train = pd.read_parquet(data / "features_train.parquet")
    y_train = pd.read_parquet(data / "target_train.parquet")["wait_sec"]
    X_test = pd.read_parquet(data / "features_test.parquet")
    y_test = pd.read_parquet(data / "target_test.parquet")["wait_sec"]

    def prepare(df: pd.DataFrame) -> pd.DataFrame:
        out = fe.engineer_features(df, print_status=False)
        # features.py leaves this one out; three catalog sets need it.
        out["haversine_dist_km"] = haversine_distance(
            out["pickup_latitude"], out["pickup_longitude"],
            out["dropoff_latitude"], out["dropoff_longitude"],
        )
        # direction_8 stays a compass string ('SW', 'NE', ...) but the catalog
        # references it as a plain feature -- encode it as its bearing in
        # degrees so the value keeps a meaning instead of an arbitrary code.
        out["direction_8"] = out["direction_8"].map(COMPASS_DEGREES).astype(float)
        return out

    X_train_feat, X_test_feat = prepare(X_train), prepare(X_test)
    return (
        X_train_feat,
        y_train.loc[X_train_feat.index],
        X_test_feat,
        y_test.loc[X_test_feat.index],
    )


def usable_sets(frame: pd.DataFrame) -> dict[str, list[str]]:
    """Catalog sets whose columns all exist and are numeric."""
    have = set(frame.columns)
    numeric = set(frame.select_dtypes(include="number").columns)
    usable, skipped = {}, {}
    for name, feats in feature_catalog.features_catalog.items():
        missing = [c for c in feats if c not in have]
        non_numeric = [c for c in feats if c in have and c not in numeric]
        if missing:
            skipped[name] = f"missing {missing}"
        elif non_numeric:
            skipped[name] = f"non-numeric {non_numeric}"
        else:
            usable[name] = feats
    for name, why in skipped.items():
        print(f"  skip feature set '{name}' -- {why}")
    return usable


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="3 feature sets only")
    args = parser.parse_args()

    print("Loading + engineering features ...")
    X_train, y_train, X_test, y_test = build_frames()
    print(f"  train {X_train.shape} | test {X_test.shape}")

    sets = usable_sets(X_train)
    if args.quick:
        sets = dict(list(sets.items())[:3])

    models = {**model_catalog.get_model_menu("standard"),
              **model_catalog.get_model_menu("log")}

    total = len(sets) * len(models)
    print(f"  {len(sets)} feature sets x {len(models)} models = {total} configurations\n")

    tracker = ModelTracker()
    done = 0
    started = time.time()

    for set_name, feats in sets.items():
        Xtr, Xte = X_train[feats], X_test[feats]
        for model_name, engine in models.items():
            done += 1
            # Impute (direction_8 is undefined for trips with no net movement)
            # and scale -- both fitted on train only, inside the pipeline.
            # Scaling is harmless for trees and matches the champion pipeline.
            pipe = Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("model", engine),
            ])
            t0 = time.time()
            try:
                pipe.fit(Xtr, y_train)
                y_pred = pipe.predict(Xte)
            except Exception as exc:  # keep the sweep going, record nothing
                print(f"  [{done}/{total}] {set_name} x {model_name} FAILED: {exc}")
                continue
            tracker.add_entry(
                model_name=f"{set_name}_{model_name}",
                model_obj=None,          # objects are not needed downstream
                features_name=set_name,
                features_list=feats,
                y_true=y_test,
                y_pred=y_pred,
                description=model_name,
            )
            mae = tracker.results[-1]["MAE"]
            elapsed = time.time() - started
            eta = elapsed / done * (total - done)
            print(f"  [{done:3}/{total}] {set_name:22} {model_name:18} "
                  f"MAE={mae:7.2f}  {time.time()-t0:5.1f}s  ETA {eta/60:4.1f}min",
                  flush=True)

    results = tracker.get_results().sort_values("MAE").reset_index(drop=True)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUT_PATH, index=False)

    print(f"\nDone in {(time.time()-started)/60:.1f} min -- {len(results)} runs")
    print(f"Written: {OUT_PATH.relative_to(PROJECT_ROOT)}")
    print("\nTop 5:")
    print(results.head(5)[["Model", "MAE", "R2", "Features Name", "Features Count"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
