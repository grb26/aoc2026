"""Paths, settings and the session cookie."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAYS_DIR = ROOT / "days"
INPUTS_DIR = ROOT / "inputs"


def _load_dotenv(path: Path) -> None:
    """Minimal .env reader: KEY=VALUE lines, optional quotes, # comments.

    Real environment variables win over the file.
    """
    if not path.is_file():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip().removeprefix("export ").strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        os.environ.setdefault(key, value)


_load_dotenv(ROOT / ".env")

YEAR = int(os.environ.get("AOC_YEAR", "2026"))
USER_AGENT = os.environ.get("AOC_USER_AGENT") or "aoc2026-runner (python urllib; contact not configured)"


def session_token() -> str | None:
    """Session cookie from $AOC_SESSION (or .env), else ~/.config/aocd/token.

    The latter is the location used by advent-of-code-data and several other
    tools, so a token kept there is shared and lives outside any repository.
    """
    token = os.environ.get("AOC_SESSION", "").strip()
    if not token:
        path = Path(os.environ.get("AOC_TOKEN_FILE", Path.home() / ".config" / "aocd" / "token"))
        if path.is_file():
            token = path.read_text().strip()
    return token.removeprefix("session=") or None


def input_path(day: int, year: int = YEAR) -> Path:
    return INPUTS_DIR / str(year) / f"day{day:02}.txt"


def example_path(name: str, year: int = YEAR) -> Path:
    return INPUTS_DIR / str(year) / "examples" / (name if "." in name else f"{name}.txt")


def day_path(day: int) -> Path:
    return DAYS_DIR / f"day{day:02}.py"
