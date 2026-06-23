from __future__ import annotations

import csv
import time
from pathlib import Path

from .measurements import ReadConfig, is_unavailable_measurement, validate_read_config
from .oscilloscope import Oscilloscope


def read_measurements(scope: Oscilloscope, config: ReadConfig) -> list[dict[str, float]]:
    validate_read_config(config)
    rows: list[dict[str, float]] = []

    for sample_index in range(1, config.samples + 1):
        row: dict[str, float] = {"sample": float(sample_index)}
        for name in config.measurements:
            value = scope.read_measurement(name, channel=config.channel)
            if is_unavailable_measurement(value):
                print(f"Warning: {name} measurement is unavailable on sample {sample_index}")
            row[name] = value
        rows.append(row)

        if sample_index < config.samples:
            time.sleep(config.interval_s)

    write_csv(Path(config.output_csv), rows, ["sample", *config.measurements])
    return rows


def write_csv(path: Path, rows: list[dict[str, float]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
