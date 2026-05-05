# Development

## Common Commands

```bash
poetry install --with dev
poetry run pytest
poetry run ruff check .
poetry run battled-buddy --dry-run --send-once
```

## Release Expectations

For changes headed to `main`:

- update `CHANGELOG.md`
- bump the version in `pyproject.toml`
- bump the version in `setup.py`
- bump the version in `battled_buddy/__init__.py`

## Manual Smoke Checks

- `poetry run battled-buddy --help`
- `poetry run battled-buddy --list-ports`
- `poetry run battled-buddy --dry-run --send-once`
- hardware test against a flashed Arduino board
