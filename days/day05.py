"""
Day 5: Rhythmic Factory
https://adventofcode.com/2026/day/5
"""

import re

from aoc import Test, example  # noqa: F401

# Test(input, expected, **params). expected=None just shows what you got.
# params are passed to part1/part2 for that test only, e.g. Test("exampleinput", 22, size=7)
# Prefer not to commit AoC's text? Use example("day05") -> inputs/2026/examples/day05.txt
TESTS_1 = [
    Test(example("day05"), 4268),
]
TESTS_2 = [
    Test(example("day05"), 35332647),
]

# Once AoC accepts an answer, record it here: it earns the star in the table
# and catches regressions if you refactor later.
ANSWER_1 = 26904
ANSWER_2 = 43594368


def parse(data: str):
    """Optional. Called afresh for each run of each part; its time is included."""
    return data.split()

btn_append = re.compile(r'^\[(\d)\]$')
btn_multiply = re.compile(r'^\[\*(\d)\]$')
btn_divide = re.compile(r'^\[/(\d)\]$')
btn_replace = re.compile(r'^\[(\d)->(\d)\]$')

def press(screen: str, button: str):
    oldscreen = screen
    if button == '[bksp]':
        if len(screen) > 1:
            screen = screen[:-1]
        else:
            screen = '0'
    elif button == '[oct]':
        screen = f'{oct(int(screen))[2:]}'
    elif (m := btn_replace.match(button)) is not None:
        old, new = m.groups()
        screen = screen.replace(old, new)
    elif (m := btn_append.match(button)) is not None:
        digit = m.group(1)
        if screen == '0':
            screen = digit
        else:
            screen += digit
    elif (m := btn_multiply.match(button)) is not None:
        factor = int(m.group(1))
        screen = str(int(screen) * factor)
    elif (m := btn_divide.match(button)) is not None:
        divisor = int(m.group(1))
        screen = str(int(screen) // divisor)
    if len(screen) > 4:
        screen = oldscreen
    return screen


def part1(data: list[str]):
    seen: set[tuple[int, str]] = set()
    presses = 3
    p=0
    while p < presses:
        for button in data:
            if p == 0:
                screen = press('0', button)
                set.add(seen, (p, screen))
            else:
                new_seen: set[tuple[int, str]] = set()
                for pr, screen in seen:
                    if pr == p - 1:
                        new_screen = press(screen, button)
                        if (p, new_screen) not in seen:
                            set.add(new_seen, (p, new_screen))
                seen.update(new_seen)
        p += 1
    return sum(int(screen) for p, screen in seen if p == presses-1)



def part2(data: list[str]):
    seen: set[str] = set()
    p=0
    updated=True
    while updated:
        updated=False
        for button in data:
            if p == 0:
                screen = press('0', button)
                set.add(seen, screen)
                updated=True
            else:
                new_seen: set[str] = set()
                for screen in seen:
                    new_screen = press(screen, button)
                    if new_screen not in seen:
                        set.add(new_seen, new_screen)
                        updated=True
                seen.update(new_seen)
        p += 1
    return sum(int(screen) for screen in seen)
