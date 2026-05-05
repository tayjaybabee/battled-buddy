from battled_buddy.cli import build_argument_parser, build_config


def test_cli_builds_runtime_config_from_args() -> None:
    parser = build_argument_parser()
    args = parser.parse_args(
        [
            "--port",
            "COM7",
            "--baud-rate",
            "9600",
            "--interval",
            "5",
            "--dry-run",
            "--send-only-on-change",
        ]
    )

    config = build_config(args)

    assert config.port == "COM7"
    assert config.baud_rate == 9600
    assert config.interval == 5
    assert config.dry_run is True
    assert config.send_only_on_change is True
