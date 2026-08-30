"""Cleaning rules.

The rules come from the assignment (docs/info.md): city bounds, plausible
speeds, minimum trip length. Two properties matter beyond "it runs":
the target is never used to decide what to drop, and the rules are
deterministic -- otherwise train and test would be cleaned differently.
"""
import pandas as pd

from cleaning import QUITO, clean_data


def _quiet(df):
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        return clean_data(df)


def test_keeps_the_bulk_of_the_data(sample):
    out = _quiet(sample)
    assert 0.9 < len(out) / len(sample) <= 1.0


def test_is_deterministic(sample):
    """Train and test are cleaned in separate calls -- they must agree."""
    pd.testing.assert_frame_equal(_quiet(sample), _quiet(sample))


def test_drops_rows_outside_the_city_bounds(sample):
    poisoned = sample.head(20).copy()
    poisoned.loc[poisoned.index[:5], "pickup_latitude"] = 48.0      # Munich
    out = _quiet(poisoned)
    assert len(out) == 15
    assert out["pickup_latitude"].between(QUITO.lat_min, QUITO.lat_max).all()


def test_does_not_use_the_target_to_decide(sample):
    """Filtering on wait_sec would quietly remove the hard cases from the
    test set and flatter every score computed on it."""
    without_target = sample.drop(columns=["wait_sec"])
    kept_with = set(_quiet(sample).index)
    kept_without = set(_quiet(without_target).index)
    assert kept_with == kept_without


def test_drops_the_constant_flag_column(sample):
    assert "store_and_fwd_flag" not in _quiet(sample).columns
