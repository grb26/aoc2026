"""
Day 1: Dusty Shed
https://adventofcode.com/2026/day/1
"""

from aoc import Test, example  # noqa: F401

EXAMPLE = """
"""

# Test(input, expected, **params). expected=None just shows what you got.
# params are passed to part1/part2 for that test only, e.g. Test(EXAMPLE, 22, size=7)
# Prefer not to commit AoC's text? Use example("day01") -> inputs/2026/examples/day01.txt
TESTS_1 = [
    Test(EXAMPLE, None),
]
TESTS_2 = [
    Test(EXAMPLE, None),
]

# Once AoC accepts an answer, record it here: it earns the star in the table
# and catches regressions if you refactor later.
ANSWER_1 = None
ANSWER_2 = None


def parse(data: str):
    """Optional. Called afresh for each run of each part; its time is included."""
    return data.splitlines()


def part1(data):
    raise NotImplementedError


def part2(data):
    raise NotImplementedError
