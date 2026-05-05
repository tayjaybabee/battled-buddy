# BattLED Buddy

`BattLED Buddy` is the temporary working title for a small hardware/software
project that turns a laptop battery into a live Arduino LED matrix display.

It includes:

- a packaged Python host app that reads battery status and sends updates over
  USB serial
- an Arduino sketch that renders battery percentage and charging state on the
  LED matrix

## Features

- Reads host battery percentage and charging state with `psutil`
- Sends newline-delimited serial updates to the Arduino
- Auto-detects likely Arduino serial ports
- Supports `--list-ports`, `--send-once`, `--dry-run`, and `--version`
- Displays battery percentage, charging animation, low-battery blinking, and a
  timeout message on the Arduino side

## Install

### Poetry

```bash
poetry install --with dev
poetry run battled-buddy --help
```

### Plain pip

```bash
pip install .
battled-buddy --help
```

## Quick Start

1. Flash the Arduino sketch at `BatteryMatrixDisplay.ino/BatteryMatrixDisplay.ino.ino`.
2. Connect the board over USB.
3. Find the port:

   ```bash
   poetry run battled-buddy --list-ports
   ```

4. Run a one-shot dry test:

   ```bash
   poetry run battled-buddy --dry-run --send-once
   ```

5. Start continuous updates:

   ```bash
   poetry run battled-buddy --port COM7
   ```

## Project Layout

- `battled_buddy/`: packaged Python app
- `BatteryMatrixDisplay.ino/`: Arduino sketch
- `docs/`: setup and development docs
- `tests/`: automated tests

## Documentation

- [Installation](./docs/installation.md)
- [Arduino Setup](./docs/arduino-setup.md)
- [Serial Protocol](./docs/serial-protocol.md)
- [Development](./docs/development.md)
- [Contributing](./CONTRIBUTING.md)

## Release Hygiene

This repo follows explicit release hygiene rules:

- code changes headed to `main` must update `CHANGELOG.md`
- code changes headed to `main` must bump the version in
  `pyproject.toml`, `setup.py`, and `battled_buddy/__init__.py`

Those rules are enforced socially through repo docs and mechanically through
tests.

## Temporary Naming Note

`BattLED Buddy` is a placeholder name for now. If you want a different final
name later, the package metadata, docs, and repo text can all be updated in one
cleanup pass.
