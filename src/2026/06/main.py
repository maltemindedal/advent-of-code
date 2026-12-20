from __future__ import annotations

import math
import re
from collections import deque
from itertools import product

from utils.io import read_input_lines

YEAR = 2026
DAY = 6

_LINE = re.compile(r"(\d+)-(\d+(?:,\d+)*)")

Anchors = tuple[tuple[int, tuple[int, int]], ...]

# Where the puzzle places lights 1, 2 and 3, and the light whose coordinates part 2 asks for.
ANCHORS: Anchors = ((1, (47, 30)), (2, (29, 59)), (3, (56, 35)))
TARGET = 2026
# The puzzle's smaller placement for its example, which asks for light 7.
SAMPLE_ANCHORS: Anchors = ((1, (11, 20)), (2, (10, 22)), (3, (12, 20)))
SAMPLE_TARGET = 7


def parse_input(lines: list[str]) -> dict[int, set[int]]:
    """Return each light's neighbours, with every connection recorded in both directions."""

    neighbours: dict[int, set[int]] = {}
    for line in lines:
        if not line.strip():
            continue
        match = _LINE.fullmatch(line.strip())
        if match is None:
            raise ValueError(f"Expected '<id>-<id>,<id>...', got {line!r}")
        light = int(match[1])
        for other in map(int, match[2].split(",")):
            if other == light:
                raise ValueError(f"Light {light} is connected to itself")
            neighbours.setdefault(light, set()).add(other)
            neighbours.setdefault(other, set()).add(light)
    if not neighbours:
        raise ValueError("Expected connections, got an empty input")
    return neighbours


def _distances(neighbours: dict[int, set[int]], start: int) -> dict[int, int]:
    distance: dict[int, int] = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for other in neighbours[light]:
            if other not in distance:
                distance[other] = distance[light] + 1
                queue.append(other)
    return distance


def layout(neighbours: dict[int, set[int]]) -> list[list[int]]:
    """Return the lights as rows of the square grid, in one of its eight orientations.

    A corner has two neighbours, and the distance from a corner is the Manhattan distance on the
    grid, so the distances from two corners on the same side fix every light's row and column.
    """

    size = math.isqrt(len(neighbours))
    if size * size != len(neighbours) or size < 2:
        raise ValueError(f"{len(neighbours)} lights cannot form a square grid of two or more rows")
    for light, adjacent in neighbours.items():
        for other in adjacent:
            if other == light:
                raise ValueError(f"Light {light} is connected to itself")
            if other not in neighbours:
                raise ValueError(f"Unknown light {other} connected to light {light}")
            if light not in neighbours[other]:
                raise ValueError(f"Neighbour map must link {light} and {other} in both directions")

    corners = sorted(light for light, adjacent in neighbours.items() if len(adjacent) == 2)
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corner lights, found {len(corners)}")
    from_first = _distances(neighbours, corners[0])
    if len(from_first) != len(neighbours):
        raise ValueError("The lights are not all connected")
    # The two corners at distance size - 1 share a side with the first; either will do.
    second = next((light for light in corners[1:] if from_first[light] == size - 1), None)
    if second is None:
        raise ValueError(f"No corner is {size - 1} wires from corner {corners[0]}")
    from_second = _distances(neighbours, second)

    grid = [[-1] * size for _ in range(size)]
    for light in neighbours:
        # from_first = row + col and from_second = row + (size - 1 - col).
        row_twice = from_first[light] + from_second[light] - (size - 1)
        col_twice = from_first[light] - from_second[light] + (size - 1)
        row, col = row_twice // 2, col_twice // 2
        if row_twice % 2 or not (0 <= row < size and 0 <= col < size) or grid[row][col] != -1:
            raise ValueError(f"Light {light} does not fit the {size}x{size} grid")
        grid[row][col] = light
    for row, cells in enumerate(grid):
        for col, light in enumerate(cells):
            expected = {
                grid[r][c]
                for r, c in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1))
                if 0 <= r < size and 0 <= c < size
            }
            if neighbours[light] != expected:
                raise ValueError(f"Light {light}'s connections do not match a square grid")
    return grid


def part1(neighbours: dict[int, set[int]]) -> int:
    """Return the ID of the light exactly in the middle of the grid."""

    grid = layout(neighbours)
    if len(grid) % 2 == 0:
        raise ValueError(f"A {len(grid)}x{len(grid)} grid has no single middle light")
    middle = len(grid) // 2
    return grid[middle][middle]


def place(grid: list[list[int]], anchors: Anchors) -> dict[int, tuple[int, int]]:
    """Return every light's coordinates once the grid is flipped and rotated onto `anchors`.

    Lights one wire apart are one unit apart, so the placement is one of the grid's eight
    orientations followed by a shift; the anchors must pick out exactly one of them.
    """

    if not anchors:
        raise ValueError("Cannot place the grid without anchors")
    size = len(grid)
    if size < 2 or any(len(row) != size for row in grid):
        raise ValueError("Expected a square grid of two or more rows")

    cells: dict[int, tuple[int, int]] = {}
    for row, lights in enumerate(grid):
        for col, light in enumerate(lights):
            if light in cells:
                raise ValueError(f"Duplicate light {light} in grid")
            cells[light] = (row, col)

    for light, _ in anchors:
        if light not in cells:
            raise ValueError(f"Anchor light {light} is not in the grid")
    placements: list[dict[int, tuple[int, int]]] = []
    for swap, x_sign, y_sign in product((False, True), (1, -1), (1, -1)):
        oriented = {
            light: (x_sign * (col if swap else row), y_sign * (row if swap else col))
            for light, (row, col) in cells.items()
        }
        first, (first_x, first_y) = anchors[0]
        shift_x = first_x - oriented[first][0]
        shift_y = first_y - oriented[first][1]
        placement = {light: (x + shift_x, y + shift_y) for light, (x, y) in oriented.items()}
        if all(placement[light] == point for light, point in anchors):
            placements.append(placement)
    if len(placements) != 1:
        raise ValueError(
            f"The anchors fit {len(placements)} orientations of the grid, not exactly one"
        )
    return placements[0]


def part2(neighbours: dict[int, set[int]], anchors: Anchors = ANCHORS, target: int = TARGET) -> str:
    """Return the `x,y` coordinates of light `target` once the grid is placed on `anchors`."""

    placement = place(layout(neighbours), anchors)
    if target not in placement:
        raise ValueError(f"Light {target} is not in the grid")
    x, y = placement[target]
    return f"{x},{y}"


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    lines = read_input_lines(YEAR, DAY, variant)
    neighbours = parse_input(lines)
    print(f"Part 1: {part1(neighbours)}")
    # The puzzle gives its example its own anchors and target; the real ones do not fit it.
    if variant == "sample":
        print(f"Part 2: {part2(neighbours, SAMPLE_ANCHORS, SAMPLE_TARGET)}")
    else:
        print(f"Part 2: {part2(neighbours)}")


if __name__ == "__main__":
    run()
