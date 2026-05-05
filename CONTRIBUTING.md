# Contributing to BattLED Buddy

Thank you for your interest in contributing. This document describes how to
get started and the conventions we follow in this repository.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Running Tests](#running-tests)
- [Submitting Changes](#submitting-changes)
- [Release Hygiene Rules](#release-hygiene-rules)

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md).
By participating you agree to abide by its terms.

## Getting Started

1. Fork the repository on GitHub.
2. Clone your fork locally:

   ```bash
   git clone https://github.com/<your-username>/battled-buddy.git
   cd battled-buddy
   ```

3. Create a branch for your work:

   ```bash
   git checkout -b your-feature-or-fix
   ```

## Development Setup

This project uses [Poetry](https://python-poetry.org/) for dependency management.

```bash
poetry install --with dev
```

The Arduino sketch currently lives at:

```text
BatteryMatrixDisplay.ino/BatteryMatrixDisplay.ino.ino
```

Flash that sketch to the board separately through the Arduino IDE.

## Running Tests

```bash
poetry run pytest
poetry run ruff check .
```

Tests live in the `tests/` directory. Hardware-dependent behavior should be
covered with mocks or explicit manual smoke checks unless the hardware is
available in CI.

## Submitting Changes

1. Ensure tests and lint checks pass.
2. Commit your changes with a clear message.
3. Push your branch and open a Pull Request against the default branch.
4. Fill in the pull request template.
5. Update docs when user-facing behavior changes.

## Release Hygiene Rules

For any code change intended for `main`:

1. Update `CHANGELOG.md`.
2. Bump the project version in `pyproject.toml`, `setup.py`, and `battled_buddy/__init__.py`.
3. Keep version metadata in sync with the tests.
4. Mention relevant test coverage or manual verification in the PR.
