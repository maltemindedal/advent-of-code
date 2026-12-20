from __future__ import annotations

import random
from itertools import product
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day09Module(Protocol):
    def parse_input(self, lines: list[str]) -> list[str]: ...

    def repair(self, board: list[str]) -> list[str]: ...

    def print_time(self, board: list[str]) -> int: ...

    def close_loop(self, board: list[str]) -> list[str]: ...

    def part1(self, board: list[str]) -> int: ...

    def part2(self, board: list[str]) -> int: ...


day09 = cast(Day09Module, load_day(2026, 9))

LARGER_EXAMPLE = [
    "..........",
    ".|.F..|...",
    "..|....-..",
    "...L.F-..J",
    "L...#...-.",
    ".....-...|",
    "..7#L..|..",
    "|.........",
    "..||..-.-.",
    "..........",
]

LARGER_REPAIRED = [
    "F7F-.....7",
    "|||F..|L..",
    "..||FJL-..",
    "...LJF-..J",
    "L..7#L..-7",
    "F..JF-.F7|",
    "|F7#L..|||",
    "|||F...JLJ",
    "||||..---7",
    "LJLJL----J",
]

LARGER_LOOP = [
    "F7F-7F7F-7",
    "|||FJ||L7|",
    "||||FJL-J|",
    "|LJLJF---J",
    "L--7#L---7",
    "F--JF-7F7|",
    "|F7#L7||||",
    "|||F7|LJLJ",
    "|||||L---7",
    "LJLJL----J",
]


def test_sample_parts() -> None:
    board = day09.parse_input(read_input_lines(2026, 9, variant="sample"))
    assert day09.part1(board) == 290521
    assert day09.part2(board) == 662985


def test_sample_walkthrough() -> None:
    board = day09.parse_input(read_input_lines(2026, 9, variant="sample"))
    assert day09.repair(board) == ["F-7#F7", "L.....", "F..JF.", "L..7..", "F.....", "L-J#LJ"]


def test_larger_example() -> None:
    board = day09.parse_input(LARGER_EXAMPLE)
    assert day09.repair(board) == LARGER_REPAIRED
    assert day09.part1(board) == 1853455
    assert day09.close_loop(board) == LARGER_LOOP
    assert day09.part2(board) == 2663193


def test_sample_loop() -> None:
    board = day09.parse_input(read_input_lines(2026, 9, variant="sample"))
    assert day09.close_loop(board) == ["F-7#F7", "L7|FJ|", "FJLJFJ", "L7F7L7", "FJ|L7|", "L-J#LJ"]


_STEPS = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
_SHAPE_OF = {
    frozenset("NS"): "|",
    frozenset("EW"): "-",
    frozenset("SE"): "F",
    frozenset("SW"): "7",
    frozenset("NE"): "L",
    frozenset("NW"): "J",
}


def _naive_loops(board: list[str]) -> set[tuple[str, ...]]:
    # Every Hamiltonian cycle through the non-obstruction tiles, walked from the first tile.
    tiles = [(r, c) for r, line in enumerate(board) for c, tile in enumerate(line) if tile != "#"]
    loops: set[tuple[str, ...]] = set()
    if len(tiles) < 4:
        return loops
    tile_set = set(tiles)

    def neighbours(tile: tuple[int, int]) -> list[tuple[int, int]]:
        steps = [(tile[0] + dr, tile[1] + dc) for dr, dc in _STEPS.values()]
        return [step for step in steps if step in tile_set]

    def record(path: list[tuple[int, int]]) -> None:
        rows = [list(line) for line in board]
        for i, (r, c) in enumerate(path):
            dirs = frozenset(
                name
                for name, (dr, dc) in _STEPS.items()
                for nr, nc in (path[i - 1], path[(i + 1) % len(path)])
                if (r + dr, c + dc) == (nr, nc)
            )
            rows[r][c] = _SHAPE_OF[dirs]
        loops.add(tuple("".join(row) for row in rows))

    def extend(path: list[tuple[int, int]], seen: set[tuple[int, int]]) -> None:
        if len(path) == len(tiles):
            if path[0] in neighbours(path[-1]):
                record(path)
            return
        for step in neighbours(path[-1]):
            if step not in seen:
                seen.add(step)
                path.append(step)
                extend(path, seen)
                path.pop()
                seen.remove(step)

    extend([tiles[0]], {tiles[0]})
    return loops


@pytest.mark.requirement(id="LOOP-01")
def test_every_two_by_two_board_matches_the_perimeter_cycle() -> None:
    # A 2x2 board admits at most the perimeter cycle.
    for cells in product(".#|-F7LJ", repeat=4):
        board = ["".join(cells[:2]), "".join(cells[2:])]
        if all(given in (".", tile) for given, tile in zip(cells, "F7LJ", strict=True)):
            assert day09.close_loop(board) == ["F7", "LJ"]
        else:
            with pytest.raises(ValueError, match="No single loop"):
                day09.close_loop(board)


