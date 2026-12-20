from __future__ import annotations

from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day01Module(Protocol):
    def parse_input(self, lines: list[str]) -> list[int]: ...

    def part1(self, ids: list[int], top: int = 3) -> int: ...

    def part2(self, ids: list[int], top: int = 3) -> int: ...


day01 = cast(Day01Module, load_day(2026, 1))


def test_sample_parts() -> None:
    ids = day01.parse_input(read_input_lines(2026, 1, variant="sample"))
    assert day01.part1(ids) == 76 * 57 * 43 == 186276
    assert day01.part2(ids) == 45 * 78 * 55 == 193050


def test_rejects_non_integer_line() -> None:
    with pytest.raises(ValueError, match="integer ID"):
        day01.parse_input(["12", "x7"])


@pytest.mark.parametrize("top", [0, -1, -4])
def test_both_rankings_require_a_positive_top(top: int) -> None:
    ids = [2, 2, 2, 3, 3, 4]
    with pytest.raises(ValueError, match="top must be positive"):
        day01.part1(ids, top)
    with pytest.raises(ValueError, match="top must be positive"):
        day01.part2(ids, top)


def test_one_rank_and_all_ranks_are_valid() -> None:
    ids = [2, 2, 2, 3, 3, 4]
    assert day01.part1(ids, 1) == 2
    assert day01.part2(ids, 1) == 4
    assert day01.part1(ids, 3) == day01.part2(ids, 3) == 24


def test_rejects_tie_for_last_place() -> None:
    with pytest.raises(ValueError, match="tie for place 3"):
        day01.part1([1, 1, 2, 2, 3, 4])
    with pytest.raises(ValueError, match="tie for place 3"):
        day01.part2([1, 2, 3, 3, 4, 4, 5, 5, 5])


def test_rejects_too_few_distinct_ids() -> None:
    with pytest.raises(ValueError, match="at least 3 distinct"):
        day01.part1([5, 5, 6])
