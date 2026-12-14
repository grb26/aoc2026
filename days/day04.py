"""
Day 4: Perilous Pier
https://adventofcode.com/2026/day/4
"""


from aoc import Test, example  # noqa: F401

# Test(input, expected, **params). expected=None just shows what you got.
# params are passed to part1/part2 for that test only, e.g. Test("exampleinput", 22, size=7)
# Prefer not to commit AoC's text? Use example("day04") -> inputs/2026/examples/day04.txt
TESTS_1 = [
    Test(example("day04"), 16),
]
TESTS_2 = [
    Test(example("day04_2"), 16),
]

# Once AoC accepts an answer, record it here: it earns the star in the table
# and catches regressions if you refactor later.
ANSWER_1 = 8005
ANSWER_2 = 1965


def parse(data: str):
    """Optional. Called afresh for each run of each part; its time is included."""
    return data.splitlines()


def part1(data: list[str]):
    total = 0

    for line in data:

        # Try patterns of increasing length, stop when we find something that works...
        for l in range(1, len(line)+1):
            success = True

            # Test whether each character in positions 0...l-1 repeats every l characters
            for i in range(l):
                mychar = '?'
                pos = i
                while pos < len(line):
                    if mychar == '?':
                        mychar = line[pos]
                    if line[pos] == mychar or line[pos] == '?':
                        pos += l
                    else:
                        break

                # If we didn't reach the end of the line, the repeating pattern failed, so abandon this length
                if pos < len(line):
                    success = False
                    break

            # If we got this far, every offset worked, so this length is valid
            if success:
                total += l
                break

    return total


def part2(data: list[str]):
    bigcode = "".join(data)
    return part1([bigcode])
