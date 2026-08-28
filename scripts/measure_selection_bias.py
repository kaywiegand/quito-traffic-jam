"""How much did picking the winner on the test set flatter the result?

    python3 scripts/measure_selection_bias.py --split random

The original analysis scored all 280 configurations on the test split and
reported the best one. No test row ever entered training, so this is not
leakage -- but the test set was doing two jobs at once, choosing and
reporting, and the best of 280 noisy scores sits above the expected one.

This script fits each configuration once and scores it on BOTH val and test,
so the two protocols can be compared on identical fits:

    optimistic   min(test) over all configurations      <- the old number
    honest       test score of the config that won val  <- the correct number

The gap between them is the selection optimism, in seconds.

Writes data/processed/selection_bias_<split>.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import config_features_catalog as feature_catalog
import config_models_catalog as model_catalog
from features import TripFeatures

SPLITS = PROJECT_ROOT / "data" / "processed" / "splits"
OUT = PROJECT_ROOT / "data" / "processed"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["random", "temporal"], required=True)
    args = ap.parse_args()

    d = SPLITS / args.split
    load = lambda n: (pd.read_parquet(d / f"X_{n}.parquet"),
                      pd.read_parquet(d / f"y_{n}.parquet")["wait_sec"])
    (X_tr, y_tr), (X_va, y_va), (X_te, y_te) = load("train"), load("val"), load("test")

    fe = TripFeatures().fit(X_tr)
    F_tr, F_va, F_te = fe.transform(X_tr), fe.transform(X_va), fe.transform(X_te)

    have = set(F_tr.select_dtypes(include="number").columns)
    sets = {n: f for n, f in feature_catalog.features_catalog.items()
            if all(c in have for c in f)}
    models = {**model_catalog.get_model_menu("standard"),
              **model_catalog.get_model_menu("log")}

    total = len(sets) * len(models)
    print(f"Split '{args.split}': {total} configurations, scored on val AND test\n")

    rows, done, t0 = [], 0, time.time()
    for set_name, feats in sets.items():
        A, B, C = F_tr[feats], F_va[feats], F_te[feats]
        for model_name, engine in models.items():
            done += 1
            pipe = Pipeline([("imputer", SimpleImputer(strategy="median")),
                             ("scaler", StandardScaler()), ("model", engine)])
            try:
                pipe.fit(A, y_tr)
            except Exception as exc:
                print(f"  [{done}/{total}] {set_name} x {model_name} FAILED: {exc}")
                continue
            rows.append({"Model": f"{set_name}_{model_name}",
                         "val_MAE": mean_absolute_error(y_va, pipe.predict(B)),
                         "test_MAE": mean_absolute_error(y_te, pipe.predict(C))})
            if done % 20 == 0:
                eta = (time.time() - t0) / done * (total - done)
                print(f"  [{done:3}/{total}]  ETA {eta/60:4.1f}min", flush=True)

    df = pd.DataFrame(rows)
    optimistic = df.loc[df.test_MAE.idxmin()]
    honest = df.loc[df.val_MAE.idxmin()]
    gap = float(honest.test_MAE - optimistic.test_MAE)

    print(f"\n  optimistic (best of {len(df)} on test):  "
          f"{optimistic.test_MAE:7.2f}s   {optimistic.Model}")
    print(f"  honest     (won val, scored on test): "
          f"{honest.test_MAE:7.2f}s   {honest.Model}")
    print(f"\n  selection optimism: {gap:+.2f}s")
    print(f"  same configuration won both? {optimistic.Model == honest.Model}")

    rank = int((df.test_MAE < honest.test_MAE).sum()) + 1
    print(f"  the val winner ranks #{rank} of {len(df)} on test")

    result = {"split": args.split, "n_configurations": len(df),
              "optimistic_test_MAE": float(optimistic.test_MAE),
              "optimistic_model": optimistic.Model,
              "honest_test_MAE": float(honest.test_MAE),
              "honest_model": honest.Model,
              "selection_optimism_seconds": gap,
              "val_winner_rank_on_test": rank}
    path = OUT / f"selection_bias_{args.split}.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"\nWritten: {path.relative_to(PROJECT_ROOT)}   ({(time.time()-t0)/60:.1f} min)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
