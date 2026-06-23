from __future__ import annotations

import argparse
import tomllib
from pathlib import Path
from typing import Any

from .capture import read_measurements
from .measurements import ReadConfig
from .oscilloscope import DryRunOscilloscope, SocketOscilloscope, VisaOscilloscope
from .waveform import WaveformConfig, capture_waveform


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read data from a Keysight MSO9404A oscilloscope.")
    parser.add_argument("--config", type=Path, help="TOML config file.")
    parser.add_argument("--dry-run", action="store_true", help="Print SCPI commands without hardware.")
    parser.add_argument("--scope-resource", help="VISA resource string for the oscilloscope.")
    parser.add_argument("--scope-host", help="Oscilloscope host/IP for raw SCPI socket control.")
    parser.add_argument("--socket-port", type=int, default=None, help="Raw SCPI socket port.")
    parser.add_argument("--channel", type=int, default=None)
    parser.add_argument("--measurements", nargs="+", default=None)
    parser.add_argument("--samples", type=int, default=None)
    parser.add_argument("--interval-s", type=float, default=None)
    parser.add_argument("--output-csv", type=Path, default=None)
    parser.add_argument("--waveform", action="store_true", help="Read waveform points instead of measurements.")
    parser.add_argument("--captures", type=int, default=None, help="Number of waveform captures.")
    parser.add_argument("--capture-interval-s", type=float, default=None)
    parser.add_argument("--waveform-points", type=int, default=None)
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


def make_read_config(args: argparse.Namespace, config: dict[str, Any]) -> ReadConfig:
    read = config.get("read", {})
    instrument = config.get("instrument", {})
    measurements = value("measurements", args.measurements, read, ["vpp", "frequency"])
    return ReadConfig(
        channel=int(value("channel", args.channel, instrument, 1)),
        measurements=tuple(str(item) for item in measurements),
        samples=int(value("samples", args.samples, read, 1)),
        interval_s=float(value("interval_s", args.interval_s, read, 0.1)),
        output_csv=str(value("output_csv", args.output_csv, read, "data/measurements.csv")),
    )


def make_waveform_config(args: argparse.Namespace, config: dict[str, Any]) -> WaveformConfig:
    waveform = config.get("waveform", {})
    instrument = config.get("instrument", {})
    return WaveformConfig(
        channel=int(value("channel", args.channel, instrument, 1)),
        captures=int(value("captures", args.captures, waveform, 1)),
        capture_interval_s=float(value("capture_interval_s", args.capture_interval_s, waveform, 0.0)),
        points=value("points", args.waveform_points, waveform, None),
        output_csv=str(value("output_csv", args.output_csv, waveform, "data/waveform.csv")),
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = load_config(args.config)
    read_config = make_read_config(args, config)
    waveform_config = make_waveform_config(args, config)

    if args.dry_run:
        scope = DryRunOscilloscope()
    else:
        instrument = config.get("instrument", {})
        host = args.scope_host or instrument.get("scope_host")
        if host:
            port = args.socket_port or int(instrument.get("socket_port", 5025))
            scope = SocketOscilloscope(host, port)
        else:
            resource = args.scope_resource or instrument.get("scope_resource")
            if not resource:
                parser.error(
                    "--scope-host, --scope-resource, [instrument].scope_host, or "
                    "[instrument].scope_resource is required unless --dry-run is used"
                )
            scope = VisaOscilloscope(resource)

    try:
        if args.waveform:
            rows = capture_waveform(scope, waveform_config)
            output_csv = waveform_config.output_csv
        else:
            rows = read_measurements(scope, read_config)
            output_csv = read_config.output_csv
    finally:
        scope.close()

    print(f"Wrote {len(rows)} rows to {output_csv}")
    return 0
