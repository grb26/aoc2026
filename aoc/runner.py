"""Load day modules, run tests and real inputs, collect results."""

from __future__ import annotations

import importlib.util
import io
import re
import sys
import time
import traceback
from contextlib import redirect_stdout
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from types import ModuleType
from typing import Any

from . import config, fetch

for p in (config.ROOT, config.DAYS_DIR):  # so day files can import aoc and shared helpers
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

DAY_FILE = re.compile(r"day(\d{1,2})\.py")


class Status(Enum):
    OK = "ok"  # ran on real input
    NOT_IMPLEMENTED = "not implemented"
    TESTS_FAILED = "tests failed"  # real input skipped
    ERROR = "error"
    NO_INPUT = "no input"
    INTERRUPTED = "interrupted"
    NOT_RUN = "not run"  # --tests-only


@dataclass
class Call:
    """The outcome of calling a part function once."""

    value: Any = None
    error: str | None = None  # formatted traceback
    error_line: str | None = None  # just "ValueError: ..."
    not_implemented: bool = False
    output: str = ""
    ns: int = 0


@dataclass
class TestResult:
    index: int
    expected: Any
    call: Call

    @property
    def passed(self) -> bool | None:
        if self.call.error or self.call.not_implemented:
            return False
        if self.expected is None:
            return None
        return same(self.call.value, self.expected)


@dataclass
class PartResult:
    part: int
    status: Status = Status.NOT_RUN
    tests: list[TestResult] = field(default_factory=list)
    real: Call | None = None
    known_answer: Any = None
    message: str = ""

    @property
    def tests_failed(self) -> int:
        return sum(t.passed is False for t in self.tests)

    @property
    def tests_passed(self) -> int:
        return sum(t.passed is True for t in self.tests)

    @property
    def tests_unknown(self) -> int:
        return sum(t.passed is None for t in self.tests)

    @property
    def verified(self) -> bool | None:
        """True/False if a known answer was recorded and we have a real answer."""
        if self.known_answer is None or self.real is None or self.status is not Status.OK:
            return None
        return same(self.real.value, self.known_answer)


@dataclass
class DayResult:
    day: int
    title: str = ""
    parts: list[PartResult] = field(default_factory=list)
    load_error: str | None = None

    @property
    def stars(self) -> int:
        return sum(p.verified is True for p in self.parts)


def same(a: Any, b: Any) -> bool:
    # AoC answers are submitted as text, so 42 == "42".
    return str(a).strip() == str(b).strip()


def discover_days() -> list[int]:
    return sorted(int(m.group(1)) for f in config.DAYS_DIR.glob("day*.py") if (m := DAY_FILE.fullmatch(f.name)))


