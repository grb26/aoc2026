# Advent of Code 2026

Write one file per day in `days/`; the runner fetches and caches your input,
runs the examples, runs the real input, and prints a table.

## Setup

```bash
uv sync                      # or: python -m venv .venv && .venv/bin/pip install -e .
cp .env.example .env         # then paste your session cookie into AOC_SESSION
```

The cookie is the `session` cookie for adventofcode.com (browser dev tools →
Storage/Application → Cookies). Instead of `.env` you can put it in
`~/.config/aocd/token`, which keeps it out of the project entirely and is shared
with other AoC tools. Set `AOC_USER_AGENT` to something with your contact
details; AoC asks automated tools to do this.

## Use

```bash
uv run aoc new           # today's puzzle (or the next day): creates days/dayNN.py, fetches input
uv run aoc               # run every day
uv run aoc 5             # one day; also `1 3 7`, `1-4`, `last`
uv run aoc last -w       # re-run whenever you save
```

| Option | |
|---|---|
| `-t` / `--tests-only` | don't run real inputs |
| `-T` / `--no-tests` | skip examples |
| `-f` / `--force` | run the real input even when examples fail (normally skipped) |
| `-o` / `--offline` | never hit the network |
| `-v` / `--verbose` | full output and tracebacks |
| `-w` / `--watch` | re-run on change |

`python -m aoc ...` works too. The exit status is non-zero if anything failed,
so it can sit in a pre-commit hook or CI.

## A day file

See `aoc/template.py`. The contract:

- `part1(data)` / `part2(data)` return the answer. Anything that raises
  `NotImplementedError` (the template's default) shows as *not implemented yet*.
- `parse(raw)` is optional. If present, it is called afresh for each run of
  each part (so parts may mutate what it returns), and its time is counted.
  Otherwise the parts get the raw text, trailing newline included.
- `TESTS_1` / `TESTS_2`: `Test(input, expected, **params)`.
  - Inline inputs are dedented, lose one leading newline, and end with exactly
    one newline, so they look like a real input file.
  - `expected=None` means "don't know yet, just show me".
  - `params` are passed to the part function for that test only, for puzzles
    where the example uses a smaller grid or fewer steps:
    `Test(EXAMPLE, 22, size=7)` with `def part1(data, size=71)`.
  - Answers are compared as text, so `42` matches `"42"`.
- `ANSWER_1` / `ANSWER_2`: once AoC accepts an answer, record it. That earns
  the star in the table (gold `**` = both parts, silver `*` = part 1, as on the
  AoC calendar) and flags regressions when you refactor.
- Anything printed during the real run appears in the Output column (for
  puzzles whose answer is drawn as ASCII art). Printing to `stderr` goes
  straight to the terminal instead.
- Shared helpers can live in `days/` (e.g. `days/grid.py`, then `import grid`);
  only `dayNN.py` files count as days.

## What's kept out of git

`inputs/` and `.env` are git-ignored. AoC's author asks people not to publish
their inputs *or the puzzle text*. Examples are puzzle text, so if you want to
be strict about it, keep them in `inputs/2026/examples/dayNN.txt` and refer to
them with `Test(example("day05"), 42)` instead of pasting them in.

## Fetching etiquette

Inputs are fetched once and cached forever. Nothing is requested before a
puzzle unlocks (midnight US Eastern, 05:00 UK time), and after an auth or
network failure the runner stops making requests for the rest of the run.
