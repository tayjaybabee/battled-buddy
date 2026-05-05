"""Core battery reading and serial sending logic for BattLED Buddy."""

from __future__ import annotations

import time
from dataclasses import dataclass
from types import SimpleNamespace
from typing import NoReturn

import psutil
import serial
from serial.tools import list_ports


@dataclass(frozen=True)
class BatteryStatus:
    """Represents the current host battery state."""

    percentage: int
    is_charging: bool

    @property
    def charging_flag(self) -> int:
        """Return `1` when charging, otherwise `0`."""

        return 1 if self.is_charging else 0

    def to_serial_payload(self) -> bytes:
        """Return the UTF-8 serial payload expected by the Arduino sketch."""

        return f"{self.percentage},{self.charging_flag}\n".encode("utf-8")


@dataclass(frozen=True)
class BatterySenderConfig:
    """Runtime configuration for the battery sender."""

    port: str | None = None
    baud_rate: int = 115200
    interval: float = 10.0
    dry_run: bool = False
    send_only_on_change: bool = False


class ArduinoPortDetector:
    """Detect likely Arduino serial ports."""

    ARDUINO_HINTS = (
        "arduino",
        "uno",
        "uno q",
        "2341",
    )

    def available_ports(self) -> list[SimpleNamespace]:
        """Return serial ports in a test-friendly normalized shape."""

        return [
            SimpleNamespace(
                device=port.device,
                description=port.description,
                hwid=port.hwid,
            )
            for port in list_ports.comports()
        ]

    def detect(self) -> str:
        """Return the detected Arduino serial port name."""

        ports = self.available_ports()

        for port in ports:
            searchable_text = f"{port.device} {port.description} {port.hwid}".lower()
            if any(hint in searchable_text for hint in self.ARDUINO_HINTS):
                return port.device

        available_ports = ", ".join(
            f"{port.device} ({port.description})"
            for port in ports
        )

        if not available_ports:
            available_ports = "none"

        raise RuntimeError(
            f"Could not auto-detect Arduino port. Available ports: {available_ports}"
        )


class LaptopBatteryReader:
    """Read battery status from the host computer."""

    def read(self) -> BatteryStatus:
        """Read the current battery status."""

        battery = psutil.sensors_battery()

        if battery is None:
            raise RuntimeError(
                "No laptop battery detected. Either this is a desktop, "
                "or your OS is refusing to share its battery secrets."
            )

        return BatteryStatus(
            percentage=round(battery.percent),
            is_charging=bool(battery.power_plugged),
        )


class BatteryMatrixSender:
    """Send host battery status updates to the Arduino display."""

    def __init__(
        self,
        config: BatterySenderConfig,
        battery_reader: LaptopBatteryReader | None = None,
        port_detector: ArduinoPortDetector | None = None,
    ) -> None:
        self.config = config
        self.battery_reader = battery_reader or LaptopBatteryReader()
        self.port_detector = port_detector or ArduinoPortDetector()
        self._last_status: BatteryStatus | None = None

    def resolve_port(self) -> str:
        """Return the configured port or an auto-detected port."""

        if self.config.port:
            return self.config.port

        return self.port_detector.detect()

    def should_send(self, status: BatteryStatus) -> bool:
        """Return whether a status update should be sent."""

        if not self.config.send_only_on_change:
            return True

        return status != self._last_status

    def send_payload(self, connection: serial.Serial, status: BatteryStatus) -> None:
        """Write one battery payload to an open serial connection."""

        connection.write(status.to_serial_payload())
        connection.flush()
        self._last_status = status

    def print_status(self, status: BatteryStatus, *, sent: bool) -> None:
        """Print a human-readable status line."""

        charging_text = "charging" if status.is_charging else "not charging"
        action_text = "sent" if sent else "unchanged"

        print(
            f"{action_text}: {status.percentage},{status.charging_flag} "
            f"({status.percentage}, {charging_text})"
        )

    def run_dry(self) -> NoReturn:
        """Run forever without opening a serial connection."""

        while True:
            self.run_once()
            time.sleep(self.config.interval)

    def run_serial(self) -> NoReturn:
        """Run forever with a serial connection open."""

        port = self.resolve_port()
        print(f"Opening serial connection on {port} at {self.config.baud_rate} baud...")

        with serial.Serial(port, self.config.baud_rate, timeout=2) as connection:
            # Many Arduino boards reset when the serial port opens.
            time.sleep(2)
            print("Connected. Sending battery updates. Press Ctrl+C to stop.")

            while True:
                self.run_once(connection)
                time.sleep(self.config.interval)

    def run_once(self, connection: serial.Serial | None = None) -> None:
        """Read, optionally send, and print a single battery update."""

        status = self.battery_reader.read()
        should_send = self.should_send(status)

        if connection is not None and should_send:
            self.send_payload(connection, status)
        elif should_send:
            self._last_status = status

        self.print_status(status, sent=should_send)

    def run(self) -> None:
        """Start the sender."""

        if self.config.dry_run:
            self.run_dry()

        self.run_serial()
