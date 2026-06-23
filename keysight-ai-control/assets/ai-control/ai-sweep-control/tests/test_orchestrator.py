import unittest
from pathlib import Path

from ai_sweep_control.orchestrator import waveform_path


class OrchestratorTests(unittest.TestCase):
    def test_waveform_path(self):
        path = waveform_path(Path("data/waveforms"), 2, 1234.5)
        self.assertEqual(path, Path("data/waveforms/0002_1234p5Hz_waveform.csv"))

    def test_waveform_path_with_channel(self):
        path = waveform_path(Path("data/waveforms"), 2, 1234.5, 4)
        self.assertEqual(path, Path("data/waveforms/0002_1234p5Hz_ch4_waveform.csv"))


if __name__ == "__main__":
    unittest.main()
