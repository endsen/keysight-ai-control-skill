from __future__ import annotations

from dataclasses import dataclass


SUPPORTED_MEASUREMENTS = {
    "vpp": ":MEASure:VPP? CHANnel{channel}",
    "frequency": ":MEASure:FREQuency? CHANnel{channel}",
    "vavg": ":MEASure:VAVerage?",
    "vmax": ":MEASure:VMAX?",
    "vmin": ":MEASure:VMIN?",
}


@dataclass(frozen=True)
class ReadConfig:
    channel: int = 1
    measurements: tuple[str, ...] = ("vpp", "frequency")
    samples: int = 1
    interval_s: float = 0.1
    output_csv: str = "data/measurements.csv"


def validate_channel(channel: int) -> None:
    if channel < 1 or channel > 4:
        raise ValueError("channel must be between 1 and 4")


def validate_measurements(measurements: tuple[str, ...]) -> None:
    if not measurements:
        raise ValueError("at least one measurement is required")

    unsupported = sorted(set(measurements) - set(SUPPORTED_MEASUREMENTS))
    if unsupported:
        allowed = ", ".join(sorted(SUPPORTED_MEASUREMENTS))
        raise ValueError(f"unsupported measurements: {', '.join(unsupported)}; allowed: {allowed}")


def validate_read_config(config: ReadConfig) -> None:
    validate_channel(config.channel)
    validate_measurements(config.measurements)
    if config.samples < 1:
        raise ValueError("samples must be at least 1")
    if config.interval_s < 0:
        raise ValueError("interval_s must be non-negative")


def measurement_query(name: str, channel: int) -> str:
    validate_channel(channel)
    validate_measurements((name,))
    return SUPPORTED_MEASUREMENTS[name].format(channel=channel)


def parse_float_response(response: str) -> float:
    text = response.strip()
    if not text:
        raise ValueError("empty oscilloscope response")
    try:
        return float(text)
    except ValueError as exc:
        raise ValueError(f"cannot parse oscilloscope numeric response: {text!r}") from exc


def is_unavailable_measurement(value: float) -> bool:
    return abs(value) >= 9e37