def load_module(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"aoc_{path.stem}", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def title_of(module: ModuleType) -> str:
    match = re.search(r"Day \d+:\s*(.*)", module.__doc__ or "")
    title = match.group(1).strip() if match else ""
    return "" if title in ("", "?") else title


def format_traceback(exc: BaseException) -> str:
    """Traceback without the framework's and importlib's own frames."""
    te = traceback.TracebackException.from_exception(exc)
    framework = str(Path(__file__).parent)
    te.stack = traceback.StackSummary.from_list(
        [f for f in te.stack if not (f.filename.startswith(framework) or f.filename.startswith("<frozen"))]
    )
    return "".join(te.format())


def _format_error(exc: BaseException) -> tuple[str, str]:
    return format_traceback(exc), f"{type(exc).__name__}: {exc}".strip().rstrip(":")


def call_part(module: ModuleType, part: int, raw: str, params: dict[str, Any]) -> Call:
    fn = getattr(module, f"part{part}", None)
    if fn is None:
        return Call(not_implemented=True)
    parse = getattr(module, "parse", None)
    buffer = io.StringIO()
    result = Call()
    start = time.perf_counter_ns()
    try:
        with redirect_stdout(buffer):
            data = parse(raw) if callable(parse) else raw
            result.value = fn(data, **params)
    except NotImplementedError:
        result.not_implemented = True
    except Exception as exc:  # noqa: BLE001 - report anything the solution throws
        result.error, result.error_line = _format_error(exc)
    finally:
        result.ns = time.perf_counter_ns() - start
        result.output = buffer.getvalue()
    return result


class InputCache:
    """Fetch each day's input at most once per run; stop fetching after a fatal error."""

    def __init__(self, offline: bool = False):
        self.offline = offline
        self.fatal: str | None = None
        self.results: dict[int, str | fetch.FetchError] = {}

    def get(self, day: int) -> str:
        if day not in self.results:
            try:
                if config.input_path(day).is_file():
                    self.results[day] = config.input_path(day).read_text()
                elif self.offline:
                    raise fetch.FetchError("not cached (offline)")
                elif self.fatal:
                    raise fetch.FetchError(self.fatal)
                else:
                    self.results[day] = fetch.get_input(day)
            except fetch.FetchError as e:
                if e.fatal:
                    self.fatal = str(e)
                self.results[day] = e
        value = self.results[day]
        if isinstance(value, Exception):
            raise value
        return value


@dataclass
class Options:
    run_tests: bool = True
    run_real: bool = True
    force: bool = False  # run real input even if tests fail
    offline: bool = False


def run_part(module: ModuleType, day: int, part: int, inputs: InputCache, opts: Options) -> PartResult:
    result = PartResult(part, known_answer=getattr(module, f"ANSWER_{part}", None))
    if not hasattr(module, f"part{part}"):
        result.status = Status.NOT_IMPLEMENTED
        return result

    if opts.run_tests:
        for i, test in enumerate(getattr(module, f"TESTS_{part}", []) or [], 1):
            try:
                raw = test.resolve()
            except OSError as e:
                result.tests.append(TestResult(i, test.expected, Call(error=str(e), error_line=str(e))))
                continue
            call = call_part(module, part, raw, test.params)
            if call.not_implemented:
                result.status = Status.NOT_IMPLEMENTED
                result.tests.clear()
                return result
            result.tests.append(TestResult(i, test.expected, call))

    if not opts.run_real:
        result.status = Status.NOT_RUN
        return result
    if result.tests_failed and not opts.force:
        result.status = Status.TESTS_FAILED
        return result

    try:
        raw = inputs.get(day)
    except fetch.FetchError as e:
        result.status, result.message = Status.NO_INPUT, str(e)
        return result

    result.real = call_part(module, part, raw, {})
    if result.real.not_implemented:
        result.status = Status.NOT_IMPLEMENTED
    elif result.real.error:
        result.status = Status.ERROR
    else:
        result.status = Status.OK
    return result


def run_day(day: int, inputs: InputCache, opts: Options, on_part=None) -> DayResult:
    result = DayResult(day)
    try:
        module = load_module(config.day_path(day))
    except Exception as exc:  # noqa: BLE001 - syntax errors etc. in the day file
        result.load_error = format_traceback(exc)
        return result
    result.title = title_of(module)
    for part in (1, 2):
        if on_part:
            on_part(day, part)
        try:
            result.parts.append(run_part(module, day, part, inputs, opts))
        except KeyboardInterrupt:
            result.parts.append(PartResult(part, Status.INTERRUPTED))
            raise _Interrupted(result) from None
    return result


class _Interrupted(Exception):
    def __init__(self, partial: DayResult):
        self.partial = partial


def run_days(days: list[int], opts: Options, on_part=None) -> tuple[list[DayResult], bool]:
    """Run the given days. Returns (results, interrupted)."""
    inputs = InputCache(offline=opts.offline)
    results: list[DayResult] = []
    for day in days:
        try:
            results.append(run_day(day, inputs, opts, on_part))
        except _Interrupted as e:
            results.append(e.partial)
            return results, True
    return results, False
