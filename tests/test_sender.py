from __future__ import annotations

from types import SimpleNamespace

import pytest

from battled_buddy.sender import (
    ArduinoPortDetector,
    BatteryMatrixSender,
    BatterySenderConfig,
    BatteryStatus,
    LaptopBatteryReader,
)


class DummyConnection:
    def __init__(self) -> None:
        self.payloads: list[bytes] = []
        self.flushed = False

    def write(self, payload: bytes) -> None:
        self.payloads.append(payload)

    def flush(self) -> None:
        self.flushed = True


def test_battery_status_serial_payload_uses_expected_protocol() -> None:
    status = BatteryStatus(73, True)

    assert status.to_serial_payload() == b"73,1\n"


def test_sender_can_skip_unchanged_updates_when_enabled() -> None:
    sender = BatteryMatrixSender(BatterySenderConfig(send_only_on_change=True))
    status = BatteryStatus(55, False)
    connection = DummyConnection()

    assert sender.should_send(status) is True

    sender.send_payload(connection, status)

    assert sender.should_send(status) is False
    assert connection.payloads == [b"55,0\n"]
    assert connection.flushed is True


def test_port_detector_matches_arduino_like_ports(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ports = [
        SimpleNamespace(
            device="COM7",
            description="Arduino UNO",
            hwid="USB VID:PID=2341:0043",
        )
    ]
    monkeypatch.setattr(
        "battled_buddy.sender.list_ports.comports",
        lambda: ports,
    )

    assert ArduinoPortDetector().detect() == "COM7"


def test_battery_reader_raises_when_no_battery_exists(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("battled_buddy.sender.psutil.sensors_battery", lambda: None)

    with pytest.raises(RuntimeError, match="No laptop battery detected"):
        LaptopBatteryReader().read()


def test_battery_reader_rounds_percent_and_reads_charging_state(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    battery = SimpleNamespace(percent=72.6, power_plugged=True)
    monkeypatch.setattr(
        "battled_buddy.sender.psutil.sensors_battery",
        lambda: battery,
    )

    status = LaptopBatteryReader().read()

    assert status == BatteryStatus(73, True)
