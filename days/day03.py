"""
Day 3: Foggy Forest
https://adventofcode.com/2026/day/3
"""

from aoc import Test, example  # noqa: F401

# Test(input, expected, **params). expected=None just shows what you got.
# params are passed to part1/part2 for that test only, e.g. Test("exampleinput", 22, size=7)
# Prefer not to commit AoC's text? Use example("day03") -> inputs/2026/examples/day03.txt
TESTS_1 = [
    Test(example("day03_1a"), 1),
    Test(example("day03_1b"), 1),
    Test(example("day03_1c"), 1),
    Test(example("day03_2a"), 2),
    Test(example("day03_2b"), 2),
    Test(example("day03_2c"), 2),
    Test(example("day03_2d"), 2),
    Test(example("day03_5"), 5),
    Test(example("day03_30"), 30),
]
TESTS_2 = [
    Test(example("day03_2_1a"), 1),
    Test(example("day03_2_1b"), 1),
    Test(example("day03_2_1c"), 1),
    Test(example("day03_2_1d"), 1),
    Test(example("day03_2_6a"), 6),
    Test(example("day03_2_6b"), 6),
    Test(example("day03_2_5"), 5),
    Test(example("day03_2_196"), 196),
]

# Once AoC accepts an answer, record it here: it earns the star in the table
# and catches regressions if you refactor later.
ANSWER_1 = 294
ANSWER_2 = 1317


def parse(data: str):
    """Optional. Called afresh for each run of each part; its time is included."""
    return data.splitlines()


def part1(data: list[str]):
    max_x = len(data[0])
    max_y = len(data)
    squares = 0
    for y in range(max_y-1):
        for x in range(max_x-1):
            if data[y][x] == '#':
                for sz in range(1, min(max_x-x, max_y-y)):
                    if data[y][x+sz] == '#' and data[y+sz][x] == '#' and data[y+sz][x+sz] == '#':
                        squares += 1
    return squares

def part2(data: list[str]):
    max_x = len(data[0])
    max_y = len(data)
    squares = 0
    for y in range(max_y-1):
        for x in range(max_x-1):
            if data[y][x] == '#':
                for dy in range (0, min(x+1, max_y - y)):
                    for dx in range (1, min(max_x - x, max_y - y - dy)):
                        if data[y+dy][x+dx] == '#' and data[y+dx][x-dy] == '#' and data[y+dx+dy][x+dx-dy] == '#':
                            squares += 1
    return squares