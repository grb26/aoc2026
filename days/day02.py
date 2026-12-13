"""
Day 2: Fulminating Farmland
https://adventofcode.com/2026/day/2
"""

from collections import defaultdict
import sys

from aoc import Test, example  # noqa: F401

# Test(input, expected, **params). expected=None just shows what you got.
# params are passed to part1/part2 for that test only, e.g. Test(EXAMPLE, 22, size=7)
# Prefer not to commit AoC's text? Use example("day02") -> inputs/2026/examples/day02.txt
TESTS_1 = [
    Test("roygbv", 11),
    Test("vbgyor", 30),
    Test("vvvvvv", 35),
]
TESTS_2 = [
    Test("rybryb", 32),
    Test("vrvbvg", 33),
    Test("groovyyoyo", 55),
    Test("roygbvroygbvroygbv", 103),
]

# Once AoC accepts an answer, record it here: it earns the star in the table
# and catches regressions if you refactor later.
ANSWER_1 = 3865
ANSWER_2 = 6271

pattern = "roygbv"
indices:dict[str, int] = {pattern[i]: i for i in range(len(pattern))}

def parse(data: str):
    """Optional. Called afresh for each run of each part; its time is included."""
    return data.strip()


def part1(data: str):
    dist = 0
    pos = 0
    for waypoint in data:
        if indices[waypoint] > pos:
            dist += indices[waypoint] - pos
        else:
            dist += len(pattern) + indices[waypoint] - pos
        pos = indices[waypoint]
    return dist

def char_frequency(data: str) -> dict[str, int]:
    counts: dict[str, int] = defaultdict(int)
    for c in data:
        counts[c] += 1
    return counts

def part2(data: str):
    freqs = char_frequency(data)
    order = pattern[0] + pattern[-1:0:-1]  # first + last to second
    program = "".join(c * freqs[c] for c in order)
    # print(f"input: {data}, freqs: {freqs}, program: {program}", file=sys.stderr)
    return part1(program)
