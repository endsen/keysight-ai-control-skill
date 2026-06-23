import unittest

from ai_mso_contral.oscilloscope import DryRunOscilloscope
from ai_mso_contral.waveform import (
    WaveformConfig,
    capture_waveform,
    limited_points,
    parse_ascii_waveform,
)


class WaveformTests(unittest.TestCase):
    def test_parse_ascii_waveform(self):
        self.assertEqual(parse_ascii_waveform("0.1,0.2,-0.3\n"), [0.1, 0.2, -0.3])

    def test_capture_waveform_dry_run(self):
        scope = DryRunOscilloscope()
        rows = capture_waveform(scope, WaveformConfig(channel=3, output_csv="data/test_waveform.csv"))
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[1]["time_s"], 1e-6)
        self.assertEqual(rows[2]["voltage_v"], 0.2)

    def test_limited_points_downsamples_evenly(self):
        points = limited_points([float(value) for value in range(10)], 4)
        self.assertEqual(len(points), 4)
        self.assertEqual(points[0], (0, 0.0))
        self.assertEqual(points[-1], (9, 9.0))


if __name__ == "__main__":
    unittest.main()
