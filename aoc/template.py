TEMPLATE = '''\
"""
Day {day}: {title}
https://adventofcode.com/{year}/day/{day}
"""

from aoc import Test, example  # noqa: F401

EXAMPLE = """
"""

# Test(input, expected, **params). expected=None just shows what you got.
# params are passed to part1/part2 for that test only, e.g. Test(EXAMPLE, 22, size=7)
# Prefer not to commit AoC's text? Use example("day{day:02}") -> inputs/{year}/examples/day{day:02}.txt
TESTS_1 = [
    Test(example("day{day:02}"), None),
]
TESTS_2 = [
    Test(example("day{day:02}"), None),
]

# Once AoC accepts an answer, record it here: it earns the star in the table
# and catches regressions if you refactor later.
ANSWER_1 = None
ANSWER_2 = None


def parse(data: str):
    """Optional. Called afresh for each run of each part; its time is included."""
    return data.splitlines()


def part1(data: list[str]):
    raise NotImplementedError


def part2(data: list[str]):
    raise NotImplementedError
'''
