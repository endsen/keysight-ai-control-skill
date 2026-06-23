import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from ai_csv_control.data import downsample_rows, resolve_waveform_path


class DataTests(unittest.TestCase):
    def test_downsample_rows_keeps_edges(self):
        rows = [(float(index), float(index)) for index in range(10)]
        sampled = downsample_rows(rows, 4)
        self.assertEqual(len(sampled), 4)
        self.assertEqual(sampled[0], rows[0])
        self.assertEqual(sampled[-1], rows[-1])

    def test_downsample_rows_rejects_too_small_limit(self):
        with self.assertRaises(ValueError):
            downsample_rows([(0.0, 0.0), (1.0, 1.0)], 1)

    def test_resolve_waveform_path_falls_back_to_project_root(self):
        with TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            waveform = project / "data/waveforms/one.csv"
            waveform.parent.mkdir(parents=True)
            waveform.write_text("time_s,voltage_v\n0,0\n", encoding="utf-8")

            summary = project / "data/summary.csv"
            path = resolve_waveform_path(summary, "data/waveforms/one.csv")
            self.assertEqual(path, waveform)


if __name__ == "__main__":
    unittest.main()
