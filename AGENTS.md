# BattLED Buddy Agent Notes

These instructions apply to Codex, Copilot, and any other automated or
semi-automated contributors working in this repository.

## Core Expectations

- Keep changes scoped and explicit.
- Prefer fixing shared logic instead of papering over symptoms in one caller.
- Update tests and docs in the same pass when behavior changes.
- Preserve the simple serial protocol unless the docs and Arduino sketch are
  updated together.

## Required Release Hygiene

If a code change is meant to land on `main`, it must also:

- update `CHANGELOG.md`
- bump the version in `pyproject.toml`
- bump the version in `setup.py`
- bump the version in `battled_buddy/__init__.py`

## Packaging Expectations

- Keep the installable Python entry point working: `battled-buddy`.
- Keep the legacy root wrapper `battery_sender.py` functional unless we
  intentionally remove it in a documented breaking change.
- Do not add heavyweight dependencies without a clear user benefit.

## Testing Expectations

- Add or update tests for CLI behavior, protocol changes, and detection logic.
- Prefer mocked serial and battery tests over fragile hardware-only tests.
- Run `poetry run pytest` and `poetry run ruff check .` before finalizing when possible.
