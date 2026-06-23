from __future__ import annotations

import argparse
import tomllib
from pathlib import Path
from typing import Any

from .instruments import DryRunAWG, VisaAWG
from .safety import SafetyLimits
from .sweep import SweepConfig, run_sweep


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a safe Keysight 33500B frequency sweep.")
    parser.add_argument("--config", type=Path, help="TOML config file.")
    parser.add_argument("--dry-run", action="store_true", help="Print SCPI commands without hardware.")
    parser.add_argument("--awg-resource", help="VISA resource string for the AWG.")
    parser.add_argument("--channel", type=int, default=None)
    parser.add_argument("--start-hz", type=float, default=None)
    parser.add_argument("--stop-hz", type=float, default=None)
    parser.add_argument("--points", type=int, default=None)
    parser.add_argument("--mode", choices=["linear", "log"], default=None)
    parser.add_argument("--amplitude-vpp", type=float, default=None)
    parser.add_argument("--offset-v", type=float, default=None)
    parser.add_argument("--settle-time-s", type=float, default=None)
    parser.add_argument("--output-csv", type=Path, default=None)
    return parser


def load_config(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {}
    with path.open("rb") as handle:
        return tomllib.load(handle)


def value(name: str, cli_value: Any, section: dict[str, Any], default: Any) -> Any:
    if cli_value is not None:
        return cli_value
    return section.get(name, default)


def make_safety(config: dict[str, Any]) -> SafetyLimits:
    safety = config.get("safety", {})
    return SafetyLimits(
        min_frequency_hz=float(safety.get("min_frequency_hz", 1)),
        max_frequency_hz=float(safety.get("max_frequency_hz", 1_000_000)),
        min_amplitude_vpp=float(safety.get("min_amplitude_vpp", 0.0)),
        max_amplitude_vpp=float(safety.get("max_amplitude_vpp", 5.0)),
        min_offset_v=float(safety.get("min_offset_v", -2.5)),
        max_offset_v=float(safety.get("max_offset_v", 2.5)),
    )


def make_sweep_config(args: argparse.Namespace, config: dict[str, Any]) -> SweepConfig:
    sweep = config.get("sweep", {})
    instrument = config.get("instrument", {})
    return SweepConfig(
        start_hz=float(value("start_hz", args.start_hz, sweep, 1000)),
        stop_hz=float(value("stop_hz", args.stop_hz, sweep, 10000)),
        points=int(value("points", args.points, sweep, 10)),
        mode=str(value("mode", args.mode, sweep, "linear")),
        channel=int(value("channel", args.channel, instrument, 1)),
        amplitude_vpp=float(value("amplitude_vpp", args.amplitude_vpp, sweep, 1.0)),
        offset_v=float(value("offset_v", args.offset_v, sweep, 0.0)),
        settle_time_s=float(value("settle_time_s", args.settle_time_s, sweep, 0.1)),
        output_csv=Path(value("output_csv", args.output_csv, sweep, "data/sweep.csv")),
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = load_config(args.config)
    limits = make_safety(config)
    sweep_config = make_sweep_config(args, config)

    if args.dry_run:
        awg = DryRunAWG()
    else:
        instrument = config.get("instrument", {})
        resource = args.awg_resource or instrument.get("awg_resource")
        if not resource:
            parser.error("--awg-resource or [instrument].awg_resource is required unless --dry-run is used")
        awg = VisaAWG(resource)

    try:
        rows = run_sweep(awg, sweep_config, limits)
    finally:
        awg.close()

    print(f"Wrote {len(rows)} rows to {sweep_config.output_csv}")
    return 0

