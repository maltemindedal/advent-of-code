from __future__ import annotations

import random
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines

Anchors = tuple[tuple[int, tuple[int, int]], ...]


class Day06Module(Protocol):
    ANCHORS: Anchors
    SAMPLE_ANCHORS: Anchors
    SAMPLE_TARGET: int

    def parse_input(self, lines: list[str]) -> dict[int, set[int]]: ...

    def layout(self, neighbours: dict[int, set[int]]) -> list[list[int]]: ...

    def place(self, grid: list[list[int]], anchors: Anchors) -> dict[int, tuple[int, int]]: ...

    def part1(self, neighbours: dict[int, set[int]]) -> int: ...

    def part2(
        self, neighbours: dict[int, set[int]], anchors: Anchors = ..., target: int = ...
    ) -> str: ...


day06 = cast(Day06Module, load_day(2026, 6))

# The example unfolds into this shape, in the orientation the puzzle draws it.
SAMPLE_GRID = [[4, 9, 2], [1, 6, 5], [3, 8, 7]]


def _symmetries(grid: list[list[int]]) -> list[list[list[int]]]:
    shapes: list[list[list[int]]] = []
    for _ in range(4):
        grid = [list(row) for row in zip(*grid[::-1], strict=True)]
        shapes += [grid, [row[::-1] for row in grid]]
    return shapes


def _manual(grid: list[list[int]], rng: random.Random) -> list[str]:
    # Lists each wire once, from a random end, and shuffles the lines.
    size = len(grid)
    wires: dict[int, list[int]] = {}
    for row in range(size):
        for col in range(size):
            for other_row, other_col in ((row + 1, col), (row, col + 1)):
                if other_row < size and other_col < size:
                    ends = [grid[row][col], grid[other_row][other_col]]
                    rng.shuffle(ends)
                    wires.setdefault(ends[0], []).append(ends[1])
    lines = [f"{light}-{','.join(map(str, others))}" for light, others in wires.items()]
    rng.shuffle(lines)
    return lines


def test_sample_parts() -> None:
    neighbours = day06.parse_input(read_input_lines(2026, 6, variant="sample"))
    assert day06.layout(neighbours) in _symmetries(SAMPLE_GRID)
    assert day06.part1(neighbours) == 6
    assert day06.part2(neighbours, day06.SAMPLE_ANCHORS, day06.SAMPLE_TARGET) == "12,22"


def test_sample_placement() -> None:
    neighbours = day06.parse_input(read_input_lines(2026, 6, variant="sample"))
    placement = day06.place(day06.layout(neighbours), day06.SAMPLE_ANCHORS)
    # The example's anchors put the drawn rows along x and the drawn columns along y.
    expected = {
        light: (10 + row, 20 + col)
        for row, lights in enumerate(SAMPLE_GRID)
        for col, light in enumerate(lights)
    }
    assert placement == expected


