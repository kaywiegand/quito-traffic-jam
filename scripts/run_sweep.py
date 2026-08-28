"""Model x feature-set sweep under a three-way protocol.

    python3 scripts/run_sweep.py --split temporal
    python3 scripts/run_sweep.py --split random

What changed against the first version of this script (2026-08-28):

* **Selection happens on validation, never on test.** The earlier sweep scored
  all 280 configurations on the test split and picked the winner by test MAE.
  That makes the reported number optimistic -- the test set doubles as a
  selection set. Here every configuration is scored on `val`; the single best
  is then scored on `test` exactly once.
* **Repeated cross-validation on the shortlist.** A single split gives point
  estimates with no spread, so a 0.05s gap between two models reads as a
  ranking when it is noise. The top configurations are re-run with repeated
  K-fold on the training split to attach a standard deviation.
* **One canonical feature module** (`src/features.py::TripFeatures`), fitted on
  train only. Clustering and the speed median used to leak across the split.

Outputs
    data/processed/model_runs_<split>.csv    all configurations, validation metrics
    data/processed/final_<split>.json        the single test evaluation + CV spread
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import RepeatedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import config_features_catalog as feature_catalog
import config_models_catalog as model_catalog
from features import TripFeatures

SPLITS = PROJECT_ROOT / "data" / "processed" / "splits"
OUT = PROJECT_ROOT / "data" / "processed"
SHORTLIST = 8
CV_SPLITS, CV_REPEATS = 5, 2


def load(split: str):
    d = SPLITS / split
    if not d.exists():
        raise SystemExit(f"{d} missing -- run scripts/make_splits.py first")
    parts = {}
    for name in ("train", "val", "test"):
        parts[name] = (pd.read_parquet(d / f"X_{name}.parquet"),
                       pd.read_parquet(d / f"y_{name}.parquet")["wait_sec"])
    return parts


def build_pipeline(engine):
    """Impute -> scale -> model, all fitted inside the training fold."""
    return Pipeline([("imputer", SimpleImputer(strategy="median")),
                     ("scaler", StandardScaler()),
                     ("model", engine)])


def usable_sets(frame: pd.DataFrame) -> dict[str, list[str]]:
    have = set(frame.columns)
    numeric = set(frame.select_dtypes(include="number").columns)
    usable = {}
    for name, feats in feature_catalog.features_catalog.items():
        missing = [c for c in feats if c not in have]
        non_numeric = [c for c in feats if c in have and c not in numeric]
        if missing or non_numeric:
            print(f"  skip '{name}' -- {missing or non_numeric}")
        else:
            usable[name] = feats
    return usable


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["random", "temporal"], required=True)
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()

    parts = load(args.split)
    (X_tr, y_tr), (X_va, y_va), (X_te, y_te) = parts["train"], parts["val"], parts["test"]

    print(f"Split '{args.split}': train {len(X_tr):,} | val {len(X_va):,} | test {len(X_te):,}")
    fe = TripFeatures().fit(X_tr)          # fitted on train only
    F_tr, F_va, F_te = fe.transform(X_tr), fe.transform(X_va), fe.transform(X_te)

    sets = usable_sets(F_tr)
    if args.quick:
        sets = dict(list(sets.items())[:3])
    models = {**model_catalog.get_model_menu("standard"),
              **model_catalog.get_model_menu("log")}
    total = len(sets) * len(models)
    print(f"  {len(sets)} feature sets x {len(models)} models = {total} configurations\n")

    rows, done, started = [], 0, time.time()
    for set_name, feats in sets.items():
        A, B = F_tr[feats], F_va[feats]
        for model_name, engine in models.items():
            done += 1
            pipe = build_pipeline(engine)
            try:
                pipe.fit(A, y_tr)
                pred = pipe.predict(B)
            except Exception as exc:
                print(f"  [{done:3}/{total}] {set_name} x {model_name} FAILED: {exc}")
                continue
            rows.append({"Model": f"{set_name}_{model_name}", "Features Name": set_name,
                         "Description": model_name, "Features Count": len(feats),
                         "val_MAE": mean_absolute_error(y_va, pred),
                         "val_R2": r2_score(y_va, pred)})
            eta = (time.time() - started) / done * (total - done)
            print(f"  [{done:3}/{total}] {set_name:22} {model_name:18} "
                  f"val MAE={rows[-1]['val_MAE']:7.2f}  ETA {eta/60:4.1f}min", flush=True)

    results = pd.DataFrame(rows).sort_values("val_MAE").reset_index(drop=True)
    runs_path = OUT / f"model_runs_{args.split}.csv"
    results.to_csv(runs_path, index=False)
    print(f"\nWritten: {runs_path.relative_to(PROJECT_ROOT)}  ({len(results)} configurations)")

    # ── shortlist: repeated CV on train, so the ranking carries a spread ────
    print(f"\nRepeated {CV_SPLITS}-fold x{CV_REPEATS} CV on the top {SHORTLIST} "
          f"(the val gaps up here are small enough to be noise):")
    cv = RepeatedKFold(n_splits=CV_SPLITS, n_repeats=CV_REPEATS, random_state=42)
    shortlist = []
    for _, r in results.head(SHORTLIST).iterrows():
        feats = sets[r["Features Name"]]
        pipe = build_pipeline(models[r["Description"]])
        scores = -cross_val_score(pipe, F_tr[feats], y_tr, cv=cv,
                                  scoring="neg_mean_absolute_error", n_jobs=-1)
        shortlist.append({"Model": r["Model"], "val_MAE": r["val_MAE"],
                          "cv_mean": scores.mean(), "cv_std": scores.std()})
        print(f"  {r['Model']:46} val {r['val_MAE']:7.2f}   "
              f"CV {scores.mean():7.2f} +/- {scores.std():.2f}")

    # ── the one test evaluation ────────────────────────────────────────────
    best = results.iloc[0]
    feats = sets[best["Features Name"]]
    pipe = build_pipeline(models[best["Description"]])
    pipe.fit(F_tr[feats], y_tr)
    test_pred = pipe.predict(F_te[feats])
    test_mae = mean_absolute_error(y_te, test_pred)

    final = {"split": args.split, "selected_on": "val", "model": best["Model"],
             "features": best["Features Name"], "n_features": int(best["Features Count"]),
             "val_MAE": float(best["val_MAE"]), "test_MAE": float(test_mae),
             "test_R2": float(r2_score(y_te, test_pred)),
             "test_rows": int(len(y_te)),
             "median_residual": float(np.median(y_te.values - test_pred)),
             "mean_residual": float((y_te.values - test_pred).mean()),
             "shortlist_cv": shortlist}
    final_path = OUT / f"final_{args.split}.json"
    final_path.write_text(json.dumps(final, indent=2) + "\n")

    print(f"\nSelected on val: {best['Model']}")
    print(f"  val  MAE {best['val_MAE']:.2f}s")
    print(f"  test MAE {test_mae:.2f}s   (scored once, {len(y_te):,} rows)")
    print(f"  median residual {final['median_residual']:+.2f}s | "
          f"mean residual {final['mean_residual']:+.2f}s")
    print(f"Written: {final_path.relative_to(PROJECT_ROOT)}")
    print(f"\nTotal {(time.time()-started)/60:.1f} min")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
