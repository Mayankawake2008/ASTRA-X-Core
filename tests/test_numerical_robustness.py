"""Regressions for numerical results near floating-point limits."""

import math
import unittest

from astra_x_core.data_quality import detect_iqr_outliers, detect_zscore_outliers
from astra_x_core.statistics import (
    mean_absolute_error,
    mean_squared_error,
    median,
    root_mean_squared_error,
    summarize,
)


class TestNumericalRobustness(unittest.TestCase):
    def test_median_does_not_overflow_from_middle_pair_sum(self):
        self.assertEqual(median([1e308, 1e308]), 1e308)
        self.assertEqual(median([-1e308, -1e308]), -1e308)
        self.assertEqual(summarize([1e308, 1e308])["median"], 1e308)
        self.assertEqual(median([1, 3]), 2)

    def test_summary_rejects_nonrepresentable_range(self):
        with self.assertRaises(OverflowError):
            summarize([-1e308, 1e308])

    def test_residual_overflow_is_not_a_valid_metric(self):
        metrics = (mean_absolute_error, mean_squared_error, root_mean_squared_error)
        for metric in metrics:
            with self.subTest(metric=metric.__name__), self.assertRaises(OverflowError):
                metric([1e308], [-1e308])

    def test_scaled_rmse_handles_large_and_small_residuals(self):
        for scale in (1e200, 1e-200):
            with self.subTest(scale=scale):
                result = root_mean_squared_error([scale, 0], [0, 0])
                expected = scale / math.sqrt(2)
                self.assertTrue(math.isclose(result, expected, rel_tol=1e-14))
        self.assertEqual(root_mean_squared_error([2, 3], [2, 3]), 0.0)
        self.assertAlmostEqual(root_mean_squared_error([3, 4], [0, 0]), math.sqrt(12.5))

    def test_iqr_rejects_nonrepresentable_bounds(self):
        with self.assertRaises(OverflowError):
            detect_iqr_outliers([-1e308, 1e308])

    def test_zscore_rejects_nonrepresentable_deviations(self):
        with self.assertRaises(OverflowError):
            detect_zscore_outliers([1.79e308, -1e308, -1e308])

    def test_normal_outlier_results_are_unchanged(self):
        data = [10] * 20 + [100]
        self.assertEqual(detect_iqr_outliers(data)["outlier_indices"], [20])
        self.assertEqual(detect_zscore_outliers(data)["outlier_indices"], [20])
