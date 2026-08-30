"""Feature engineering.

The regressions these cover actually happened in this project:
* two modules produced the same quantity under different names, so the sweep
  and the shipped model were not comparable
* KMeans and the imputation median were re-fitted inside every transform, so
  train and test each got their own parameters
* a compass direction was left as the string 'SW', which no estimator accepts
"""
import numpy as np
import pandas as pd
import pytest

from features import TripFeatures, bearing_degrees, haversine_distance

CHAMPION_COLUMNS = {
    "distance_m", "trip_estimated", "dist_to_center", "is_midday_peak",
    "is_morning_low", "is_weekend", "is_rainy_season", "is_airport_trip",
    "estimated_speed_kmh", "haversine_dist_km",
    "pickup_latitude", "pickup_longitude", "dropoff_latitude", "dropoff_longitude",
}


@pytest.fixture(scope="module")
def fitted(sample):
    return TripFeatures().fit(sample)


def test_transform_before_fit_raises():
    with pytest.raises(RuntimeError):
        TripFeatures().transform(pd.DataFrame())


def test_every_engineered_column_is_numeric(fitted, sample):
    """A single string column kills every model that uses the feature set."""
    out = fitted.transform(sample)
    engineered = out.drop(columns=["pickup_datetime", "vendor_id", "store_and_fwd_flag"],
                          errors="ignore")
    non_numeric = engineered.select_dtypes(exclude="number").columns.tolist()
    assert non_numeric == [], f"not usable by an estimator: {non_numeric}"


def test_champion_columns_present(fitted, sample):
    missing = CHAMPION_COLUMNS - set(fitted.transform(sample).columns)
    assert missing == set(), f"missing: {sorted(missing)}"


def test_clustering_is_fitted_on_train_only(sample):
    """Same input -> same cluster id, whichever frame it arrives in.

    The old modules re-fitted KMeans per call, so cluster 3 in train was a
    different neighbourhood than cluster 3 in test.
    """
    fe = TripFeatures().fit(sample)
    first_half = fe.transform(sample.iloc[:200])
    together = fe.transform(sample)
    assert (first_half["pickup_cluster"].values
            == together["pickup_cluster"].values[:200]).all()


def test_imputation_median_comes_from_training_data(sample):
    """A frame with no usable speed must still be filled from the train median."""
    fe = TripFeatures().fit(sample)
    broken = sample.head(5).copy()
    broken["trip_estimated"] = 0
    out = fe.transform(broken)
    assert out["estimated_speed_kmh"].notna().all()
    assert np.allclose(out["estimated_speed_kmh"], fe.speed_median_)


def test_transform_is_row_preserving(fitted, sample):
    """Scoring owes a prediction for every incoming row -- never drop any."""
    assert len(fitted.transform(sample)) == len(sample)


def test_transform_does_not_mutate_its_input(fitted, sample):
    before = sample.copy(deep=True)
    fitted.transform(sample)
    pd.testing.assert_frame_equal(sample, before)


def test_haversine_matches_a_known_distance():
    # Plaza Grande to Quito airport. Cross-checked by hand: 0.0952 deg of
    # latitude is 10.6 km, 0.1541 deg of longitude at the equator is 17.2 km,
    # so the great-circle distance is about 20.1 km. (Road distance is roughly
    # twice that, which is the figure usually quoted for the airport.)
    km = haversine_distance(-0.2202, -78.5121, -0.125, -78.358)
    assert 19.5 < km < 20.5


def test_haversine_is_zero_for_identical_points():
    assert haversine_distance(-0.22, -78.51, -0.22, -78.51) == pytest.approx(0, abs=1e-9)


@pytest.mark.parametrize("dlat,dlon,expected", [
    (1, 0, 0), (0, 1, 90), (-1, 0, 180), (0, -1, 270),
])
def test_bearing_points_the_right_way(dlat, dlon, expected):
    assert bearing_degrees(np.array([dlat]), np.array([dlon]))[0] == pytest.approx(expected)


def test_bearing_is_undefined_without_movement():
    assert np.isnan(bearing_degrees(np.array([0.0]), np.array([0.0]))[0])
