"""Tests for the script header that lets slack-status run from any directory."""

import tomllib
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
UV_SHEBANG = "#!/usr/bin/env -S uv run --script"
METADATA_START = "# /// script"
METADATA_END = "# ///"


def read_script_lines() -> List[str]:
    """Return the lines of the slack-status script."""
    return (REPO_ROOT / "slack-status").read_text().splitlines()


def read_inline_metadata() -> Dict[str, Any]:
    """Parse the inline script metadata block at the top of slack-status."""
    lines = read_script_lines()
    start = lines.index(METADATA_START) + 1
    end = lines.index(METADATA_END, start)
    toml_text = "\n".join(line[2:] if line.startswith("# ") else line[1:] for line in lines[start:end])
    return tomllib.loads(toml_text)


def read_requirements() -> List[str]:
    """Return the runtime requirement lines from requirements.txt."""
    lines = (REPO_ROOT / "requirements.txt").read_text().splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


def test_shebang_runs_script_through_uv() -> None:
    """A plain python3 shebang fails in directories that select an interpreter without the dependencies."""
    assert read_script_lines()[0] == UV_SHEBANG


def test_inline_metadata_declares_python_and_dependencies() -> None:
    """uv needs both fields to build the script's environment."""
    metadata = read_inline_metadata()

    assert metadata["requires-python"]
    assert metadata["dependencies"]


def test_inline_dependencies_match_requirements_file() -> None:
    """The uv block and requirements.txt list the same runtime dependencies."""
    assert sorted(read_inline_metadata()["dependencies"]) == sorted(read_requirements())
