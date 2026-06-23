from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AppConfig:
    base_dir: Path
    awg_project: str
    mso_project: str
    awg_resource: str
    awg_host: str
    awg_port: int
    mso_host: str
    mso_port: int
    awg_dry_run: bool
    mso_dry_run: bool
    awg_channel: int
    mso_channel: int
    awg_channels: tuple[int, ...]
    mso_channels: tuple[int, ...]
    waveform: str
    amplitude_vpp: float
    offset_v: float
    settle_time_s: float
    start_hz: float
    stop_hz: float
    points: int
    mode: str
    waveform_points: int
    captures_per_frequency: int
    mso_capture_delay_s: float
    summary_csv: Path
    waveform_dir: Path
    plot_width: int
    plot_height: int
    min_frequency_hz: float
    max_frequency_hz: float
    min_amplitude_vpp: float
    max_amplitude_vpp: float
    min_offset_v: float
    max_offset_v: float


def load_toml(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {}
    with path.open("rb") as handle:
        return tomllib.load(handle)


def make_config(path: Path | None, overrides: dict[str, Any] | None = None) -> AppConfig:
    data = load_toml(path)
    overrides = overrides or {}
    base_dir = Path(__file__).resolve().parents[3]

    paths = data.get("paths", {})
    instrument = data.get("instrument", {})
    awg = data.get("awg", {})
    sweep = data.get("sweep", {})
    mso = data.get("mso", {})
    safety = data.get("safety", {})

    def get(section: dict[str, Any], name: str, default: Any, override_name: str | None = None) -> Any:
        key = override_name or name
        return overrides.get(key, section.get(name, default))

    awg_channel = int(get(awg, "channel", 1, "awg_channel"))
    mso_channel = int(get(mso, "channel", 3, "mso_channel"))
    awg_channels = tuple(int(item) for item in get(awg, "channels", [awg_channel], "awg_channels"))
    mso_channels = tuple(int(item) for item in get(mso, "channels", [mso_channel], "mso_channels"))

    return AppConfig(
        base_dir=base_dir,
        awg_project=str(get(paths, "awg_project", "ai-awg-control")),
        mso_project=str(get(paths, "mso_project", "ai-mso-control")),
        awg_resource=str(get(instrument, "awg_resource", "")),
        awg_host=str(get(instrument, "awg_host", "")),
        awg_port=int(get(instrument, "awg_port", 5025)),
        mso_host=str(get(instrument, "mso_host", "192.168.31.195")),
        mso_port=int(get(instrument, "mso_port", 5025)),
        awg_dry_run=bool(get(instrument, "awg_dry_run", True)),
        mso_dry_run=bool(get(instrument, "mso_dry_run", False)),
        awg_channel=awg_channel,
        mso_channel=mso_channel,
        awg_channels=awg_channels,
        mso_channels=mso_channels,
        waveform=str(get(awg, "waveform", "SIN")).upper(),
        amplitude_vpp=float(get(awg, "amplitude_vpp", 1.0)),
        offset_v=float(get(awg, "offset_v", 0.0)),
        settle_time_s=float(get(awg, "settle_time_s", 0.2)),
        start_hz=float(get(sweep, "start_hz", 1000)),
        stop_hz=float(get(sweep, "stop_hz", 100000)),
        points=int(get(sweep, "points", 5)),
        mode=str(get(sweep, "mode", "linear")),
        waveform_points=int(get(mso, "waveform_points", 1000)),
        captures_per_frequency=int(get(mso, "captures_per_frequency", 1)),
        mso_capture_delay_s=float(get(mso, "capture_delay_s", 0.1, "mso_capture_delay_s")),
        summary_csv=Path(str(get(sweep, "summary_csv", "data/sweep_summary.csv"))),
        waveform_dir=Path(str(get(sweep, "waveform_dir", "data/waveforms"))),
        plot_width=int(get(sweep, "plot_width", 80)),
        plot_height=int(get(sweep, "plot_height", 20)),
        min_frequency_hz=float(get(safety, "min_frequency_hz", 1)),
        max_frequency_hz=float(get(safety, "max_frequency_hz", 1_000_000)),
        min_amplitude_vpp=float(get(safety, "min_amplitude_vpp", 0.0)),
        max_amplitude_vpp=float(get(safety, "max_amplitude_vpp", 5.0)),
        min_offset_v=float(get(safety, "min_offset_v", -2.5)),
        max_offset_v=float(get(safety, "max_offset_v", 2.5)),
    )
