from __future__ import annotations

import socket
from dataclasses import dataclass, field

from .measurements import measurement_query, parse_float_response


class Oscilloscope:
    def write(self, command: str) -> None:
        raise NotImplementedError

    def query(self, command: str) -> str:
        raise NotImplementedError

    def read_measurement(self, name: str, *, channel: int) -> float:
        raise NotImplementedError

    def close(self) -> None:
        pass


@dataclass
class DryRunOscilloscope(Oscilloscope):
    commands: list[str] = field(default_factory=list)
    values: dict[str, float] = field(
        default_factory=lambda: {
            "vpp": 1.0,
            "frequency": 1000.0,
            "vavg": 0.0,
            "vmax": 0.5,
            "vmin": -0.5,
        }
    )

    def read_measurement(self, name: str, *, channel: int) -> float:
        command = measurement_query(name, channel)
        self.commands.append(command)
        value = self.values[name]
        print(f"[dry-run] MSO << {command}")
        print(f"[dry-run] MSO >> {value}")
        return value

    def write(self, command: str) -> None:
        self.commands.append(command)
        print(f"[dry-run] MSO << {command}")

    def query(self, command: str) -> str:
        self.commands.append(command)
        print(f"[dry-run] MSO << {command}")
        if command == ":WAVeform:POINts?":
            return "5\n"
        if command == ":WAVeform:XINCrement?":
            return "1e-6\n"
        if command == ":WAVeform:XORigin?":
            return "0\n"
        if command == ":WAVeform:DATA?":
            return "0.0,0.1,0.2,0.1,0.0\n"
        return "0\n"


class VisaOscilloscope(Oscilloscope):
    def __init__(self, resource: str, timeout_ms: int = 5000) -> None:
        try:
            import pyvisa
        except ImportError as exc:
            raise RuntimeError("pyvisa is required for real oscilloscope reads") from exc

        rm = pyvisa.ResourceManager()
        self.instrument = rm.open_resource(resource)
        self.instrument.timeout = timeout_ms
        idn = self.instrument.query("*IDN?").strip()
        print(f"Connected oscilloscope: {idn}")

    def read_measurement(self, name: str, *, channel: int) -> float:
        command = measurement_query(name, channel)
        response = self.instrument.query(command)
        return parse_float_response(response)

    def write(self, command: str) -> None:
        self.instrument.write(command)

    def query(self, command: str) -> str:
        return self.instrument.query(command)

    def close(self) -> None:
        self.instrument.close()


class SocketOscilloscope(Oscilloscope):
    def __init__(self, host: str, port: int = 5025, timeout_s: float = 15.0) -> None:
        self.sock = socket.create_connection((host, port), timeout=timeout_s)
        self.sock.settimeout(timeout_s)
        idn = self.query("*IDN?").strip()
        print(f"Connected oscilloscope: {idn}")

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

    def read_measurement(self, name: str, *, channel: int) -> float:
        command = measurement_query(name, channel)
        response = self.query(command)
        return parse_float_response(response)

    def close(self) -> None:
        self.sock.close()
