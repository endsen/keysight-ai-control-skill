from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyLimits:
    min_frequency_hz: float = 1.0
    max_frequency_hz: float = 1_000_000.0
    min_amplitude_vpp: float = 0.0
    max_amplitude_vpp: float = 5.0
    min_offset_v: float = -2.5
    max_offset_v: float = 2.5


def validate_channel(channel: int) -> None:
    if channel not in (1, 2):
        raise ValueError("channel must be 1 or 2")


def validate_frequency(freq_hz: float, limits: SafetyLimits) -> None:
    if not limits.min_frequency_hz <= freq_hz <= limits.max_frequency_hz:
        raise ValueError(
            f"frequency {freq_hz:g} Hz is outside safe range "
            f"{limits.min_frequency_hz:g}..{limits.max_frequency_hz:g} Hz"
        )


def validate_amplitude(amplitude_vpp: float, limits: SafetyLimits) -> None:
    if not limits.min_amplitude_vpp <= amplitude_vpp <= limits.max_amplitude_vpp:
        raise ValueError(
            f"amplitude {amplitude_vpp:g} Vpp is outside safe range "
            f"{limits.min_amplitude_vpp:g}..{limits.max_amplitude_vpp:g} Vpp"
        )


def validate_offset(offset_v: float, limits: SafetyLimits) -> None:
    if not limits.min_offset_v <= offset_v <= limits.max_offset_v:
        raise ValueError(
            f"offset {offset_v:g} V is outside safe range "
            f"{limits.min_offset_v:g}..{limits.max_offset_v:g} V"
        )

