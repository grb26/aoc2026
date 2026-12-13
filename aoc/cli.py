"""Command line: `aoc [days] [options]`, `aoc new [day]`, `aoc fetch [days]`."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

from rich.text import Text

from . import config, fetch, runner
from .render import AMBER, GREEN, RED, TEXT, console, render
from .template import TEMPLATE

USAGE = """\
aoc [DAYS] [options]     run days (default: every days/dayNN.py)
aoc new [DAY]            create days/dayNN.py from the template, a blank example file, and fetch its input
aoc fetch [DAYS]         fetch (and cache) inputs without running anything

DAYS: 5   1 3 7   1-4   last
"""


def parse_days(specs: list[str]) -> list[int]:
    existing = runner.discover_days()
    days: list[int] = []
    for spec in specs:
        if spec == "last":
            days += existing[-1:]
        elif "-" in spec:
            a, b = spec.split("-", 1)
            days += range(int(a), int(b) + 1)
        else:
            days.append(int(spec))
    return sorted(set(days)) if specs else existing


def puzzle_day_now() -> int | None:
    """Today's puzzle number, if a puzzle unlocked today (Eastern time)."""
    now = datetime.now(timezone.utc) - timedelta(hours=5)
    return now.day if now.year == config.YEAR and now.month == 12 and now.day <= 25 else None


def cmd_new(args: list[str]) -> int:
    if args:
        day = int(args[0])
    else:
        existing = runner.discover_days()
        day = puzzle_day_now() or (existing[-1] + 1 if existing else 1)
    path = config.day_path(day)
    if path.exists():
        console.print(Text(f"{path.relative_to(config.ROOT)} already exists", style=AMBER))
    else:
        title = fetch.get_title(day) or "?"
        path.parent.mkdir(exist_ok=True)
        path.write_text(TEMPLATE.format(day=day, year=config.YEAR, title=title))
        console.print(Text(f"Created {path.relative_to(config.ROOT)}", style=GREEN).append(f"  Day {day}: {title}", style=TEXT))
    ex = config.example_path(f"day{day:02}")
    if not ex.exists():
        ex.parent.mkdir(parents=True, exist_ok=True)
        ex.touch()
        console.print(Text(f"Created {ex.relative_to(config.ROOT)}", style=GREEN))
    return cmd_fetch([str(day)])


def cmd_fetch(args: list[str]) -> int:
    status = 0
    for day in parse_days(args) or []:
        path = config.input_path(day)
        if path.is_file():
            console.print(Text(f"Day {day}: already cached ({path.relative_to(config.ROOT)})", style=TEXT))
            continue
        try:
            data = fetch.get_input(day)
            console.print(Text(f"Day {day}: fetched {len(data.splitlines())} lines", style=GREEN))
        except fetch.FetchError as e:
            console.print(Text(f"Day {day}: {e}", style=RED))
            status = 1
            if e.fatal:
                break
    return status


def watch(argv: list[str], days: list[int]) -> int:
    """Re-run (in a fresh process, so imported helpers reload too) whenever a .py file changes."""
    child = [a for a in argv if a not in ("-w", "--watch")]
    watched = [config.DAYS_DIR, config.ROOT / "aoc"]

    def snapshot() -> dict:
        return {f: f.stat().st_mtime for d in watched for f in d.rglob("*.py")}

    last = None
    try:
        while True:
            current = snapshot()
            if current != last:
                last = current
                console.clear()
                subprocess.run([sys.executable, "-m", "aoc", *child])
                console.print(Text("watching for changes, Ctrl-C to stop", style="#666666"))
            time.sleep(0.5)
    except KeyboardInterrupt:
        return 0


def cmd_run(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="aoc", usage=USAGE)
    parser.add_argument("days", nargs="*")
    parser.add_argument("-v", "--verbose", action="store_true", help="full output, show results of tests with no expected value")
    parser.add_argument("-t", "--tests-only", action="store_true", help="don't run real inputs")
    parser.add_argument("-T", "--no-tests", action="store_true", help="skip tests")
    parser.add_argument("-f", "--force", action="store_true", help="run real input even if tests fail")
    parser.add_argument("-o", "--offline", action="store_true", help="never fetch inputs")
    parser.add_argument("-w", "--watch", action="store_true", help="re-run whenever a file changes")
    args = parser.parse_args(argv)

    days = parse_days(args.days)
    if args.watch:
        return watch(argv, days)
    missing = [d for d in days if not config.day_path(d).is_file()]
    if missing:
        console.print(Text(f"No solution file for day(s) {', '.join(map(str, missing))} - try: aoc new {missing[0]}", style=AMBER))
        days = [d for d in days if d not in missing]

    opts = runner.Options(
        run_tests=not args.no_tests, run_real=not args.tests_only, force=args.force, offline=args.offline
    )
    if console.is_terminal:
        with console.status("", spinner="dots", spinner_style=GREEN) as status:
            results, interrupted = runner.run_days(
                days, opts, on_part=lambda d, p: status.update(Text(f"Day {d} part {p}…", style=TEXT))
            )
    else:
        results, interrupted = runner.run_days(days, opts)
    render(results, verbose=args.verbose, interrupted=interrupted)

    failed = any(
        d.load_error or any(p.tests_failed or p.status is runner.Status.ERROR or p.verified is False for p in d.parts)
        for d in results
    )
    return 130 if interrupted else 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    os.chdir(config.ROOT)
    if argv and argv[0] == "new":
        return cmd_new(argv[1:])
    if argv and argv[0] == "fetch":
        return cmd_fetch(argv[1:])
    return cmd_run(argv)


if __name__ == "__main__":
    sys.exit(main())
