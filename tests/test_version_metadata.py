from __future__ import annotations

import re
from pathlib import Path

import tomllib

import battled_buddy

ROOT = Path(__file__).resolve().parents[1]


def test_version_metadata_stays_in_sync() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    pyproject_version = pyproject["tool"]["poetry"]["version"]

    setup_text = (ROOT / "setup.py").read_text(encoding="utf-8")
    match = re.search(r'^VERSION = "([^"]+)"$', setup_text, re.MULTILINE)
    assert match is not None

    setup_version = match.group(1)

    assert pyproject_version == setup_version == battled_buddy.__version__
