"""Load, validate and save the coach's state file."""

import json
import os
import re
import tempfile
from datetime import date
from pathlib import Path

VERSION = 1


class CoachError(Exception):
    """A problem the user or Claude can fix; shown without a traceback."""


def new_state(today):
    return {
        "version": VERSION, "created": today.isoformat(), "profile": None, "areas": [],
        "goal": None, "skills": [], "tests": [], "tasks": [], "next_task": 1,
        "assets": {}, "plan": None, "readiness_log": [],
    }


def state_path(folder):
    return Path(folder) / "state.json"


def load(folder):
    path = state_path(folder)
    if not path.exists():
        raise CoachError(f"No coaching file at {path}. Run `init` first.")
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise CoachError(f"{path} is not valid JSON ({err}). Restore state.backup.json.") from err
    if state.get("version") != VERSION:
        raise CoachError(f"{path} has version {state.get('version')}; this engine reads {VERSION}.")
    return state


def save(folder, state):
    """Write atomically and keep the previous version as a backup."""
    path = state_path(folder)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.with_name("state.backup.json").write_bytes(path.read_bytes())
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(state, handle, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def need(data, *keys, where="input"):
    if not isinstance(data, dict):
        raise CoachError(f"{where} must be a JSON object.")
    missing = [k for k in keys if data.get(k) in (None, "", [])]
    if missing:
        raise CoachError(f"{where} is missing: {', '.join(missing)}.")


def number(value, low, high, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise CoachError(f"{where} must be a number from {low} to {high}, not {value!r}.")
    return value


def day(value, where="date"):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as err:
        raise CoachError(f"{where} must be a date like 2027-03-31, not {value!r}.") from err


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