def test_every_three_by_four_obstruction_mask_matches_naive_loops() -> None:
    for cells in product(".#", repeat=12):
        board = ["".join(cells[start : start + 4]) for start in range(0, 12, 4)]
        loops = _naive_loops(board)
        if len(loops) == 1:
            assert tuple(day09.close_loop(board)) in loops, board
        else:
            message = "More than one loop" if loops else "No single loop"
            with pytest.raises(ValueError, match=message):
                day09.close_loop(board)


def test_random_boards_match_naive_loops() -> None:
    rng = random.Random(20250928)
    unique = several = none = 0
    for _ in range(300):
        height, width = rng.randint(2, 4), rng.randint(2, 5)
        plain: list[str] = [
            "".join("#" if rng.random() < 0.05 else "." for _ in range(width))
            for _ in range(height)
        ]
        loops = sorted(_naive_loops(plain))
        if not loops:
            none += 1
            with pytest.raises(ValueError, match="No single loop"):
                day09.close_loop(plain)
            continue
        loop = rng.choice(loops)
        board = [
            "".join(
                tile if tile != "#" and rng.random() < 0.1 else plain[r][c]
                for c, tile in enumerate(line)
            )
            for r, line in enumerate(loop)
        ]
        fitting = [
            candidate
            for candidate in loops
            if all(
                given in ".#" or given == tile
                for given_row, row in zip(board, candidate, strict=True)
                for given, tile in zip(given_row, row, strict=True)
            )
        ]
        if len(fitting) == 1:
            unique += 1
            assert day09.close_loop(board) == list(fitting[0])
        else:
            several += 1
            with pytest.raises(ValueError, match="More than one loop"):
                day09.close_loop(board)
    assert min(unique, several, none) >= 20


@pytest.mark.parametrize(
    "board",
    [
        ["##", "##"],
        ["F7", "LJ", ".."],
        ["F-7", "|.|", "L-J"],
        ["|...", "....", "...."],
        ["..", ".#"],
    ],
)
def test_rejects_a_board_with_no_single_loop(board: list[str]) -> None:
    with pytest.raises(ValueError, match="No single loop"):
        day09.close_loop(board)


@pytest.mark.parametrize(
    "board",
    [
        ["." * 9] * 9,
        ["......#......"] * 6,
        ["........", "..#.....", ".....#..", "........"],
    ],
)
def test_impossible_boards_skip_loop_search(
    board: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def unexpected_search(*_args: object) -> None:
        pytest.fail("A disconnected or colour-imbalanced board cannot contain a spanning loop")

    monkeypatch.setattr(day09, "_LoopSearch", unexpected_search)
    with pytest.raises(ValueError, match="No single loop"):
        day09.close_loop(board)


def test_undamaged_board() -> None:
    board = day09.parse_input(["F-7", "|#|", "L-J"])
    assert day09.repair(board) == board
    assert day09.part1(board) == 50104


@pytest.mark.parametrize(
    ("board", "message"),
    [
        ([], "empty input"),
        ([""], "empty input"),
        (["..", "..#"], "Row 2 has 3 tiles"),
        (["...", ".."], "Row 2 has 2 tiles"),
        (["?.", ".."], "unknown tiles"),
    ],
)
def test_direct_calls_reject_malformed_boards(board: list[str], message: str) -> None:
    for solve in (day09.repair, day09.print_time, day09.close_loop, day09.part1, day09.part2):
        with pytest.raises(ValueError, match=message):
            solve(board)


def test_only_the_parser_strips_whitespace_and_skips_blank_lines() -> None:
    lines = [" .. ", "", ".."]
    assert day09.parse_input(lines) == ["..", ".."]
    with pytest.raises(ValueError, match="unknown tiles"):
        day09.close_loop(lines)


def test_position_factor() -> None:
    # A J in the bottom-right corner of a board 26 tiles tall and 3 wide.
    board = ["###"] * 25 + ["##J"]
    assert day09.print_time(board) == 13 * 2026


def test_rejects_a_trace_with_no_fitting_shape() -> None:
    with pytest.raises(ValueError, match="No trace fits at row 1, column 1"):
        day09.repair(day09.parse_input(["-#", ".."]))


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        ([], "empty input"),
        (["...", ".."], "Row 2 has 2 tiles; expected 3"),
        (["..S"], r"unknown tiles \['S'\]"),
    ],
)
def test_rejects_malformed_input(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day09.parse_input(lines)
