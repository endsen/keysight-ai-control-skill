from __future__ import annotations

import csv
import time
from dataclasses import dataclass
from pathlib import Path

from .measurements import validate_channel
from .oscilloscope import Oscilloscope


@dataclass(frozen=True)
class WaveformConfig:
    channel: int = 1
    captures: int = 1
    capture_interval_s: float = 0.0
    points: int | None = None
    output_csv: str = "data/waveform.csv"


def validate_waveform_config(config: WaveformConfig) -> None:
    validate_channel(config.channel)
    if config.captures < 1:
        raise ValueError("captures must be at least 1")
    if config.capture_interval_s < 0:
        raise ValueError("capture_interval_s must be non-negative")
    if config.points is not None and config.points < 1:
        raise ValueError("points must be at least 1")


def parse_ascii_waveform(response: str) -> list[float]:
    text = response.strip()
    if not text:
        raise ValueError("empty waveform response")
    return [float(item) for item in text.split(",") if item.strip()]


def limited_points(voltages: list[float], limit: int | None) -> list[tuple[int, float]]:
    indexed = list(enumerate(voltages))
    if limit is None or len(indexed) <= limit:
        return indexed
    if limit == 1:
        return [indexed[0]]

    step = (len(indexed) - 1) / (limit - 1)
    selected: list[tuple[int, float]] = []
    seen: set[int] = set()
    for output_index in range(limit):
        source_index = round(output_index * step)
        if source_index not in seen:
            selected.append(indexed[source_index])
            seen.add(source_index)
    return selected


def capture_waveform(scope: Oscilloscope, config: WaveformConfig) -> list[dict[str, float]]:
    validate_waveform_config(config)
    rows: list[dict[str, float]] = []

    scope.write(f":WAVeform:SOURce CHANnel{config.channel}")
    scope.write(":WAVeform:FORMat ASCII")
    if config.points is not None:
        scope.write(f":WAVeform:POINts {config.points}")

    for capture_index in range(1, config.captures + 1):
        x_increment = float(scope.query(":WAVeform:XINCrement?").strip())
        x_origin = float(scope.query(":WAVeform:XORigin?").strip())
        voltages = parse_ascii_waveform(scope.query(":WAVeform:DATA?"))

        for point_index, voltage in limited_points(voltages, config.points):
            rows.append(
                {
                    "capture": float(capture_index),
                    "point": float(point_index),
                    "time_s": x_origin + point_index * x_increment,
                    "voltage_v": voltage,
                }
            )

        if capture_index < config.captures:
            time.sleep(config.capture_interval_s)

    write_waveform_csv(Path(config.output_csv), rows)
    return rows


def write_waveform_csv(path: Path, rows: list[dict[str, float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["capture", "point", "time_s", "voltage_v"])
        writer.writeheader()
        writer.writerows(rows)
