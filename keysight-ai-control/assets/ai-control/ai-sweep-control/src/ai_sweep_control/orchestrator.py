from __future__ import annotations

import csv
import time
from dataclasses import dataclass
from pathlib import Path

from .config import AppConfig
from .deps import add_sibling_project_paths
from .plot import ascii_waveform


@dataclass(frozen=True)
class SweepResult:
    index: int
    frequency_hz: float
    mso_channel: int
    waveform_csv: Path
    points: int
    min_voltage_v: float
    max_voltage_v: float


def make_instruments(config: AppConfig):
    add_sibling_project_paths(config.base_dir, config.awg_project, config.mso_project)

    from awg_ai_control.instruments import DryRunAWG, SocketAWG, VisaAWG
    from ai_mso_contral.oscilloscope import DryRunOscilloscope, SocketOscilloscope

    if config.awg_dry_run:
        awg = DryRunAWG()
    elif config.awg_host:
        awg = SocketAWG(config.awg_host, config.awg_port)
    else:
        awg = VisaAWG(config.awg_resource)
    scope = (
        DryRunOscilloscope()
        if config.mso_dry_run
        else SocketOscilloscope(config.mso_host, config.mso_port)
    )
    return awg, scope


def run_coordinated_sweep(config: AppConfig) -> list[SweepResult]:
    add_sibling_project_paths(config.base_dir, config.awg_project, config.mso_project)

    from awg_ai_control.safety import SafetyLimits
    from awg_ai_control.sweep import frequency_points
    from ai_mso_contral.waveform import WaveformConfig, capture_waveform

    limits = SafetyLimits(
        min_frequency_hz=config.min_frequency_hz,
        max_frequency_hz=config.max_frequency_hz,
        min_amplitude_vpp=config.min_amplitude_vpp,
        max_amplitude_vpp=config.max_amplitude_vpp,
        min_offset_v=config.min_offset_v,
        max_offset_v=config.max_offset_v,
    )
    frequencies = frequency_points(config.start_hz, config.stop_hz, config.points, config.mode)

    awg, scope = make_instruments(config)
    results: list[SweepResult] = []

    try:
        for channel in config.awg_channels:
            awg.output_off(channel=channel)
            awg.configure_waveform(
                channel=channel,
                waveform=config.waveform,
                amplitude_vpp=config.amplitude_vpp,
                offset_v=config.offset_v,
                limits=limits,
            )
        for channel in config.awg_channels:
            awg.output_on(channel=channel)

        for index, frequency_hz in enumerate(frequencies, start=1):
            print(f"\n=== Frequency {index}/{len(frequencies)}: {frequency_hz:g} Hz ===")
            for channel in config.awg_channels:
                awg.set_frequency(channel=channel, freq_hz=frequency_hz, limits=limits)
            time.sleep(config.settle_time_s)

            for mso_channel in config.mso_channels:
                print(f"\nMSO CH{mso_channel}")
                waveform_csv = waveform_path(config.waveform_dir, index, frequency_hz, mso_channel)
                rows = capture_waveform(
                    scope,
                    WaveformConfig(
                        channel=mso_channel,
                        captures=config.captures_per_frequency,
                        capture_interval_s=0.0,
                        points=config.waveform_points,
                        output_csv=str(waveform_csv),
                    ),
                )
                voltages = [row["voltage_v"] for row in rows]
                print(ascii_waveform(voltages, width=config.plot_width, height=config.plot_height))

                result = SweepResult(
                    index=index,
                    frequency_hz=frequency_hz,
                    mso_channel=mso_channel,
                    waveform_csv=waveform_csv,
                    points=len(rows),
                    min_voltage_v=min(voltages),
                    max_voltage_v=max(voltages),
                )
                results.append(result)
                if config.mso_capture_delay_s > 0:
                    time.sleep(config.mso_capture_delay_s)
            write_summary(config.summary_csv, results)
    finally:
        for channel in config.awg_channels:
            awg.output_off(channel=channel)
        awg.close()
        scope.close()

    return results


def waveform_path(directory: Path, index: int, frequency_hz: float, mso_channel: int | None = None) -> Path:
    safe_frequency = f"{frequency_hz:.6g}".replace(".", "p")
    channel_part = "" if mso_channel is None else f"_ch{mso_channel}"
    return directory / f"{index:04d}_{safe_frequency}Hz{channel_part}_waveform.csv"


def write_summary(path: Path, results: list[SweepResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "index",
                "frequency_hz",
                "mso_channel",
                "waveform_csv",
                "points",
                "min_voltage_v",
                "max_voltage_v",
            ],
        )
        writer.writeheader()
        for result in results:
            writer.writerow(
                {
                    "index": result.index,
                    "frequency_hz": result.frequency_hz,
                    "mso_channel": result.mso_channel,
                    "waveform_csv": str(result.waveform_csv),
                    "points": result.points,
                    "min_voltage_v": result.min_voltage_v,
                    "max_voltage_v": result.max_voltage_v,
                }
            )
