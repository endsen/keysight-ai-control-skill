import unittest

from awg_ai_control.safety import SafetyLimits, validate_frequency
from awg_ai_control.sweep import SweepConfig, frequency_points, validate_sweep


class SafetyTests(unittest.TestCase):
    def test_frequency_inside_limits(self):
        validate_frequency(1000, SafetyLimits(max_frequency_hz=2000))

    def test_frequency_outside_limits_raises(self):
        with self.assertRaises(ValueError):
            validate_frequency(3000, SafetyLimits(max_frequency_hz=2000))

    def test_linear_frequency_points(self):
        self.assertEqual(frequency_points(1000, 3000, 3, "linear"), [1000, 2000, 3000])

    def test_log_frequency_points_count(self):
        points = frequency_points(1000, 100000, 5, "log")
        self.assertEqual(len(points), 5)
        self.assertAlmostEqual(points[0], 1000)
        self.assertAlmostEqual(points[-1], 100000)

    def test_validate_sweep_rejects_unsafe_point(self):
        config = SweepConfig(start_hz=1000, stop_hz=5000, points=3)
        with self.assertRaises(ValueError):
            validate_sweep(config, SafetyLimits(max_frequency_hz=4000))


if __name__ == "__main__":
    unittest.main()

