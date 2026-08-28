# Quito Traffic Jam

**Predicting how long a taxi sits still in Quito's gridlock traffic — 15,657 trips, engineered features vs. raw physics.**

![Python](https://img.shields.io/badge/Python-3-blue)
![scikit--learn](https://img.shields.io/badge/scikit--learn-Regression-orange)
![Type](https://img.shields.io/badge/Type-Data%20Science-lightgrey)
![Status](https://img.shields.io/badge/Status-Phase%204%20portfolio%20case-yellow)

---

## TL;DR

**Target:** `wait_sec` — seconds a taxi spends completely stopped in traffic during a trip.

- **Deployed model: Random Forest (500 trees) on 14 engineered features with a log-transformed target → test MAE 140.47s** across 3,132 held-out trips.
- **The log-transformed target is the single biggest lever.** Across a 280-run sweep (28 feature sets × 10 model configurations), the best result without it is 147.49s — with it, 140.75s.
- **Feature engineering beats model choice.** 14 engineered features reach 140.80s, the full 21-feature set 140.75s — a 0.05s difference across two different algorithms. Distance and estimated time alone: 160.74s, 12.4% worse.
- Only 6 of 280 runs land below 145s. The dataset is small (15,657 trips); at this scale the ceiling is more and better data, not more model complexity.

---

## Where to start

| You are… | Start here |
| :--- | :--- |
| New to the project | [00_introduction](notebooks/00_introduction.ipynb) — context, scenario, data dictionary |
| Looking for the pipeline | [02_processing](notebooks/02_processing.ipynb) — cleaning + feature engineering |
| Looking for the model | [03_modelling](notebooks/03_modelling.ipynb) — final training run |
| Looking for the results | [04_evaluating](notebooks/04_evaluating.ipynb) — 280-run meta-analysis |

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
| Source | Curated taxi-trip exercise dataset — not publicly redistributable, not included in this repo |

Raw columns: `vendor_id`, `pickup_datetime`, `pickup_longitude/latitude`, `dropoff_longitude/latitude`, `store_and_fwd_flag`, `trip_estimated`, `distance_m`, `wait_sec`.

---

## Approach

| Phase | Scope | Notebook |
| :--- | :--- | :--- |
| Exploration | Distributions, geo bounds, data quality | [01_exploring](notebooks/01_exploring.ipynb) |
| Cleaning & Feature Engineering | Outlier masks (geo, speed, time, distance), `dist_to_center`, `estimated_speed_kmh`, time/season flags | [02_processing](notebooks/02_processing.ipynb) |
| Modelling | RandomForest / GradientBoosting / SVR (/ XGBoost) on the 14-feature champion set, log-transformed target | [03_modelling](notebooks/03_modelling.ipynb) |
| Evaluation | Meta-analysis across the 280-run sweep — top-10, feature-group impact, model stability | [04_evaluating](notebooks/04_evaluating.ipynb) |

---

## Results

| Feature set | Features | Best MAE | vs. best |
| :--- | :---: | :---: | :--- |
| base_physics (distance only) | 1 | 165.85s | +25.10s |
| baseline_pure (distance + estimated time) | 2 | 160.74s | +19.99s |
| 141_Champion_Full (engineered) | 14 | 140.80s | +0.05s |
| **all (raw + engineered)** | **21** | **140.75s** | — |

**Winning combination:** log1p-transformed target (`TransformedTargetRegressor`) on engineered features. Gradient Boosting on all 21 features and SVR on the 14 engineered ones finish 0.05s apart — once the target transform and the engineered features are in place, the algorithm barely matters. Six of the top ten runs use the log target; the best run without it plateaus at 147.49s.

280 runs across models and feature sets converge on the same ~140s floor — treated as the practical noise floor of this dataset (see [04_evaluating](notebooks/04_evaluating.ipynb) for the full stability analysis).

The model shipped in `models/` is a heavier Random Forest (500 trees, `max_depth=25`, log target) on the same 14 engineered features, at **140.47s test MAE** — slightly ahead of the sweep's best run. The sweep's model menu tops out at a 100-tree, depth-12 forest, which reaches 144.18s on that feature set; re-running the deployed configuration inside the sweep pipeline gives 140.39s. The gap is model capacity, measured, not the target cap that `03_modelling` applies (`clip(upper=3000)` never fires — the training target maxes out at 1,929s).

Reproduce the sweep with `python3 scripts/run_sweep.py` (~26 min); results land in `data/processed/model_runs.csv`.

---

## Notebooks

| Notebook | What you'll find |
| :--- | :--- |
| [00_introduction](notebooks/00_introduction.ipynb) | Scenario, data dictionary, guided entry point |
| [01_exploring](notebooks/01_exploring.ipynb) | EDA: distributions, geo bounds, data quality |
| [02_processing](notebooks/02_processing.ipynb) | Cleaning masks + feature engineering |
| [03_modelling](notebooks/03_modelling.ipynb) | Final training run, best-model export |
| [04_evaluating](notebooks/04_evaluating.ipynb) | 280-run meta-analysis, feature-group impact, model stability |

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
pip install -e ".[notebooks]"
jupyter lab
```

Optional: `pip install -e ".[notebooks,boost]"` adds XGBoost, which `03_modelling`
uses when it is importable and skips otherwise.

> **Note:** `data/data_train.csv` is a curated exercise dataset and is not included in this repo. Trained models (`models/*.pkl`) are also excluded via `.gitignore` — regenerate them by running `03_modelling.ipynb`.

---

## Author

**Kay Alexander Wiegand**
Senior Consultant · Data Scientist · Berlin
[LinkedIn](https://de.linkedin.com/in/kaywiegand) · [GitHub](https://github.com/kaywiegand)
