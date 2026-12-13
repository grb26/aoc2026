"""Terminal output in the colours of adventofcode.com."""

from __future__ import annotations

import sys

from rich import box
from rich.console import Console, Group
from rich.table import Table
from rich.text import Text

from . import config
from .runner import DayResult, PartResult, Status

# adventofcode.com palette
BG = "#0f0f23"
TEXT = "#cccccc"
GREEN = "#00cc00"
DARK_GREEN = "#009900"
GOLD = "#ffff66"
SILVER = "#9999cc"
WHITE = "#ffffff"
DIM = "#666666"
RED = "#ff4444"
AMBER = "#ffaa33"

console = Console(file=sys.stdout, highlight=False)


def fmt_ns(ns: int) -> Text:
    if ns < 1_000_000:
        s = f"{ns / 1_000:.0f} µs"
    elif ns < 1_000_000_000:
        s = f"{ns / 1_000_000:.1f} ms"
    else:
        s = f"{ns / 1_000_000_000:.2f} s"
    colour = GREEN if ns < 100_000_000 else GOLD if ns < 1_000_000_000 else AMBER if ns < 15_000_000_000 else RED
    return Text(s, style=colour)


def tests_text(p: PartResult) -> Text:
    if not p.tests:
        return Text("no tests", style=DIM)
    known = len(p.tests) - p.tests_unknown
    text = Text()
    if p.tests_failed:
        text.append(f"✗ {p.tests_failed}/{known} failed", style=f"bold {RED}")
    elif known:
        text.append(f"✓ {p.tests_passed}/{known}", style=GREEN)
    if p.tests_unknown:
        text.append(" " if text else "").append(f"?{p.tests_unknown}", style=SILVER)
    return text


def answer_text(p: PartResult) -> Text:
    match p.status:
        case Status.NOT_IMPLEMENTED:
            return Text("not implemented yet", style=DIM)
        case Status.TESTS_FAILED:
            return Text("skipped (tests)", style=AMBER)
        case Status.NO_INPUT:
            return Text(f"no input: {p.message}", style=AMBER)
        case Status.INTERRUPTED:
            return Text("interrupted", style=AMBER)
        case Status.NOT_RUN:
            return Text("–", style=DIM)
        case Status.ERROR:
            return Text(p.real.error_line or "error", style=RED)
    value = p.real.value
    if value is None:
        return Text("None (no return?)", style=RED)
    text = Text(str(value), style=f"bold {WHITE}")
    if p.verified is True:
        text.append(" *", style=f"bold {GOLD}")
    elif p.verified is False:
        text.append(f" ✗ expected {p.known_answer}", style=f"bold {RED}")
    return text


def part_cell(p: PartResult | None) -> Text:
    """Answer on the first line; tests and time underneath."""
    if p is None:
        return Text("")
    if p.status is Status.NOT_IMPLEMENTED:
        return answer_text(p)
    text = Text().append_text(answer_text(p)).append("\n").append_text(tests_text(p))
    if p.real and p.status in (Status.OK, Status.ERROR):
        text.append("  ").append_text(fmt_ns(p.real.ns))
    return text


def output_cell(day: DayResult, verbose: bool, max_lines: int = 8) -> Text:
    text = Text()
    outputs = [(p.part, p.real.output.rstrip()) for p in day.parts if p.real and p.real.output.strip()]
    for part, out in outputs:
        lines = out.splitlines()
        if not verbose and len(lines) > max_lines:
            lines = lines[:max_lines] + [f"… {len(lines) - max_lines} more lines (-v)"]
        if text:
            text.append("\n")
        if len(outputs) > 1:
            text.append(f"part {part}:\n", style=DARK_GREEN)
        text.append("\n".join(lines), style=TEXT)
    return text


def star_cell(day: DayResult) -> Text:
    # As on the AoC calendar: gold = both parts, silver = part 1 only.
    if day.stars == 2:
        return Text("**", style=f"bold {GOLD}")
    if day.parts and day.parts[0].verified:
        return Text("*", style=f"bold {SILVER}")
    return Text("")


def header(results: list[DayResult]) -> Text:
    stars = sum(d.stars for d in results)
    text = Text()
    text.append("Advent of Code", style=f"bold {GREEN}")
    text.append(f"  {{'year': {config.YEAR}}}", style=GREEN)
    text.append(f"   {stars}*", style=f"bold {GOLD}")
    return text


def table(results: list[DayResult], verbose: bool) -> Table:
    t = Table(
        box=box.SIMPLE_HEAD,
        style=f"{TEXT} on {BG}",
        header_style=f"bold {GREEN}",
        border_style=DIM,
        row_styles=[f"on {BG}"],
        show_lines=True,
    )
    show_title = console.width >= 100
    t.add_column("Day", justify="right", style=TEXT, no_wrap=True)
    if show_title:
        t.add_column("Title", style=TEXT, max_width=26, overflow="ellipsis", no_wrap=True)
    t.add_column("", no_wrap=True, min_width=2)  # stars
    t.add_column("Part 1", overflow="fold", min_width=18, ratio=2)
    t.add_column("Part 2", overflow="fold", min_width=18, ratio=2)
    t.add_column("Output", overflow="fold", ratio=1)

    for d in results:
        title = [d.title] if show_title else []
        if d.load_error:
            last = d.load_error.strip().splitlines()[-1]
            t.add_row(str(d.day), *title, "", Text(f"failed to load:\n{last}", style=RED), "", "")
            continue
        parts = [next((p for p in d.parts if p.part == n), None) for n in (1, 2)]
        t.add_row(str(d.day), *title, star_cell(d), *map(part_cell, parts), output_cell(d, verbose))
    return t


def details(results: list[DayResult], verbose: bool) -> list:
    """Failing tests and tracebacks, printed below the table."""
    out: list = []

    def heading(text: str) -> Text:
        return Text(f"--- {text} ---", style=f"bold {WHITE}")

    for d in results:
        if d.load_error:
            out += [heading(f"Day {d.day}: failed to load"), Text(d.load_error.rstrip(), style=RED)]
        for p in d.parts:
            for t in p.tests:
                where = f"Day {d.day} part {p.part}, test {t.index}"
                if t.call.error:
                    out += [heading(where), Text(t.call.error.rstrip(), style=RED)]
                elif t.passed is not True:
                    line = Text(f"{where}: ", style=TEXT)
                    if t.expected is not None:
                        line.append("expected ").append(str(t.expected), style=f"bold {GREEN}").append(", ")
                    line.append("got ").append(str(t.call.value), style=f"bold {RED if t.passed is False else WHITE}")
                    out.append(line)
                if (t.passed is False or verbose) and t.call.output.strip():
                    out.append(Text(t.call.output.rstrip(), style=DIM))
            if p.real and p.real.error:
                out += [heading(f"Day {d.day} part {p.part}, real input"), Text(p.real.error.rstrip(), style=RED)]
    return out


def render(results: list[DayResult], verbose: bool = False, interrupted: bool = False) -> None:
    console.print()
    console.print(header(results))
    if not results:
        console.print(Text("\nNo days yet. Create one with:  aoc new", style=TEXT))
        return
    console.print(table(results, verbose))
    extra = details(results, verbose)
    if extra:
        console.print(Group(*extra))
    total = sum(p.real.ns for d in results for p in d.parts if p.real)
    footer = Text("Total time on real inputs: ", style=DIM).append(fmt_ns(total))
    if interrupted:
        footer.append("   (interrupted)", style=AMBER)
    console.print(footer)
