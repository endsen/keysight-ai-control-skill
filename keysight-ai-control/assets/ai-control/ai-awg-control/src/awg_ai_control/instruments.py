from __future__ import annotations

import socket
from dataclasses import dataclass, field

from .safety import (
    SafetyLimits,
    validate_amplitude,
    validate_channel,
    validate_frequency,
    validate_offset,
)


ALLOWED_WAVEFORMS = {"SIN", "SQU", "RAMP", "PULS", "NOIS", "DC"}


def validate_waveform(waveform: str) -> str:
    normalized = waveform.upper()
    if normalized not in ALLOWED_WAVEFORMS:
        allowed = ", ".join(sorted(ALLOWED_WAVEFORMS))
        raise ValueError(f"waveform must be one of: {allowed}")
    return normalized


class AWG:
    def configure_waveform(
        self,
        *,
        channel: int,
        waveform: str,
        amplitude_vpp: float,
        offset_v: float,
        limits: SafetyLimits,
    ) -> None:
        raise NotImplementedError

    def set_frequency(self, *, channel: int, freq_hz: float, limits: SafetyLimits) -> None:
        raise NotImplementedError

    def output_on(self, *, channel: int) -> None:
        raise NotImplementedError

    def output_off(self, *, channel: int) -> None:
        raise NotImplementedError

    def close(self) -> None:
        pass

    def configure_sine(
        self,
        *,
        channel: int,
        amplitude_vpp: float,
        offset_v: float,
        limits: SafetyLimits,
    ) -> None:
        self.configure_waveform(
            channel=channel,
            waveform="SIN",
            amplitude_vpp=amplitude_vpp,
            offset_v=offset_v,
            limits=limits,
        )


@dataclass
class DryRunAWG(AWG):
    commands: list[str] = field(default_factory=list)

    def _write(self, command: str) -> None:
        self.commands.append(command)
        print(f"[dry-run] AWG << {command}")

    def configure_waveform(
        self,
        *,
        channel: int,
        waveform: str,
        amplitude_vpp: float,
        offset_v: float,
        limits: SafetyLimits,
    ) -> None:
        validate_channel(channel)
        waveform = validate_waveform(waveform)
        validate_amplitude(amplitude_vpp, limits)
        validate_offset(offset_v, limits)
        self._write(f"SOUR{channel}:FUNC {waveform}")
        if waveform == "RAMP":
            self._write(f"SOUR{channel}:FUNC:RAMP:SYMM 50")
        self._write(f"SOUR{channel}:VOLT {amplitude_vpp}")
        self._write(f"SOUR{channel}:VOLT:OFFS {offset_v}")

    def set_frequency(self, *, channel: int, freq_hz: float, limits: SafetyLimits) -> None:
        validate_channel(channel)
        validate_frequency(freq_hz, limits)
        self._write(f"SOUR{channel}:FREQ {freq_hz}")

    def output_on(self, *, channel: int) -> None:
        validate_channel(channel)
        self._write(f"OUTP{channel} ON")

    def output_off(self, *, channel: int) -> None:
        validate_channel(channel)
        self._write(f"OUTP{channel} OFF")


class VisaAWG(AWG):
    def __init__(self, resource: str, timeout_ms: int = 5000) -> None:
        try:
            import pyvisa
        except ImportError as exc:
            raise RuntimeError("pyvisa is required for real instrument control") from exc

        rm = pyvisa.ResourceManager()
        self.instrument = rm.open_resource(resource)
        self.instrument.timeout = timeout_ms
        idn = self.instrument.query("*IDN?").strip()
        print(f"Connected AWG: {idn}")

    def configure_waveform(
        self,
        *,
        channel: int,
        waveform: str,
        amplitude_vpp: float,
        offset_v: float,
        limits: SafetyLimits,
    ) -> None:
        validate_channel(channel)
        waveform = validate_waveform(waveform)
        validate_amplitude(amplitude_vpp, limits)
        validate_offset(offset_v, limits)
        self.instrument.write(f"SOUR{channel}:FUNC {waveform}")
        if waveform == "RAMP":
            self.instrument.write(f"SOUR{channel}:FUNC:RAMP:SYMM 50")
        self.instrument.write(f"SOUR{channel}:VOLT {amplitude_vpp}")
        self.instrument.write(f"SOUR{channel}:VOLT:OFFS {offset_v}")

    def set_frequency(self, *, channel: int, freq_hz: float, limits: SafetyLimits) -> None:
        validate_channel(channel)
        validate_frequency(freq_hz, limits)
        self.instrument.write(f"SOUR{channel}:FREQ {freq_hz}")

    def output_on(self, *, channel: int) -> None:
        validate_channel(channel)
        self.instrument.write(f"OUTP{channel} ON")

    def output_off(self, *, channel: int) -> None:
        validate_channel(channel)
        self.instrument.write(f"OUTP{channel} OFF")

    def close(self) -> None:
        self.instrument.close()


class SocketAWG(AWG):
    def __init__(self, host: str, port: int = 5025, timeout_s: float = 10.0) -> None:
        self.sock = socket.create_connection((host, port), timeout=timeout_s)
        self.sock.settimeout(timeout_s)
        idn = self.query("*IDN?").strip()
        print(f"Connected AWG: {idn}")

    def write(self, command: str) -> None:
        self.sock.sendall((command + "\n").encode("ascii"))

    def query(self, command: str) -> str:
        self.write(command)
        chunks: list[bytes] = []
        while True:
            chunk = self.sock.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
            if b"\n" in chunk:
                break
        return b"".join(chunks).decode("ascii", errors="replace")

    def configure_waveform(
        self,
        *,
        channel: int,
        waveform: str,
        amplitude_vpp: float,
        offset_v: float,
        limits: SafetyLimits,
    ) -> None:
        validate_channel(channel)
        waveform = validate_waveform(waveform)
        validate_amplitude(amplitude_vpp, limits)
        validate_offset(offset_v, limits)
        self.write(f"SOUR{channel}:FUNC {waveform}")
        if waveform == "RAMP":
            self.write(f"SOUR{channel}:FUNC:RAMP:SYMM 50")
        self.write(f"SOUR{channel}:VOLT {amplitude_vpp}")
        self.write(f"SOUR{channel}:VOLT:OFFS {offset_v}")

    def set_frequency(self, *, channel: int, freq_hz: float, limits: SafetyLimits) -> None:
        validate_channel(channel)
        validate_frequency(freq_hz, limits)
        self.write(f"SOUR{channel}:FREQ {freq_hz}")

    def output_on(self, *, channel: int) -> None:
        validate_channel(channel)
        self.write(f"OUTP{channel} ON")

    def output_off(self, *, channel: int) -> None:
        validate_channel(channel)
        self.write(f"OUTP{channel} OFF")

    def close(self) -> None:
        self.sock.close()
