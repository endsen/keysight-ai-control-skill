import tempfile
import unittest
from pathlib import Path

from ai_sweep_control.cli import build_parser, overrides_from_args
from ai_sweep_control.config import make_config


class ConfigTests(unittest.TestCase):
    def test_mso_capture_delay_from_config(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "config.toml"
            config_path.write_text(
                """
[mso]
capture_delay_s = 0.75
""",
                encoding="utf-8",
            )

            config = make_config(config_path)

        self.assertEqual(config.mso_capture_delay_s, 0.75)

    def test_mso_capture_delay_from_cli_override(self):
        parser = build_parser()
        args = parser.parse_args(["--mso-capture-delay-s", "0.5"])
        config = make_config(None, overrides_from_args(args))

        self.assertEqual(config.mso_capture_delay_s, 0.5)


if __name__ == "__main__":
    unittest.main()
