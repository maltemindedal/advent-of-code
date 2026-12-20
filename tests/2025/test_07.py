from __future__ import annotations

from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day07Module(Protocol):
    def part1(self, lines: list[str]) -> int: ...

    def part2(self, lines: list[str]) -> int: ...


day07 = cast(Day07Module, load_day(2025, 7))


def test_sample_splits_match_description() -> None:
    lines = read_input_lines(2025, 7, variant="sample")
    assert day07.part1(lines) == 21
    assert day07.part2(lines) == 40


@pytest.mark.parametrize(
    ("diagram", "error"),
    [
        (["..", "^."], "start"),
        (["SS", "^."], "start"),
        (["S.", ".S"], "start"),
        (["S.", "?."], "row 2"),
        ([".?", "S."], "row 1"),
    ],
)
def test_both_parts_validate_the_whole_diagram(diagram: list[str], error: str) -> None:
    with pytest.raises(ValueError, match=error):
        day07.part1(diagram)
    with pytest.raises(ValueError, match=error):
        day07.part2(diagram)


def test_short_rows_are_padded_and_the_start_can_be_below_the_first_row() -> None:
    diagram = ["...", ".S", ".^", "."]
    assert day07.part1(diagram) == 1
    assert day07.part2(diagram) == 2


def test_chain_reaction_with_adjacent_splitters() -> None:
    diagram = [
        "..S..",
        "..^..",
        ".^^^.",
        ".....",
    ]

    # The first splitter creates two beams. The next row produces three.
    assert day07.part1(diagram) == 3
    # Part 2 keeps both timelines when paths converge in the middle column.
    assert day07.part2(diagram) == 4


def test_timelines_preserved_on_merge() -> None:
    diagram = [
        ".S.",
        ".^.",
        "^.^",
        "...",
    ]

    # Both splitters send beams into the center column. Part 2 adds the paths.
    assert day07.part1(diagram) == 3
    assert day07.part2(diagram) == 2
