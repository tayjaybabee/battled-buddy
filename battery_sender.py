"""
Author: Taylor B. | Inspyre-Softworks
Project: UNO Q Laptop Battery Matrix
File: battery_sender.py

Description:
    Sends the laptop battery percentage and charging state to an Arduino UNO Q
    over USB serial.

    The Arduino expects serial lines formatted as:

        percentage,charging

    Example:

        73,1

    Where:

        73:
            Battery percentage.

        1:
            Laptop is plugged in / charging.

        0:
            Laptop is not plugged in / not charging.

Dependencies:
    psutil
    pyserial

Example Usage:
    python battery_sender.py --port COM7

    python battery_sender.py --interval 5

    python battery_sender.py --dry-run
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass
from typing import NoReturn

import psutil
import serial
from serial import SerialException
from serial.tools import list_ports


@dataclass(frozen=True)
class BatteryStatus:
    """
    Represents the current laptop battery state.

    Properties:
        percentage:
            The current battery percentage from 0 to 100.

        is_charging:
            Whether the laptop is plugged in / charging.
    """

    percentage: int
    is_charging: bool

    @property
    def charging_flag(self) -> int:
        """
        Returns:
            1 if charging, otherwise 0.
        """

        return 1 if self.is_charging else 0

    def to_serial_payload(self) -> bytes:
        """
        Converts the battery status to the Arduino serial protocol.

        Returns:
            A UTF-8 encoded payload like b'73,1\\n'.
        """

        return f'{self.percentage},{self.charging_flag}\n'.encode('utf-8')


@dataclass(frozen=True)
class BatterySenderConfig:
    """
    Configuration for the battery sender.

    Properties:
        port:
            Serial port for the Arduino, such as COM7 or /dev/ttyACM0.
            If None, the program attempts to auto-detect the Arduino.

        baud_rate:
            Serial baud rate. Must match the Arduino sketch.

        interval:
            Seconds between battery updates.

        dry_run:
            If True, prints payloads without opening a serial connection.

        send_only_on_change:
            If True, only sends when the battery percentage or charging state changes.
    """

    port: str | None = None
    baud_rate: int = 115200
    interval: float = 10.0
    dry_run: bool = False
    send_only_on_change: bool = False


class ArduinoPortDetector:
    """
    Detects likely Arduino serial ports.
    """

    ARDUINO_HINTS = (
        'arduino',
        'uno',
        'uno q',
        '2341',
    )

    def detect(self) -> str:
        """
        Attempts to find an Arduino-like serial port.

        Returns:
            The detected serial port device name.

        Raises:
            RuntimeError:
                If no likely Arduino serial port is found.
        """

        ports = list(list_ports.comports())

        for port in ports:
            searchable_text = f'{port.device} {port.description} {port.hwid}'.lower()

            if any(hint in searchable_text for hint in self.ARDUINO_HINTS):
                return port.device

        available_ports = ', '.join(
            f'{port.device} ({port.description})'
            for port in ports
        )

        if not available_ports:
            available_ports = 'none'

        raise RuntimeError(
            f'Could not auto-detect Arduino port. Available ports: {available_ports}'
        )


class LaptopBatteryReader:
    """
    Reads battery status from the host laptop.
    """

    def read(self) -> BatteryStatus:
        """
        Reads the current laptop battery status.

        Returns:
            A BatteryStatus instance.

        Raises:
            RuntimeError:
                If no battery is detected.
        """

        battery = psutil.sensors_battery()

        if battery is None:
            raise RuntimeError(
                'No laptop battery detected. Either this is a desktop, '
                'or your OS is refusing to share its battery secrets.'
            )

        return BatteryStatus(
            percentage=round(battery.percent),
            is_charging=bool(battery.power_plugged),
        )


class BatteryMatrixSender:
    """
    Sends laptop battery status updates to the Arduino UNO Q.

    Parameters:
        config:
            Runtime configuration for serial communication and update behavior.

        battery_reader:
            Reader used to retrieve the laptop battery status.

        port_detector:
            Detector used when no serial port is manually provided.
    """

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
        """
        Resolves the serial port.

        Returns:
            The configured port or an auto-detected port.
        """

        if self.config.port:
            return self.config.port

        return self.port_detector.detect()

    def should_send(self, status: BatteryStatus) -> bool:
        """
        Decides whether the given status should be sent.

        Parameters:
            status:
                Current battery status.

        Returns:
            True if the status should be sent.
        """

        if not self.config.send_only_on_change:
            return True

        return status != self._last_status

    def send_payload(self, connection: serial.Serial, status: BatteryStatus) -> None:
        """
        Sends one battery status payload over serial.

        Parameters:
            connection:
                Open serial connection.

            status:
                Battery status to send.
        """

        payload = status.to_serial_payload()

        connection.write(payload)
        connection.flush()

        self._last_status = status

    def print_status(self, status: BatteryStatus, *, sent: bool) -> None:
        """
        Prints current battery status to the terminal.

        Parameters:
            status:
                Battery status that was read.

            sent:
                Whether the status was sent to the Arduino.
        """

        charging_text = 'charging' if status.is_charging else 'not charging'
        action_text = 'sent' if sent else 'unchanged'

        print(
            f'{action_text}: {status.percentage},{status.charging_flag} '
            f'({status.percentage}, {charging_text})'
        )

    def run_dry(self) -> NoReturn:
        """
        Runs without opening a serial connection.

        Useful for testing the battery-reading side before plugging in the Arduino.
        """

        while True:
            status = self.battery_reader.read()
            should_send = self.should_send(status)

            if should_send:
                self._last_status = status

            self.print_status(status, sent=should_send)
            time.sleep(self.config.interval)

    def run_serial(self) -> NoReturn:
        """
        Opens the serial connection and continuously sends battery updates.
        """

        port = self.resolve_port()

        print(f'Opening serial connection on {port} at {self.config.baud_rate} baud...')

        with serial.Serial(port, self.config.baud_rate, timeout=2) as connection:
            # Many Arduino boards reset when the serial port opens.
            # This gives the board a moment to reboot before we start yelling numbers at it.
            time.sleep(2)

            print('Connected. Sending battery updates. Press Ctrl+C to stop.')

            while True:
                status = self.battery_reader.read()
                should_send = self.should_send(status)

                if should_send:
                    self.send_payload(connection, status)

                self.print_status(status, sent=should_send)
                time.sleep(self.config.interval)

    def run(self) -> None:
        """
        Starts the sender.
        """

        if self.config.dry_run:
            self.run_dry()

        self.run_serial()


class ArgumentParserFactory:
    """
    Builds the command-line argument parser.
    """

    @staticmethod
    def create() -> argparse.ArgumentParser:
        """
        Creates the argument parser.

        Returns:
            Configured ArgumentParser instance.
        """

        parser = argparse.ArgumentParser(
            description='Send laptop battery percentage and charging state to an Arduino UNO Q.'
        )

        parser.add_argument(
            '--port',
            help='Arduino serial port, for example COM7 or /dev/ttyACM0.',
        )

        parser.add_argument(
            '--baud-rate',
            type=int,
            default=115200,
            help='Serial baud rate. Default: 115200.',
        )

        parser.add_argument(
            '--interval',
            type=float,
            default=10.0,
            help='Seconds between updates. Default: 10.',
        )

        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Print battery payloads without opening a serial connection.',
        )

        parser.add_argument(
            '--send-only-on-change',
            action='store_true',
            help='Only send updates when battery percentage or charging state changes.',
        )

        return parser


def build_config(args: argparse.Namespace) -> BatterySenderConfig:
    """
    Builds a BatterySenderConfig from parsed command-line arguments.

    Parameters:
        args:
            Parsed argparse namespace.

    Returns:
        BatterySenderConfig instance.
    """

    return BatterySenderConfig(
        port=args.port,
        baud_rate=args.baud_rate,
        interval=args.interval,
        dry_run=args.dry_run,
        send_only_on_change=args.send_only_on_change,
    )


def main() -> int:
    """
    Program entry point.

    Returns:
        Exit status code.
    """

    parser = ArgumentParserFactory.create()
    args = parser.parse_args()
    config = build_config(args)

    sender = BatteryMatrixSender(config)

    try:
        sender.run()

    except KeyboardInterrupt:
        print('\nStopped. Battery goblin dismissed politely.')
        return 0

    except SerialException as error:
        print(f'Serial error: {error}', file=sys.stderr)
        return 1

    except RuntimeError as error:
        print(f'Runtime error: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
