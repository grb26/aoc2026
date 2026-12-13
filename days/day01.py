"""
Day 1: Dusty Shed
https://adventofcode.com/2026/day/1
"""

from aoc import Test, example  # noqa: F401
from collections import defaultdict
import math

EXAMPLE = """
"""

# Test(input, expected, **params). expected=None just shows what you got.
# params are passed to part1/part2 for that test only, e.g. Test(EXAMPLE, 22, size=7)
# Prefer not to commit AoC's text? Use example("day01") -> inputs/2026/examples/day01.txt
TESTS_1 = [
    Test(example("day01"), 186276),
]
TESTS_2 = [
    Test(example("day01"), 193050),
]

# Once AoC accepts an answer, record it here: it earns the star in the table
# and catches regressions if you refactor later.
ANSWER_1 = 33712536
ANSWER_2 = 39373224


def parse(data: str):
    """Optional. Called afresh for each run of each part; its time is included."""
    return data.splitlines()


def part1(data: list[str]):
    return doit(data, True)

def doit(data: list[str], part1: bool):
    ids: dict[str, int] = defaultdict(int)
    for line in data:
        ids[line] += 1
    top3: list[tuple[str, int]] = sorted(ids.items(), key=lambda x: x[1], reverse=part1)[:3]
    return math.prod([int(x[0]) for x in top3])

def part2(data: list[str]):
    return doit(data, False)
