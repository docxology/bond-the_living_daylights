"""Real-data checks for package tool configuration."""

from __future__ import annotations

import tomllib
from pathlib import Path


def test_python_floor_matches_mypy_and_ruff_targets() -> None:
    """The type checker and linter must test against the declared install floor."""
    project_root = Path(__file__).resolve().parent.parent
    config = tomllib.loads((project_root / "pyproject.toml").read_text(encoding="utf-8"))
    floor = config["project"]["requires-python"].removeprefix(">=")
    assert config["tool"]["mypy"]["python_version"] == floor
    assert config["tool"]["ruff"]["target-version"] == f"py{floor.replace('.', '')}"
