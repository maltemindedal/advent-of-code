from __future__ import annotations

from itertools import combinations

from utils.io import read_input_lines

YEAR = 2026
DAY = 3

TREE = "#"
GROUND = "."


def parse_input(lines: list[str]) -> list[frozenset[int]]:
    """Return, for each row of the map, the set of columns that hold a tree."""

    rows = [line.strip() for line in lines if line.strip()]
    if not rows:
        raise ValueError("Expected a map of trees, got an empty input")
    width = len(rows[0])
    for number, row in enumerate(rows, start=1):
        if len(row) != width:
            raise ValueError(f"Row {number} has {len(row)} cells; expected {width}")
        unknown = sorted(set(row) - {TREE, GROUND})
        if unknown:
            raise ValueError(f"Row {number} has unknown cells {unknown}; expected only '#' or '.'")
    return [frozenset(col for col, cell in enumerate(row) if cell == TREE) for row in rows]


def part1(trees: list[frozenset[int]]) -> int:
    """Count grid-aligned squares whose four corners are all trees."""

    count = 0
    for top, columns in enumerate(trees):
        # Each pair of trees in a row is the top edge of at most one square: the one below it.
        for left, right in combinations(sorted(columns), 2):
            bottom = top + right - left
            if bottom < len(trees) and left in trees[bottom] and right in trees[bottom]:
                count += 1
    return count


def part2(trees: list[frozenset[int]]) -> int:
    """Count squares at any rotation whose four corners are all trees."""

    points = {(row, col) for row, columns in enumerate(trees) for col in columns}
    count = 0
    for row_a, col_a in points:
        for row_b, col_b in points:
            if (row_a, col_a) == (row_b, col_b):
                continue
            # Turn the edge a->b a quarter turn to find the other two corners on one side of it.
            d_row, d_col = col_b - col_a, row_a - row_b
            corner_c = (row_b + d_row, col_b + d_col)
            corner_d = (row_a + d_row, col_a + d_col)
            if corner_c in points and corner_d in points:
                count += 1
    # Each square has four edges, and each edge, taken in the right direction, finds it once.
    return count // 4


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    lines = read_input_lines(YEAR, DAY, variant)
    trees = parse_input(lines)
    print(f"Part 1: {part1(trees)}")
    print(f"Part 2: {part2(trees)}")


if __name__ == "__main__":
    run()
