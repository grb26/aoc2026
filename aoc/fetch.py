"""Polite fetching of puzzle inputs (cached forever) and titles."""

from __future__ import annotations

import html
import re
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

from . import config

BASE = "https://adventofcode.com"


class FetchError(Exception):
    """A fetch failed. `fatal` means retrying other days this run is pointless."""

    def __init__(self, message: str, fatal: bool = False):
        super().__init__(message)
        self.fatal = fatal


def unlock_time(day: int, year: int = config.YEAR) -> datetime:
    # Puzzles unlock at midnight US Eastern; December is always EST (UTC-5).
    return datetime(year, 12, day, 5, 0, tzinfo=timezone.utc)


def time_until_unlock(day: int, year: int = config.YEAR) -> timedelta | None:
    remaining = unlock_time(day, year) - datetime.now(timezone.utc)
    return remaining if remaining > timedelta(0) else None


def _get(url: str, token: str | None) -> str:
    headers = {"User-Agent": config.USER_AGENT}
    if token:
        headers["Cookie"] = f"session={token}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode()
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        if e.code == 400 or "log in" in body.lower():
            raise FetchError("session cookie rejected (HTTP 400) - refresh AOC_SESSION", fatal=True) from e
        if e.code == 404:
            raise FetchError("not found (HTTP 404) - not unlocked yet, or no such day this year") from e
        if e.code >= 500:
            raise FetchError(f"server error (HTTP {e.code}) - often an expired session cookie", fatal=True) from e
        raise FetchError(f"HTTP {e.code}: {body[:100].strip()}") from e
    except urllib.error.URLError as e:
        raise FetchError(f"network error: {e.reason}", fatal=True) from e


def get_input(day: int, year: int = config.YEAR) -> str:
    """Return the puzzle input, fetching and caching it if it isn't on disk yet."""
    path = config.input_path(day, year)
    if path.is_file():
        return path.read_text()
    if wait := time_until_unlock(day, year):
        hours, rest = divmod(int(wait.total_seconds()), 3600)
        raise FetchError(f"unlocks in {hours}h {rest // 60:02}m")
    token = config.session_token()
    if not token:
        raise FetchError("no input cached and no AOC_SESSION set (see .env.example)", fatal=True)
    data = _get(f"{BASE}/{year}/day/{day}/input", token)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(data)
    tmp.replace(path)
    return data


def get_title(day: int, year: int = config.YEAR) -> str | None:
    """Scrape the puzzle title from the (public) puzzle page."""
    try:
        page = _get(f"{BASE}/{year}/day/{day}", config.session_token())
    except FetchError:
        return None
    match = re.search(r"<h2>--- Day \d+: (.*?) ---</h2>", page)
    return html.unescape(match.group(1)) if match else None
