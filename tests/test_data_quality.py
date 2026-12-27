"""Check data quality classification and outlier mathematics."""

import pytest

from astra_x_core.data_quality import (
    assess_data_quality,
    detect_iqr_outliers,
    detect_zscore_outliers,
)


def test_quality_categories_are_reported_separately():
    data = [1, 2, None, float("nan"), "bad", 3, 3, 100, True]
    result = assess_data_quality(data, minimum=0, maximum=10)
    assert result["total_count"] == 9
    assert result["valid_count"] == 4
    assert result["missing_indices"] == [2]
    assert result["nonfinite_indices"] == [3]
    assert result["invalid_indices"] == [4, 8]
    assert result["duplicate_indices"] == [6]
    assert result["out_of_range_indices"] == [7]
    assert result["valid_data_percent"] == pytest.approx(400 / 9)
    assert result["completeness_percent"] == pytest.approx(800 / 9)
    assert result["statistics"]["mean"] == pytest.approx(2.25)
    assert not result["all_values_valid"]


def test_bounds_inclusive_and_iterators_supported():
    result = assess_data_quality(iter([0, 1, 2]), minimum=0, maximum=2)
    assert result["all_values_valid"]
    assert result["valid_data_percent"] == 100
    assert result["statistics"]["mean"] == 1


def test_no_valid_observations():
    result = assess_data_quality([None, float("inf"), "bad"])
    assert result["valid_count"] == 0
    assert result["statistics"] is None


@pytest.mark.parametrize(
    ("data", "bounds", "error"),
    [
        ([], {}, ValueError),
        ([1], {"minimum": True}, TypeError),
        ([1], {"maximum": float("inf")}, ValueError),
        ([1], {"minimum": 2, "maximum": 1}, ValueError),
    ],
)
def test_quality_invalid_inputs(data, bounds, error):
    with pytest.raises(error):
        assess_data_quality(data, **bounds)


def test_iqr_known_quartiles():
    result = detect_iqr_outliers([10, 11, 12, 13, 14, 15, 16, 100])
    assert result["q1"] == 11.75
    assert result["q3"] == 15.25
    assert result["iqr"] == 3.5
    assert result["lower_bound"] == 6.5
    assert result["upper_bound"] == 20.5
    assert result["outlier_indices"] == [7]
    assert result["outlier_values"] == [100]


def test_zscore_population_definition():
    # Twenty identical values and one different value give sqrt(20).
    result = detect_zscore_outliers([10] * 20 + [100])
    assert result["zscores"][-1] == pytest.approx(20**0.5)
    assert result["outlier_indices"] == [20]


def test_constant_dataset_has_no_outliers():
    result = detect_zscore_outliers([5, 5, 5])
    assert result["zscores"] == [0, 0, 0]
    assert result["outlier_count"] == 0
    assert detect_iqr_outliers([5, 5, 5])["outlier_count"] == 0


@pytest.mark.parametrize("function", [detect_iqr_outliers, detect_zscore_outliers])
@pytest.mark.parametrize(
    ("data", "error"),
    [([True, 2], TypeError), ([1, float("nan")], ValueError), ([1], ValueError)],
)
def test_outlier_invalid_data(function, data, error):
    with pytest.raises(error):
        function(data)


@pytest.mark.parametrize(
    ("threshold", "error"),
    [(True, TypeError), (-1, ValueError), (float("inf"), ValueError)],
)
def test_outlier_invalid_thresholds(threshold, error):
    with pytest.raises(error):
        detect_iqr_outliers([1, 2], multiplier=threshold)
    with pytest.raises(error):
        detect_zscore_outliers([1, 2], threshold=threshold)
