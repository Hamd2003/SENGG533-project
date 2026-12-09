"""Reference checks for the numerical calculations, not just report formatting."""

import math
import unittest

from final_statistics import compare, interval, t_critical, t_two_sided_p


class StatisticsTests(unittest.TestCase):
    def test_student_t_reference_quantiles(self):
        for df, expected in ((1, 12.7062047364321), (2, 4.3026527297495),
                             (4, 2.7764451051978), (10, 2.2281388519649)):
            self.assertAlmostEqual(t_critical(df), expected, places=9)

    def test_probabilities_against_closed_forms(self):
        for t in (0.0, 0.2, 1.0, 3.0, 20.0, 1000.0):
            self.assertAlmostEqual(t_two_sided_p(t, 1),
                                   1 - 2 * math.atan(t) / math.pi, places=12)
            self.assertAlmostEqual(t_two_sided_p(t, 2),
                                   1 - t / math.sqrt(t*t + 2), places=12)

    def test_interval_uses_between_observation_sample_sd(self):
        result = interval([1.0, 2.0, 3.0])
        half = math.sqrt(2 * .95**2 / (1 - .95**2)) / math.sqrt(3)
        self.assertEqual(result["sample_sd"], 1.0)
        self.assertAlmostEqual(result["ci_low"], 2 - half, places=10)
        self.assertAlmostEqual(result["ci_high"], 2 + half, places=10)

    def test_welch_variances_and_direction(self):
        result = compare([1, 2, 3], [2, 4, 6])
        self.assertAlmostEqual(result["difference"], -2)
        self.assertAlmostEqual(result["t"], -2 / math.sqrt(5/3))
        self.assertAlmostEqual(result["df"], 50/17)
        reverse = compare([2, 4, 6], [1, 2, 3])
        self.assertAlmostEqual(result["ci_low"], -reverse["ci_high"])
        self.assertAlmostEqual(result["p_value"], reverse["p_value"])

    def test_equal_variance_case_has_known_difference_ci(self):
        result = compare([1, 2, 3], [4, 5, 6])
        half = 2.7764451051978 * math.sqrt(2/3)
        self.assertEqual(result["df"], 4)
        self.assertAlmostEqual(result["ci_low"], -3-half, places=10)
        self.assertAlmostEqual(result["ci_high"], -3+half, places=10)

    def test_paired_rounds_use_differences(self):
        result = compare([10, 20, 30], [9, 18, 27], paired=True)
        expected = interval([1, 2, 3])
        self.assertAlmostEqual(result["ci_low"], expected["ci_low"])
        self.assertAlmostEqual(result["ci_high"], expected["ci_high"])


if __name__ == "__main__":
    unittest.main()
