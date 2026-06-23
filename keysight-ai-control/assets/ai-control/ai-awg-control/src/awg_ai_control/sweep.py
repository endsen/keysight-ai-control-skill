from __future__ import annotations

import csv
import math
import time
from dataclasses import dataclass
from pathlib import Path

from .instruments import AWG
from .safety import SafetyLimits, validate_amplitude, validate_frequency, validate_offset


@dataclass(frozen=True)
class SweepConfig:
    start_hz: float
    stop_hz: float
    points: int
    mode: str = "linear"
    channel: int = 1
    amplitude_vpp: float = 1.0
    offset_v: float = 0.0
    settle_time_s: float = 0.1
    output_csv: Path = Path("data/sweep.csv")


def frequency_points(start_hz: float, stop_hz: float, points: int, mode: str) -> list[float]:
    if points < 1:
        raise ValueError("points must be at least 1")
    if start_hz <= 0 or stop_hz <= 0:
        raise ValueError("start_hz and stop_hz must be positive")
    if points == 1:
        return [start_hz]

    if mode == "linear":
        step = (stop_hz - start_hz) / (points - 1)
        return [start_hz + step * index for index in range(points)]

    if mode == "log":
        log_start = math.log10(start_hz)
        log_stop = math.log10(stop_hz)
        step = (log_stop - log_start) / (points - 1)
        return [10 ** (log_start + step * index) for index in range(points)]

    raise ValueError("mode must be 'linear' or 'log'")


def validate_sweep(config: SweepConfig, limits: SafetyLimits) -> list[float]:
    validate_amplitude(config.amplitude_vpp, limits)
    validate_offset(config.offset_v, limits)
    freqs = frequency_points(config.start_hz, config.stop_hz, config.points, config.mode)
    for freq in freqs:
        validate_frequency(freq, limits)
    return freqs


def run_sweep(awg: AWG, config: SweepConfig, limits: SafetyLimits) -> list[dict[str, float]]:
    freqs = validate_sweep(config, limits)
    rows: list[dict[str, float]] = []

    awg.output_off(channel=config.channel)
    awg.configure_sine(
        channel=config.channel,
        amplitude_vpp=config.amplitude_vpp,
        offset_v=config.offset_v,
        limits=limits,
    )
    awg.output_on(channel=config.channel)

    try:
        for index, freq in enumerate(freqs, start=1):
            awg.set_frequency(channel=config.channel, freq_hz=freq, limits=limits)
            time.sleep(config.settle_time_s)
            rows.append(
                {
                    "index": float(index),
                    "frequency_hz": float(freq),
                    "amplitude_vpp_set": float(config.amplitude_vpp),
                    "offset_v_set": float(config.offset_v),
                }
            )
    finally:
        awg.output_off(channel=config.channel)

    write_csv(config.output_csv, rows)
    return rows


def write_csv(path: Path, rows: list[dict[str, float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["index", "frequency_hz", "amplitude_vpp_set", "offset_v_set"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

