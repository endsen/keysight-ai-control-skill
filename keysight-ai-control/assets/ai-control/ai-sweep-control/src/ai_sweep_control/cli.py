from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from .config import make_config
from .orchestrator import run_coordinated_sweep


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Coordinate AWG frequency sweeps with MSO waveform capture.")
    parser.add_argument("--config", type=Path, help="TOML config file.")
    parser.add_argument("--awg-resource")
    parser.add_argument("--awg-host")
    parser.add_argument("--awg-port", type=int)
    parser.add_argument("--mso-host")
    parser.add_argument("--mso-port", type=int)
    parser.add_argument("--awg-dry-run", action="store_true")
    parser.add_argument("--mso-dry-run", action="store_true")
    parser.add_argument("--start-hz", type=float)
    parser.add_argument("--stop-hz", type=float)
    parser.add_argument("--points", type=int)
    parser.add_argument("--mode", choices=["linear", "log"])
    parser.add_argument("--awg-channel", type=int)
    parser.add_argument("--mso-channel", type=int)
    parser.add_argument("--awg-channels", type=int, nargs="+")
    parser.add_argument("--mso-channels", type=int, nargs="+")
    parser.add_argument("--waveform", choices=["SIN", "SQU", "RAMP", "PULS", "NOIS", "DC"])
    parser.add_argument("--amplitude-vpp", type=float)
    parser.add_argument("--offset-v", type=float)
    parser.add_argument("--settle-time-s", type=float)
    parser.add_argument("--waveform-points", type=int)
    parser.add_argument("--captures-per-frequency", type=int)
    parser.add_argument("--mso-capture-delay-s", type=float)
    parser.add_argument("--summary-csv", type=Path)
    parser.add_argument("--waveform-dir", type=Path)
    parser.add_argument("--plot-width", type=int)
    parser.add_argument("--plot-height", type=int)
    return parser


def overrides_from_args(args: argparse.Namespace) -> dict[str, Any]:
    keys = [
        "awg_resource",
        "awg_host",
        "awg_port",
        "mso_host",
        "mso_port",
        "start_hz",
        "stop_hz",
        "points",
        "mode",
        "waveform",
        "amplitude_vpp",
        "offset_v",
        "settle_time_s",
        "waveform_points",
        "captures_per_frequency",
        "mso_capture_delay_s",
        "summary_csv",
        "waveform_dir",
        "plot_width",
        "plot_height",
        "awg_channels",
        "mso_channels",
    ]
    overrides = {key: getattr(args, key) for key in keys if getattr(args, key) is not None}
    if args.awg_channel is not None:
        overrides["awg_channel"] = args.awg_channel
    if args.mso_channel is not None:
        overrides["mso_channel"] = args.mso_channel
    if args.awg_dry_run:
        overrides["awg_dry_run"] = True
    if args.mso_dry_run:
        overrides["mso_dry_run"] = True
    return overrides


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = make_config(args.config, overrides_from_args(args))
    results = run_coordinated_sweep(config)
    print(f"\nSweep complete: {len(results)} frequency points")
    print(f"Summary: {config.summary_csv}")
    return 0
