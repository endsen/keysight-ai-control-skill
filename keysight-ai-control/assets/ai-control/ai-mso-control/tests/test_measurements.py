import unittest

from ai_mso_contral.measurements import (
    ReadConfig,
    is_unavailable_measurement,
    measurement_query,
    parse_float_response,
    validate_read_config,
)


class MeasurementTests(unittest.TestCase):
    def test_measurement_query(self):
        self.assertEqual(measurement_query("vpp", 1), ":MEASure:VPP? CHANnel1")

    def test_rejects_bad_channel(self):
        with self.assertRaises(ValueError):
            validate_read_config(ReadConfig(channel=5))

    def test_rejects_bad_measurement(self):
        with self.assertRaises(ValueError):
            validate_read_config(ReadConfig(measurements=("unknown",)))

    def test_rejects_zero_samples(self):
        with self.assertRaises(ValueError):
            validate_read_config(ReadConfig(samples=0))

    def test_parse_float_response(self):
        self.assertEqual(parse_float_response("1.23\n"), 1.23)

    def test_parse_float_response_rejects_empty(self):
        with self.assertRaises(ValueError):
            parse_float_response("")

    def test_unavailable_measurement_detection(self):
        self.assertTrue(is_unavailable_measurement(9.99999e37))
        self.assertFalse(is_unavailable_measurement(1.23))


if __name__ == "__main__":
    unittest.main()
