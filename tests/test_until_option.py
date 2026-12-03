"""Tests for the --until option: clock-time parsing and its effect on DND and status."""

import argparse
import importlib.machinery
import importlib.util
from datetime import datetime
from pathlib import Path
from types import ModuleType
from typing import Optional

import pytest


def load_cli() -> ModuleType:
    """Import the extensionless slack-status script as a module."""
    script_path = str(Path(__file__).resolve().parent.parent / "slack-status")
    loader = importlib.machinery.SourceFileLoader("slack_status_cli", script_path)
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


cli = load_cli()

AFTERNOON = datetime(2026, 12, 3, 14, 30, 20)


def make_args(until: str, status_text: Optional[str] = "Deep Work") -> argparse.Namespace:
    """Build the subset of parsed arguments that apply_until reads and writes."""
    return argparse.Namespace(until=until, status_text=status_text, dnd_on=None, status_expires_at=0)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("5pm", datetime(2026, 12, 3, 17, 0)),
        ("5PM", datetime(2026, 12, 3, 17, 0)),
        ("5 pm", datetime(2026, 12, 3, 17, 0)),
        ("5p", datetime(2026, 12, 3, 17, 0)),
        ("5:30pm", datetime(2026, 12, 3, 17, 30)),
        ("530pm", datetime(2026, 12, 3, 17, 30)),
        ("17:00", datetime(2026, 12, 3, 17, 0)),
        ("1730", datetime(2026, 12, 3, 17, 30)),
        ("12am", datetime(2026, 12, 4, 0, 0)),
        ("12pm", datetime(2026, 12, 4, 12, 0)),
        ("0:15", datetime(2026, 12, 4, 0, 15)),
    ],
)
def test_parse_until_reads_clock_formats(value: str, expected: datetime) -> None:
    """Explicit 12-hour and 24-hour times resolve to their next occurrence."""
    assert cli.parse_until(value, AFTERNOON) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("5", datetime(2026, 12, 3, 17, 0)),
        ("2:45", datetime(2026, 12, 3, 14, 45)),
        ("2", datetime(2026, 12, 4, 2, 0)),
        ("9", datetime(2026, 12, 3, 21, 0)),
        ("09:00", datetime(2026, 12, 4, 9, 0)),
        ("12", datetime(2026, 12, 4, 0, 0)),
    ],
)
def test_parse_until_picks_next_reading_of_ambiguous_time(value: str, expected: datetime) -> None:
    """A time without am/pm uses whichever reading comes first; a leading zero forces 24-hour time."""
    assert cli.parse_until(value, AFTERNOON) == expected


def test_parse_until_rolls_passed_time_to_tomorrow() -> None:
    """A time already passed today, including the current minute, resolves to tomorrow."""
    assert cli.parse_until("9am", AFTERNOON) == datetime(2026, 12, 4, 9, 0)
    assert cli.parse_until("2:30pm", AFTERNOON) == datetime(2026, 12, 4, 14, 30)


@pytest.mark.parametrize("value", ["", "soon", "25:00", "13pm", "0pm", "5:60", "5:3", "-5", "5pm tomorrow"])
def test_parse_until_rejects_invalid_times(value: str) -> None:
    """Anything that is not a clock time raises ValueError."""
    with pytest.raises(ValueError):
        cli.parse_until(value, AFTERNOON)


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        (datetime(2026, 12, 3, 17, 0), "5pm"),
        (datetime(2026, 12, 3, 17, 5), "5:05pm"),
        (datetime(2026, 12, 3, 9, 30), "9:30am"),
        (datetime(2026, 12, 3, 0, 0), "12am"),
        (datetime(2026, 12, 3, 12, 0), "12pm"),
    ],
)
def test_format_clock_time(moment: datetime, expected: str) -> None:
    """Times render compactly, dropping minutes on the hour."""
    assert cli.format_clock_time(moment) == expected


def test_apply_until_sets_dnd_expiry_and_status_suffix() -> None:
    """DND rounds up to cover the end time, and the status expires exactly at it."""
    args = make_args("5pm")

    until_at = cli.apply_until(args, AFTERNOON)

    assert until_at == datetime(2026, 12, 3, 17, 0)
    assert args.dnd_on == 150
    assert args.status_expires_at == int(datetime(2026, 12, 3, 17, 0).timestamp())
    assert args.status_text == "Deep Work until 5pm"


def test_apply_until_without_status_text_leaves_text_unset() -> None:
    """With no status text there is nothing to append the end time to."""
    args = make_args("5:30pm", status_text=None)

    cli.apply_until(args, AFTERNOON)

    assert args.status_text is None
    assert args.dnd_on == 180


def test_apply_until_propagates_invalid_time() -> None:
    """An unreadable time surfaces as ValueError and leaves the arguments untouched."""
    args = make_args("whenever")

    with pytest.raises(ValueError):
        cli.apply_until(args, AFTERNOON)

    assert args.dnd_on is None
    assert args.status_text == "Deep Work"
