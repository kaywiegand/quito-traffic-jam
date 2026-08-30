"""The end-to-end pipeline.

`predict_wait_sec(csv_file, model)` is the deliverable the assignment asks for.
The properties tested here are the ones a caller depends on: one prediction per
incoming row, no crash on rows that cleaning would have thrown away, and a
result that beats the reference the brief quotes.
"""
import numpy as np
import pandas as pd
import pytest

from pipeline import MODEL_PATH, WaitTimePipeline, load_model, predict_wait_sec

REFERENCE_MAE = 164.09          # quoted in docs/info.md


@pytest.fixture(scope="module")
def model():
    if not MODEL_PATH.exists():
        pytest.skip("run scripts/… or notebooks/05_pipeline.ipynb to build the artefact")
    return load_model()


def test_predicts_one_value_per_row(model, tmp_path, sample):
    csv = tmp_path / "incoming.csv"
    sample.drop(columns=["wait_sec"]).to_csv(csv, index=False)
    preds = predict_wait_sec(csv, model)
    assert len(preds) == len(sample)
    assert np.isfinite(preds).all()


def test_never_drops_a_row_even_when_cleaning_would(model, tmp_path, sample):
    """Cleaning removes implausible rows; scoring must not. Every passenger
    who asks gets an answer, however odd their coordinates look."""
    odd = sample.drop(columns=["wait_sec"]).head(10).copy()
    odd.loc[odd.index[:3], "pickup_latitude"] = 48.0        # outside Quito
    odd.loc[odd.index[3:5], "distance_m"] = 1.0             # implausibly short
    csv = tmp_path / "odd.csv"
    odd.to_csv(csv, index=False)
    assert len(predict_wait_sec(csv, model)) == 10


def test_predictions_are_in_a_plausible_range(model, tmp_path, sample):
    csv = tmp_path / "incoming.csv"
    sample.drop(columns=["wait_sec"]).to_csv(csv, index=False)
    preds = predict_wait_sec(csv, model)
    assert preds.min() >= 0, "negative standstill time is not a thing"
    assert preds.max() < 3600, "an hour of standstill exceeds anything in the data"


def test_beats_the_reference_from_the_brief(model):
    """The assignment asks: can you beat 164.09s? Guard the answer."""
    root = MODEL_PATH.parent.parent
    aim, truth = root / "data" / "features_aim.csv", root / "data" / "target_aim.csv"
    if not (aim.exists() and truth.exists()):
        pytest.skip("target set not present -- exercise data is not in the repo")
    mae = np.abs(pd.read_csv(truth)["wait_sec"].values - predict_wait_sec(aim, model)).mean()
    assert mae < REFERENCE_MAE, f"{mae:.2f}s is no better than the {REFERENCE_MAE}s reference"


def test_column_order_does_not_matter(model, tmp_path, sample):
    """Incoming csvs are not guaranteed to arrive in our column order."""
    plain = sample.drop(columns=["wait_sec"])
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    plain.to_csv(a, index=False)
    plain[plain.columns[::-1]].to_csv(b, index=False)
    assert np.allclose(predict_wait_sec(a, model), predict_wait_sec(b, model))


def test_unfitted_pipeline_refuses_to_predict(sample):
    with pytest.raises(RuntimeError):
        WaitTimePipeline().predict(sample)
