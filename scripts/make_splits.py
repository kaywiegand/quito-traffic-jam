"""Build the train/val/test splits -> data/processed/splits/<variant>/

Two variants, deliberately kept side by side:

  random    70/15/15, random_state=42 -- the split axis the original analysis
            used, but under the same three-way protocol as `temporal`, so the
            comparison isolates the axis and nothing else.

  temporal  70/15/15 by pickup_datetime -- the honest proxy for deployment,
            where the model must generalise to a period it has never seen.
            Model selection happens on the validation slice; the test slice is
            scored exactly once.

Run from the project root:  python3 scripts/make_splits.py
"""

from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from cleaning import clean_data  # noqa: E402

RAW = PROJECT_ROOT / "data" / "data_train.csv"
OUT = PROJECT_ROOT / "data" / "processed" / "splits"
TARGET = "wait_sec"
SEED = 42


def load_clean() -> pd.DataFrame:
    df = pd.read_csv(RAW)
    # clean_data prints a full report through the wgnd helpers; the script has
    # its own summary, so the report is swallowed here.
    with contextlib.redirect_stdout(io.StringIO()):
        cleaned = clean_data(df)
    cleaned["pickup_datetime"] = pd.to_datetime(cleaned["pickup_datetime"])
    print(f"Raw {len(df):,} rows -> cleaned {len(cleaned):,} "
          f"({len(cleaned) / len(df):.1%} retained)")
    return cleaned


def write(variant: str, parts: dict[str, pd.DataFrame]) -> None:
    d = OUT / variant
    d.mkdir(parents=True, exist_ok=True)
    for name, part in parts.items():
        X = part.drop(columns=[TARGET, "id"], errors="ignore")
        y = part[[TARGET]]
        X.to_parquet(d / f"X_{name}.parquet")
        y.to_parquet(d / f"y_{name}.parquet")
        span = f"{part.pickup_datetime.min():%Y-%m-%d} .. {part.pickup_datetime.max():%Y-%m-%d}"
        rainy = part.pickup_datetime.dt.month.isin([10, 11, 12, 1, 2, 3, 4, 5]).mean()
        print(f"  {variant:9} {name:5} {len(part):6,} rows  {span}  rainy-season share {rainy:5.1%}")


def main() -> int:
    df = load_clean()

    print("\nSplits")
    tr, rest = train_test_split(df, test_size=0.30, random_state=SEED)
    va, te = train_test_split(rest, test_size=0.50, random_state=SEED)
    write("random", {"train": tr, "val": va, "test": te})

    df_sorted = df.sort_values("pickup_datetime").reset_index(drop=True)
    n = len(df_sorted)
    i_train, i_val = int(n * 0.70), int(n * 0.85)
    write("temporal", {"train": df_sorted.iloc[:i_train],
                       "val": df_sorted.iloc[i_train:i_val],
                       "test": df_sorted.iloc[i_val:]})

    print(f"\nWritten: {OUT.relative_to(PROJECT_ROOT)}")
    print("\nNote: with ~14 months of data a temporal test slice falls into one "
          "season.\nThe rainy-season shares above quantify how far the slices "
          "drift apart -- that\nis a property of the data volume, not of the split "
          "logic, and it is why the\nrandom split is kept alongside rather than "
          "replaced.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
