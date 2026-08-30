# Quito Traffic Jam

**Predicting how long a taxi sits still in Quito's gridlock traffic — 15,657 trips, engineered features vs. raw physics.**

![Python](https://img.shields.io/badge/Python-3-blue)
![scikit--learn](https://img.shields.io/badge/scikit--learn-Regression-orange)
![Type](https://img.shields.io/badge/Type-Data%20Science-lightgrey)
![Status](https://img.shields.io/badge/Status-Analysis%20complete-brightgreen)

![Benchmark](public/img/benchmark-scoreboard.png)

---

## TL;DR

**Target:** `wait_sec` — seconds a taxi spends completely stopped in traffic during a trip.

- **The brief sets a bar: beat a linear regression at 164.09s MAE. The rebuilt pipeline reaches 138.94s — 15.3% better** on a target set whose true values were not available during modelling.
- **It also beats this project's own first attempt** (152.61s) by 9.0%, and a trivial "always guess the median" baseline (188.79s) by 26.4%.
- **Model choice barely matters.** 280 configurations — 28 feature sets x 10 models, from linear regression to gradient boosting — land in the same four-second band. Only 6 of 280 fall below 145s.
- **The ceiling is the data, not the model.** Stand-still time depends on the route taken and the traffic at that moment. The dataset has neither: only origin, destination, and a duration estimate.
- **MAE is the wrong target for the product.** It optimises the median, so half of all estimates are too low. A model trained on the 80th percentile keeps its promise on 80.3% of trips instead of 53.1%.

---

## Where to start

| You are… | Start here |
| :--- | :--- |
| New to the project | [00_introduction](notebooks/00_introduction.ipynb) — context, scenario, data dictionary |
| Looking for the pipeline | [02_processing](notebooks/02_processing.ipynb) — cleaning + feature engineering |
| Looking for the model | [03_modelling](notebooks/03_modelling.ipynb) — final training run |
| Looking for the results | [05_pipeline](notebooks/05_pipeline.ipynb) — benchmark comparison and final submission |

---

## Project Overview

A taxi app operating in Quito, Ecuador wants to tell passengers up front how long they'll be stuck in stand-still traffic on a given trip — better expectations mean a better-perceived ride, and these trips are less profitable for the company since fares are distance-based, not time-based.

The project covers the full pipeline: exploration → cleaning → feature engineering → model comparison → evaluation.

---

## Problem Statement

Given a trip's pickup/dropoff coordinates, estimated trip time, and distance, predict `wait_sec` — the seconds spent in complete stand-still traffic.

Two questions drive the project:

1. **Does feature engineering pay off?** Raw coordinates and estimated time alone vs. engineered features (distance to city center, estimated speed, time-of-day/season flags).
2. **Does model choice matter once the features are right?** Compared across Random Forest, Gradient Boosting, SVR (and XGBoost where available).

---

## Dataset

| Property | Value |
| :--- | :--- |
| Rows | 15,657 trips |
| Columns | 11 (raw) |
| Target | `wait_sec` (seconds, continuous) |
| Geo bounds | Latitude `[-0.4, 0.05]`, Longitude `[-78.6, -78.3]` (Quito city + outskirts incl. airport) |
| Source | [Taxi routes for Mexico City and Quito](https://www.kaggle.com/mnavas/taxi-routes-for-mexico-city-and-quito) by Mario Navas, CC BY-SA 4.0 — modified for the exercise, not included in this repo |

Raw columns: `vendor_id`, `pickup_datetime`, `pickup_longitude/latitude`, `dropoff_longitude/latitude`, `store_and_fwd_flag`, `trip_estimated`, `distance_m`, `wait_sec`.

---

## Approach

| Phase | Scope | Notebook |
| :--- | :--- | :--- |
| Exploration | Distributions, geo bounds, data quality | [01_exploring](notebooks/01_exploring.ipynb) |
| Cleaning & Feature Engineering | Outlier masks (geo, speed, time, distance), `dist_to_center`, `estimated_speed_kmh`, time/season flags | [02_processing](notebooks/02_processing.ipynb) |
| Modelling | RandomForest / GradientBoosting / SVR (/ XGBoost) on the 14-feature champion set, log-transformed target | [03_modelling](notebooks/03_modelling.ipynb) |
| Evaluation | Meta-analysis across the 280-run sweep — top-10, feature-group impact, model stability | [04_evaluating](notebooks/04_evaluating.ipynb) |
| Pipeline | `predict_wait_sec(csv, model)` end-to-end, scored against the brief's benchmark | [05_pipeline](notebooks/05_pipeline.ipynb) |

---

## Results

| Approach | MAE | R² | vs. the brief's reference |
| :--- | ---: | ---: | ---: |
| Always guess the median (222s) | 188.79s | −0.085 | +24.70s |
| **Reference in the brief** (linear regression) | **164.09s** | **0.080** | — |
| First attempt (this project, 2026-03) | 152.61s | 0.212 | −11.48s |
| **Rebuilt pipeline** (2026-08) | **138.94s** | **0.322** | **−25.15s** |

Scored on `features_aim.csv` against the true values in `target_aim.csv`, which were not
available while the model was being built. On the prescribed test split the pipeline reaches
**135.70s MAE at R² 0.3673**.

**Winning combination:** gradient boosting on 21 features with a log1p-transformed target. The
transform is the single biggest lever — the best run without it plateaus around 147s — but it
helps only the non-linear models and makes the linear ones worse.

**What does not move the result:** the algorithm. Repeated cross-validation puts a ±3s spread
on scores that differ by less than 3s across the top six configurations. Validation and
cross-validation pick different winners; the choice costs 0.62s.

The full sweep is reproducible with `python3 scripts/run_sweep.py --split temporal` (~25 min);
`scripts/make_splits.py` builds the splits it needs.

Reproduce the sweep with `python3 scripts/run_sweep.py` (~26 min); results land in `data/processed/model_runs_<split>.csv`.

---

## Notebooks

| Notebook | What you'll find |
| :--- | :--- |
| [00_introduction](notebooks/00_introduction.ipynb) | Scenario, data dictionary, guided entry point |
| [01_exploring](notebooks/01_exploring.ipynb) | EDA: distributions, geo bounds, data quality |
| [02_processing](notebooks/02_processing.ipynb) | Cleaning masks + feature engineering |
| [03_modelling](notebooks/03_modelling.ipynb) | Final training run, best-model export |
| [04_evaluating](notebooks/04_evaluating.ipynb) | 280-run meta-analysis, feature-group impact, model stability |
| [05_pipeline](notebooks/05_pipeline.ipynb) | End-to-end pipeline, benchmark comparison, final submission |

---

## Tech Stack

| Category | Tools |
| :--- | :--- |
| Language | Python 3 |
| Data | pandas · numpy |
| Visualisation | seaborn · matplotlib |
| ML | scikit-learn (RandomForest, GradientBoosting, SVR, KMeans) · XGBoost (optional, skipped on incompatible systems) |
| Model persistence | joblib |
| Notebooks | JupyterLab |

---

## Setup

```bash
git clone git@github.com:kaywiegand/quito-traffic-jam.git
cd quito-traffic-jam
pip install -e ".[notebooks,test]"
jupyter lab
```

Run the test suite with `pytest tests/` — 29 tests covering feature engineering,
cleaning rules, the end-to-end pipeline, and the portfolio artefacts. Tests that
need the exercise data skip themselves when it is absent.

Optional: `pip install -e ".[notebooks,boost]"` adds XGBoost, which `03_modelling`
uses when it is importable and skips otherwise.

> **Note:** `data/data_train.csv` is a curated exercise dataset and is not included in this repo. Trained models (`models/*.pkl`) are also excluded via `.gitignore` — regenerate them by running `03_modelling.ipynb`.

---

## Author

**Kay Alexander Wiegand**
Senior Consultant · Data Scientist · Berlin
[LinkedIn](https://de.linkedin.com/in/kaywiegand) · [GitHub](https://github.com/kaywiegand)
