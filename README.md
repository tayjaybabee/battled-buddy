# BattLED Buddy

Temporary working title for a tiny hardware/software project that turns a laptop battery into a live Arduino LED matrix display.

This repo currently contains:

- A Python sender script that reads the host machine's battery status and sends updates over USB serial.
- An Arduino sketch that renders battery percentage and charging state on the board's LED matrix.

## What It Does

The host computer sends serial messages in this format:

```text
percentage,charging
```

Example:

```text
73,1
```

The Arduino sketch receives those messages and shows:

- a left-to-right battery fill bar
- the numeric battery percentage
- a charging animation
- low-battery blinking when unplugged
- a `Check sender...` scroll message when no valid updates arrive

## Current Status

This is still an early prototype, not yet a fully packaged application.

Current source files:

- `battery_sender.py`
- `BatteryMatrixDisplay.ino/BatteryMatrixDisplay.ino.ino`

## Requirements

### Python side

- Python 3.10+ recommended
- `psutil`
- `pyserial`

Install dependencies manually for now:

```bash
pip install psutil pyserial
```

### Arduino side

- An Arduino board with the LED matrix used by this sketch
- Arduino IDE with the appropriate board support installed
- `Arduino_LED_Matrix` library support available in the board environment

## Quick Start

1. Open the Arduino sketch in the Arduino IDE:

   `BatteryMatrixDisplay.ino/BatteryMatrixDisplay.ino.ino`

2. Flash it to the board.
3. Connect the board over USB.
4. Run the Python sender:

```bash
python battery_sender.py --port COM7
```

You can also test the host side without serial output:

```bash
python battery_sender.py --dry-run
```

## Roadmap

The packaging and documentation plan lives in [TASKLIST.md](./TASKLIST.md).

## Temporary Naming Note

`BattLED Buddy` is a placeholder name for now. If we rename the project later, the repo structure and docs can be updated along with package metadata and release assets.
