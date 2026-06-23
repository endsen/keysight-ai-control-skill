import unittest

from ai_sweep_control.plot import ascii_waveform, downsample


class PlotTests(unittest.TestCase):
    def test_downsample_keeps_edges(self):
        self.assertEqual(downsample([0, 1, 2, 3, 4], 3), [0, 2, 4])

    def test_ascii_waveform_has_min_max(self):
        plot = ascii_waveform([0.0, 1.0, 0.0], width=3, height=3)
        self.assertIn("*", plot)
        self.assertIn("min=0", plot)
        self.assertIn("max=1", plot)


if __name__ == "__main__":
    unittest.main()

