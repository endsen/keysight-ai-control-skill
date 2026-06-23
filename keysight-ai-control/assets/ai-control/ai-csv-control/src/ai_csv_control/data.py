from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Waveform:
    frequency_hz: float
    mso_channel: int | None
    csv_path: Path
    times_s: list[float]
    voltages_v: list[float]
    min_voltage_v: float
    max_voltage_v: float


REQUIRED_SUMMARY_COLUMNS = {"frequency_hz", "waveform_csv"}
REQUIRED_WAVEFORM_COLUMNS = {"time_s", "voltage_v"}


def read_summary(summary_path: Path) -> list[dict[str, str]]:
    with summary_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("summary CSV has no header")
        missing = REQUIRED_SUMMARY_COLUMNS - set(reader.fieldnames)
        if missing:
            raise ValueError(f"summary CSV missing required columns: {', '.join(sorted(missing))}")
        return list(reader)


def resolve_waveform_path(summary_path: Path, waveform_csv: str) -> Path:
    path = Path(waveform_csv)
    if path.is_absolute():
        return path
    summary_relative = (summary_path.parent / path).resolve()
    if summary_relative.exists():
        return summary_relative

    project_relative = (summary_path.parent.parent / path).resolve()
    if project_relative.exists():
        return project_relative

    return summary_relative


def read_waveform_csv(path: Path, max_points: int | None = None) -> tuple[list[float], list[float]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"waveform CSV has no header: {path}")
        missing = REQUIRED_WAVEFORM_COLUMNS - set(reader.fieldnames)
        if missing:
            raise ValueError(f"waveform CSV missing required columns: {path}: {', '.join(sorted(missing))}")
        rows = [(float(row["time_s"]), float(row["voltage_v"])) for row in reader]

    if not rows:
        raise ValueError(f"waveform CSV has no data rows: {path}")

    rows = downsample_rows(rows, max_points)
    return [row[0] for row in rows], [row[1] for row in rows]


def downsample_rows(rows: list[tuple[float, float]], max_points: int | None) -> list[tuple[float, float]]:
    if max_points is None or len(rows) <= max_points:
        return rows
    if max_points < 2:
        raise ValueError("max_points must be at least 2")
    step = (len(rows) - 1) / (max_points - 1)
    return [rows[round(index * step)] for index in range(max_points)]


def load_waveforms(summary_path: Path, max_points: int | None = None) -> list[Waveform]:
    waveforms: list[Waveform] = []
    for row in read_summary(summary_path):
        csv_path = resolve_waveform_path(summary_path, row["waveform_csv"])
        times, voltages = read_waveform_csv(csv_path, max_points=max_points)
        waveforms.append(
            Waveform(
                frequency_hz=float(row["frequency_hz"]),
                mso_channel=int(row["mso_channel"]) if row.get("mso_channel") else None,
                csv_path=csv_path,
                times_s=times,
                voltages_v=voltages,
                min_voltage_v=min(voltages),
                max_voltage_v=max(voltages),
            )
        )
    return waveforms
