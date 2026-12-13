"""Advent of Code runner. Day files import `Test` (and optionally `example`) from here."""

from __future__ import annotations

import textwrap
from dataclasses import dataclass, field
from typing import Any

from . import config

__all__ = ["Test", "example"]


@dataclass(frozen=True)
class ExampleFile:
    """An example input kept in the git-ignored inputs/<year>/examples/ folder."""

    name: str

    def read(self) -> str:
        path = config.example_path(self.name)
        if not path.is_file():
            raise FileNotFoundError(f"example file missing: {path.relative_to(config.ROOT)}")
        return path.read_text()


def example(name: str) -> ExampleFile:
    """Refer to inputs/<year>/examples/<name>.txt instead of pasting the example into the day file."""
    return ExampleFile(name)


def normalise(text: str) -> str:
    """Make an inline triple-quoted example look like a real input file.

    Drops one leading newline (so the text can start on the line after the
    quotes), removes common indentation, and ends with exactly one newline.
    """
    text = textwrap.dedent(text.removeprefix("\n"))
    return text.rstrip("\n") + "\n"


@dataclass
class Test:
    """One example: input, expected answer (None = unknown, just show me), and
    optional keyword arguments passed to the part function for this test only
    (for puzzles where the example uses e.g. a smaller grid or fewer steps).
    """

    input: str | ExampleFile
    expected: Any = None
    params: dict[str, Any] = field(default_factory=dict)

    def __init__(self, input: str | ExampleFile, expected: Any = None, /, **params: Any):
        self.input, self.expected, self.params = input, expected, params

    def resolve(self) -> str:
        return self.input.read() if isinstance(self.input, ExampleFile) else normalise(self.input)
