# Copilot Instructions for BattLED Buddy

When making code changes in this repository:

- keep changes small and purpose-driven
- update tests when logic changes
- update docs when CLI behavior, setup steps, or protocol details change
- preserve the `battled-buddy` CLI entry point

For any code change intended for `main`:

- update `CHANGELOG.md`
- bump the version in `pyproject.toml`
- bump the version in `setup.py`
- bump the version in `battled_buddy/__init__.py`

Prefer mocked tests over hardware-only assumptions, and keep the Python sender
and Arduino protocol documentation aligned.
