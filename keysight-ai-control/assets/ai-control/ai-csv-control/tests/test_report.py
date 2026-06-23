import unittest
from pathlib import Path

from ai_csv_control.data import Waveform
from ai_csv_control.report import format_frequency, generate_html_report


class ReportTests(unittest.TestCase):
    def test_format_frequency(self):
        self.assertEqual(format_frequency(1000), "1 kHz")
        self.assertEqual(format_frequency(2_000_000), "2 MHz")

    def test_generate_html_report(self):
        waveform = Waveform(
            frequency_hz=1000,
            mso_channel=3,
            csv_path=Path("waveform.csv"),
            times_s=[0.0, 1.0],
            voltages_v=[-1.0, 1.0],
            min_voltage_v=-1.0,
            max_voltage_v=1.0,
        )
        html = generate_html_report([waveform], title="Test")
        self.assertIn("Test", html)
        self.assertIn("1 kHz", html)
        self.assertIn("<svg", html)


if __name__ == "__main__":
    unittest.main()
