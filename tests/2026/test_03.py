from __future__ import annotations

import random
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day03Module(Protocol):
    def parse_input(self, lines: list[str]) -> list[frozenset[int]]: ...

    def part1(self, trees: list[frozenset[int]]) -> int: ...

    def part2(self, trees: list[frozenset[int]]) -> int: ...


day03 = cast(Day03Module, load_day(2026, 3))


def _naive_squares(grid: list[str]) -> int:
    height, width = len(grid), len(grid[0])
    return sum(
        1
        for row in range(height)
        for col in range(width)
        for size in range(1, min(height - row, width - col))
        if all(grid[r][c] == "#" for r in (row, row + size) for c in (col, col + size))
    )


def _naive_rotated_squares(grid: list[str]) -> int:
    # Exactly one of a square's four edge vectors has dx > 0 and dy >= 0, so each counts once.
    height, width = len(grid), len(grid[0])

    def tree(row: int, col: int) -> bool:
        return 0 <= row < height and 0 <= col < width and grid[row][col] == "#"

    return sum(
        1
        for row in range(height)
        for col in range(width)
        for dx in range(1, max(height, width))
        for dy in range(max(height, width))
        if tree(row, col)
        and tree(row + dy, col + dx)
        and tree(row + dy + dx, col + dx - dy)
        and tree(row + dx, col - dy)
    )


def test_sample_parts() -> None:
    trees = day03.parse_input(read_input_lines(2026, 3, variant="sample"))
    assert day03.part1(trees) == 5
    assert day03.part2(trees) == 6


@pytest.mark.parametrize(
    ("grid", "squares"),
    [
        ("#...#/...../...../...../#...#", 1),
        (".#..#/...../...../.#..#/.....", 1),
        ("...../.##../.##../.....", 1),
        ("#.###/.##.#/##.##/.#.#./.##.#", 1),
        ("#..#/.##./.##./#..#", 2),
        ("#...#/...../..#.#/...../#.#.#", 2),
        ("#...#../......./..#...#/......./#...#../......./..#...#", 2),
        (".##../.##.#/...../#.##./..##.", 2),
        ("#.#.#/...../#.#.#/...../#.#.#", 5),
        ("#####/#####/#####/#####/#####", 30),
    ],
)
def test_part1_examples(grid: str, squares: int) -> None:
    assert day03.part1(day03.parse_input(grid.split("/"))) == squares


@pytest.mark.parametrize(
    ("grid", "squares"),
    [
        ("#...#/...../...../...../#...#", 1),
        (".#.../....#/...../#..../...#.", 1),
        ("..#../...../#...#/...../..#..", 1),
        ("....#../......./#....../......./......#/......./..#....", 1),
        ("#..#..#/......./......./#..#..#/......./......./#..#..#", 6),
        ("..#..../....#../.#....#/...#.../#....#./..#..../....#..", 6),
        ("#.###/.##.#/##.##/.#.#./.##.#", 5),
        ("#######/#######/#######/#######/#######/#######/#######", 196),
    ],
)
def test_part2_examples(grid: str, squares: int) -> None:
    assert day03.part2(day03.parse_input(grid.split("/"))) == squares


def test_parts_match_naive_counts() -> None:
    rng = random.Random(20250928)
    for _ in range(200):
        height, width = rng.randint(1, 12), rng.randint(1, 12)
        density = rng.random()
        grid: list[str] = [
            "".join("#" if rng.random() < density else "." for _ in range(width))
            for _ in range(height)
        ]
        trees = day03.parse_input(grid)
        assert day03.part1(trees) == _naive_squares(grid)
        assert day03.part2(trees) == _naive_rotated_squares(grid)


def test_rejects_unknown_cell() -> None:
    with pytest.raises(ValueError, match="unknown cells"):
        day03.parse_input(["#.x"])


def test_rejects_ragged_rows() -> None:
    with pytest.raises(ValueError, match="expected 3"):
        day03.parse_input(["#.#", "##"])


def test_rejects_empty_input() -> None:
    with pytest.raises(ValueError, match="empty input"):
        day03.parse_input(["", "  "])
