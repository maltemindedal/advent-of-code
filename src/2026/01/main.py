from __future__ import annotations

from collections import Counter
from math import prod

from utils.io import read_input_lines

YEAR = 2026
DAY = 1


def parse_input(lines: list[str]) -> list[int]:
    """Parse one container ID per non-empty line."""

    ids: list[int] = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if not line.isdigit():
            raise ValueError(f"Expected a non-negative integer ID, got {line!r}")
        ids.append(int(line))
    return ids


def _product_of_ranked(ids: list[int], top: int, *, least: bool) -> int:
    """Multiply the ``top`` most (or least) common IDs, rejecting a tie at the cut."""

    if top < 1:
        raise ValueError(f"top must be positive, got {top}")
    ranked = sorted(Counter(ids).items(), key=lambda item: item[1], reverse=not least)
    if len(ranked) < top:
        raise ValueError(f"Need at least {top} distinct IDs, got {len(ranked)}")
    if len(ranked) > top and ranked[top - 1][1] == ranked[top][1]:
        count = ranked[top][1]
        tied = sorted(i for i, n in ranked if n == count)
        raise ValueError(f"IDs {tied} tie for place {top} with {count} occurrences")
    return prod(i for i, _ in ranked[:top])


def part1(ids: list[int], top: int = 3) -> int:
    """Multiply together the ``top`` most common IDs."""

    return _product_of_ranked(ids, top, least=False)


def part2(ids: list[int], top: int = 3) -> int:
    """Multiply together the ``top`` least common IDs."""

    return _product_of_ranked(ids, top, least=True)


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    lines = read_input_lines(YEAR, DAY, variant)
    ids = parse_input(lines)
    print(f"Part 1: {part1(ids)}")
    print(f"Part 2: {part2(ids)}")


if __name__ == "__main__":
    run()
