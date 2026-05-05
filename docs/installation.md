# Installation

## Python Host App

Install Poetry if needed, then install the project in a local development
environment:

```bash
poetry install --with dev
```

Run the CLI:

```bash
poetry run battled-buddy --help
```

List serial ports:

```bash
poetry run battled-buddy --list-ports
```

## Direct pip Install

For a plain local install without Poetry:

```bash
pip install .
```

Then run:

```bash
battled-buddy --help
```