def test_random_grids_unfold_and_place() -> None:
    rng = random.Random(20250928)
    for _ in range(100):
        size = rng.choice([3, 5, 7, 9])
        ids = rng.sample(range(1, 10 * size * size), size * size)
        grid = [ids[row * size : (row + 1) * size] for row in range(size)]
        neighbours = day06.parse_input(_manual(grid, rng))

        assert day06.layout(neighbours) in _symmetries(grid)
        assert day06.part1(neighbours) == grid[size // 2][size // 2]

        # Place the grid by a random orientation and shift, then recover it from three corners.
        shape = rng.choice(_symmetries(grid))
        shift_x, shift_y = rng.randint(-50, 50), rng.randint(-50, 50)
        truth = {
            light: (shift_x + row, shift_y + col)
            for row, lights in enumerate(shape)
            for col, light in enumerate(lights)
        }
        anchors = tuple(
            (light, truth[light]) for light in (shape[0][0], shape[0][-1], shape[-1][0])
        )
        target = rng.choice(ids)
        assert day06.part2(neighbours, anchors, target) == "{},{}".format(*truth[target])


@pytest.mark.parametrize(
    "grid",
    [
        [],
        [[1]],
        [[1, 2], [3]],
        [[1, 2, 4], [3, 5, 6]],
    ],
)
def test_place_requires_a_square_grid(grid: list[list[int]]) -> None:
    anchors = ((1, (0, 0)), (2, (0, 1)), (3, (1, 0)))
    with pytest.raises(ValueError, match="square grid"):
        day06.place(grid, anchors)


def test_place_rejects_repeated_light_ids_even_when_the_anchors_fit() -> None:
    anchors = ((1, (0, 0)), (2, (0, 1)), (3, (1, 1)))
    with pytest.raises(ValueError, match="Duplicate light 3"):
        day06.place([[1, 2], [3, 3]], anchors)


def test_smallest_square_can_be_placed_with_zero_as_a_light_id() -> None:
    anchors = ((0, (0, 0)), (1, (0, 1)), (2, (1, 0)))
    assert day06.place([[0, 1], [2, 3]], anchors) == {0: (0, 0), 1: (0, 1), 2: (1, 0), 3: (1, 1)}


def test_empty_anchors_cannot_place_grid() -> None:
    with pytest.raises(ValueError, match="anchor"):
        day06.place(SAMPLE_GRID, ())


def test_anchors_on_one_line_are_ambiguous() -> None:
    neighbours = day06.parse_input(read_input_lines(2026, 6, variant="sample"))
    # Lights 4, 9 and 2 share a row, so the grid can still flip across it.
    anchors = ((4, (0, 0)), (9, (0, 1)), (2, (0, 2)))
    with pytest.raises(ValueError, match="fit 2 orientations"):
        day06.place(day06.layout(neighbours), anchors)


def test_real_anchors_do_not_fit_the_sample() -> None:
    neighbours = day06.parse_input(read_input_lines(2026, 6, variant="sample"))
    with pytest.raises(ValueError, match="fit 0 orientations"):
        day06.part2(neighbours, day06.ANCHORS, 7)


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        (["7-8", "6 9"], "Expected '<id>-<id>"),
        (["7-7"], "connected to itself"),
        (["", "  "], "empty input"),
    ],
)
def test_rejects_malformed_input(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day06.parse_input(lines)


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        (["1-2", "2-3"], "square grid of two or more rows"),
        (["1-2", "2-3", "3-4", "4-5", "5-6", "6-7", "7-8", "8-9", "9-1"], "found 9"),
        (["1-2,3,4,5", "2-3,4,5", "3-4,5", "4-5", "6-7", "7-8", "8-9", "9-6"], "not all connected"),
        # The example with wires 4-9 and 5-7 swapped for 4-7 and 5-9, which keeps every degree.
        (["4-7,1", "9-2,6,5", "1-6,3", "6-5,8", "3-8", "8-7", "2-5"], "No corner is 2 wires"),
        # The example with wires 1-3 and 6-8 swapped for 1-6 and 3-8, nudging a light off the grid.
        (
            ["4-9,1", "9-2", "1-6,3", "6-5", "3-8", "8-7", "2-5", "5-7", "9-8", "6-8"],
            "does not fit",
        ),
    ],
)
def test_rejects_graphs_that_are_not_grids(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day06.layout(day06.parse_input(lines))


@pytest.mark.parametrize(
    ("neighbours", "message"),
    [
        ({1: {2, 9}, 2: {1, 4}, 3: {9, 4}, 4: {2, 3}}, "Unknown light 9"),
        ({1: {2, 3}, 2: {3, 4}, 3: {2, 4}, 4: {2, 3}}, "both directions"),
        ({1: {1, 2}, 2: {1, 4}, 3: {4}, 4: {2, 3}}, "connected to itself"),
    ],
)
def test_layout_rejects_invalid_neighbour_maps(
    neighbours: dict[int, set[int]], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        day06.layout(neighbours)


def test_even_grid_has_no_middle() -> None:
    with pytest.raises(ValueError, match="no single middle"):
        day06.part1(day06.parse_input(["1-2,3", "4-2,3"]))
