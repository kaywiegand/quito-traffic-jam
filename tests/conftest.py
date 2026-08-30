"""Shared fixtures. A small real sample beats a synthetic one here -- the bugs
this suite guards against were all about real column names and real dtypes."""
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA = PROJECT_ROOT / "data" / "data_train.csv"

pytest.register_assert_rewrite("tests")


@pytest.fixture(scope="session")
def raw() -> pd.DataFrame:
    if not DATA.exists():
        pytest.skip(f"{DATA.name} not present -- exercise data is not in the repo")
    return pd.read_csv(DATA)


@pytest.fixture(scope="session")
def sample(raw) -> pd.DataFrame:
    return raw.sample(400, random_state=0).reset_index(drop=True)
