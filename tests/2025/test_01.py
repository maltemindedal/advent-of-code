from __future__ import annotations

from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day01Module(Protocol):
    def parse_input(self, lines: list[str]) -> object: ...

    def part1(self, rotations: object, start: int = 50) -> int: ...

    def part2(self, rotations: object, start: int = 50) -> int: ...


day01 = cast(Day01Module, load_day(2025, 1))


def test_sample_parts() -> None:
    lines = read_input_lines(2025, 1, variant="sample")
    rotations = day01.parse_input(lines)
    assert day01.part1(rotations) == 3
    assert day01.part2(rotations) == 6


@pytest.mark.parametrize("line", ["L-50", "R-50", "R+3", "L1_0", "R", "L 5"])
def test_rotation_requires_an_unsigned_click_count(line: str) -> None:
    with pytest.raises(ValueError, match="click count"):
        day01.parse_input([line])


def test_zero_clicks_leave_the_dial_on_zero_without_crossing_it() -> None:
    rotations = day01.parse_input([" L00 ", "R0"])
    assert day01.part1(rotations, start=0) == 2
    assert day01.part2(rotations, start=0) == 0


def test_large_rotation_hits_zero_multiple_times() -> None:
    rotations = day01.parse_input(["R1000"])
    assert day01.part2(rotations, start=50) == 10
