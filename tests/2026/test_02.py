from __future__ import annotations

from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day02Module(Protocol):
    def parse_input(self, lines: list[str]) -> str: ...

    def part1(self, program: str) -> int: ...

    def part2(self, program: str) -> int: ...


day02 = cast(Day02Module, load_day(2026, 2))


def test_sample_parts() -> None:
    program = day02.parse_input(read_input_lines(2026, 2, variant="sample"))
    assert day02.part1(program) == 16
    assert day02.part2(program) == 25


@pytest.mark.parametrize(
    ("program", "distance"),
    [("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)],
)
def test_part1_examples(program: str, distance: int) -> None:
    assert day02.part1(program) == distance


@pytest.mark.parametrize(
    ("program", "distance"),
    [("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103)],
)
def test_part2_examples(program: str, distance: int) -> None:
    assert day02.part2(program) == distance


def test_part2_matches_rearranged_program() -> None:
    assert day02.part2("rybryb") == day02.part1("rrbbyy")
    assert day02.part2("vrvbvg") == day02.part1("rvvvbg")


def test_rejects_unknown_colour() -> None:
    with pytest.raises(ValueError, match="Unknown waypoint colours"):
        day02.parse_input(["roxgb"])


def test_rejects_empty_input() -> None:
    with pytest.raises(ValueError, match="empty input"):
        day02.parse_input(["", "  "])
