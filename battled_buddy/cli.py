"""Command-line interface for BattLED Buddy."""

from __future__ import annotations

import argparse
import sys

from serial import SerialException

from battled_buddy import __version__
from battled_buddy.sender import (
    ArduinoPortDetector,
    BatteryMatrixSender,
    BatterySenderConfig,
)


def build_argument_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""

    parser = argparse.ArgumentParser(
        prog="battled-buddy",
        description=(
            "Send laptop battery percentage and charging state "
            "to an Arduino LED matrix over serial."
        ),
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--port",
        help="Arduino serial port, for example COM7 or /dev/ttyACM0.",
    )
    parser.add_argument(
        "--baud-rate",
        type=int,
        default=115200,
        help="Serial baud rate. Default: 115200.",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=10.0,
        help="Seconds between updates. Default: 10.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print battery payloads without opening a serial connection.",
    )
    parser.add_argument(
        "--send-only-on-change",
        action="store_true",
        help="Only send updates when battery percentage or charging state changes.",
    )
    parser.add_argument(
        "--list-ports",
        action="store_true",
        help="List detected serial ports and exit.",
    )
    parser.add_argument(
        "--send-once",
        action="store_true",
        help="Read and send the current battery status once, then exit.",
    )

    return parser


def build_config(args: argparse.Namespace) -> BatterySenderConfig:
    """Build runtime config from parsed CLI args."""

    return BatterySenderConfig(
        port=args.port,
        baud_rate=args.baud_rate,
        interval=args.interval,
        dry_run=args.dry_run,
        send_only_on_change=args.send_only_on_change,
    )


def print_available_ports(detector: ArduinoPortDetector | None = None) -> int:
    """Print available serial ports and return an exit code."""

    detector = detector or ArduinoPortDetector()
    ports = detector.available_ports()

    if not ports:
        print("No serial ports detected.")
        return 0

    for port in ports:
        print(f"{port.device}: {port.description} [{port.hwid}]")

    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""

    parser = build_argument_parser()
    args = parser.parse_args(argv)

    if args.list_ports:
        return print_available_ports()

    config = build_config(args)
    sender = BatteryMatrixSender(config)

    try:
        if args.send_once:
            if config.dry_run:
                sender.run_once()
            else:
                port = sender.resolve_port()
                print(
                    f"Opening serial connection on {port} at {config.baud_rate} baud..."
                )
                import serial

                with serial.Serial(port, config.baud_rate, timeout=2) as connection:
                    sender.run_once(connection)
            return 0

        sender.run()
        return 0
    except KeyboardInterrupt:
        print("\nStopped. Battery goblin dismissed politely.")
        return 0
    except SerialException as error:
        print(f"Serial error: {error}", file=sys.stderr)
        return 1
    except RuntimeError as error:
        print(f"Runtime error: {error}", file=sys.stderr)
        return 1
