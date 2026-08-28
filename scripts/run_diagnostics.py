"""Two diagnostics the original analysis never ran.

    python3 scripts/run_diagnostics.py --split temporal

1. **Where does the signal come from?** `trip_estimated` is the single
   strongest feature, and `estimated_speed_kmh` / `planned_efficiency` are
   derived from it. So a large share of the model's skill may just be "somebody
   already estimated this trip's duration" rather than anything learned about
   Quito traffic. An ablation puts a number on that -- and on the ceiling the
   remaining features can reach.

2. **Is MAE the right target at all?** MAE is minimised by the conditional
   median, i.e. a prediction that is too low half the time. For a figure shown
   to a waiting passenger, under- and over-promising are not equally cheap. A
   quantile model trained on the 80th percentile answers "how long, at worst,
   will this take" -- the question the product actually asks.

Writes data/processed/diagnostics_<split>.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sklearn.ensemble import GradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import config_features_catalog as feature_catalog
from features import TripFeatures

SPLITS = PROJECT_ROOT / "data" / "processed" / "splits"
OUT = PROJECT_ROOT / "data" / "processed"
ALPHA = 0.80


def pinball(y_true, y_pred, alpha: float) -> float:
    d = np.asarray(y_true) - np.asarray(y_pred)
    return float(np.mean(np.maximum(alpha * d, (alpha - 1) * d)))


def pipe(engine):
    return Pipeline([("imputer", SimpleImputer(strategy="median")),
                     ("scaler", StandardScaler()), ("model", engine)])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["random", "temporal"], default="temporal")
    args = ap.parse_args()

    d = SPLITS / args.split
    load = lambda n: (pd.read_parquet(d / f"X_{n}.parquet"),
                      pd.read_parquet(d / f"y_{n}.parquet")["wait_sec"])
    (X_tr, y_tr), (X_va, y_va) = load("train"), load("val")

    fe = TripFeatures().fit(X_tr)
    F_tr, F_va = fe.transform(X_tr), fe.transform(X_va)

    champion = feature_catalog.features_catalog["141_Champion_Full"]
    ESTIMATE_DERIVED = {"trip_estimated", "estimated_speed_kmh", "planned_efficiency"}

    print(f"Split '{args.split}': train {len(X_tr):,} | val {len(X_va):,}\n")

    # ── 1. Ablation: how much rides on trip_estimated? ─────────────────────
    variants = {
        "full champion set": champion,
        "without the estimate and everything derived from it":
            [c for c in champion if c not in ESTIMATE_DERIVED],
        "trip_estimated alone": ["trip_estimated"],
        "distance alone": ["distance_m"],
    }
    print("Ablation (GBM, log target, validation MAE)")
    ablation = {}
    for label, feats in variants.items():
        model = pipe(GradientBoostingRegressor(n_estimators=300, learning_rate=0.05,
                                               max_depth=6, random_state=42))
        from sklearn.compose import TransformedTargetRegressor
        m = TransformedTargetRegressor(regressor=model, func=np.log1p, inverse_func=np.expm1)
        m.fit(F_tr[feats], y_tr)
        mae = mean_absolute_error(y_va, m.predict(F_va[feats]))
        ablation[label] = {"n_features": len(feats), "val_MAE": float(mae)}
        print(f"  {label:54} {len(feats):2} feat  MAE {mae:7.2f}s")

    median_pred = float(y_tr.median())
    baseline = mean_absolute_error(y_va, np.full(len(y_va), median_pred))
    ablation["median baseline"] = {"n_features": 0, "val_MAE": float(baseline)}
    print(f"  {'median baseline':54}  0 feat  MAE {baseline:7.2f}s")

    full = ablation["full champion set"]["val_MAE"]
    no_est = ablation["without the estimate and everything derived from it"]["val_MAE"]
    est_only = ablation["trip_estimated alone"]["val_MAE"]
    print(f"\n  Of the {baseline - full:.1f}s the full set gains over the baseline,")
    print(f"  {baseline - est_only:.1f}s is already there from trip_estimated alone;")
    print(f"  dropping it and its derivatives costs {no_est - full:.1f}s.")

    # ── 2. Quantile model: the metric the product needs ───────────────────
    print(f"\nQuantile model at alpha={ALPHA} vs. the MAE-optimal model")
    med_m = pipe(GradientBoostingRegressor(n_estimators=300, learning_rate=0.05,
                                           max_depth=6, loss="absolute_error", random_state=42))
    med_m.fit(F_tr[champion], y_tr)
    med_pred = med_m.predict(F_va[champion])

    q_m = pipe(GradientBoostingRegressor(n_estimators=300, learning_rate=0.05, max_depth=6,
                                         loss="quantile", alpha=ALPHA, random_state=42))
    q_m.fit(F_tr[champion], y_tr)
    q_pred = q_m.predict(F_va[champion])

    quantile = {}
    for label, pred in [("MAE-optimal (median)", med_pred), (f"quantile alpha={ALPHA}", q_pred)]:
        covered = float((y_va.values <= pred).mean())
        quantile[label] = {
            "MAE": float(mean_absolute_error(y_va, pred)),
            "pinball_at_alpha": pinball(y_va, pred, ALPHA),
            "share_within_promise": covered,
            "mean_overpromise_when_wrong":
                float(np.mean((y_va.values - pred)[y_va.values > pred])),
        }
        print(f"  {label:24} MAE {quantile[label]['MAE']:7.2f}s  "
              f"pinball {quantile[label]['pinball_at_alpha']:6.2f}  "
              f"kept promise {covered:5.1%}  "
              f"miss by {quantile[label]['mean_overpromise_when_wrong']:6.1f}s")

    print("\n  The MAE model keeps its promise about half the time -- that is what "
          "minimising\n  MAE means. The quantile model is deliberately generous and "
          "is wrong in the\n  direction a passenger forgives.")

    path = OUT / f"diagnostics_{args.split}.json"
    path.write_text(json.dumps({"split": args.split, "ablation": ablation,
                                "quantile": quantile, "alpha": ALPHA}, indent=2) + "\n")
    print(f"\nWritten: {path.relative_to(PROJECT_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
