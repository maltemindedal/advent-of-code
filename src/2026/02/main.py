from __future__ import annotations

from collections import Counter

from utils.io import read_input_lines

YEAR = 2026
DAY = 2

COLORS = "roygbv"


def parse_input(lines: list[str]) -> str:
    """Join the non-empty lines into one program of waypoint colours."""

    program = "".join(line.strip() for line in lines)
    if not program:
        raise ValueError("Expected a program of waypoint colours, got an empty input")
    unknown = sorted(set(program) - set(COLORS))
    if unknown:
        raise ValueError(f"Unknown waypoint colours {unknown}; expected only {COLORS!r}")
    return program


def _distance(position: int, target: int) -> int:
    """Steps from waypoint ``position`` to the next waypoint of colour ``target``."""

    # Same colour means a full lap of 6, so shift the range from 0..5 to 1..6.
    return (target - position - 1) % len(COLORS) + 1


def part1(program: str) -> int:
    """Total distance travelled from a red waypoint, always to the next waypoint of each colour."""

    position = 0
    total = 0
    for color in program:
        target = COLORS.index(color)
        total += _distance(position, target)
        position = target
    return total


def part2(program: str) -> int:
    """Total distance when each move uses the remaining colour that travels furthest."""

    remaining = Counter(COLORS.index(color) for color in program)
    position = 0
    total = 0
    for _ in program:
        target = max((c for c in remaining if remaining[c]), key=lambda c: _distance(position, c))
        remaining[target] -= 1
        total += _distance(position, target)
        position = target
    return total


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    lines = read_input_lines(YEAR, DAY, variant)
    program = parse_input(lines)
    print(f"Part 1: {part1(program)}")
    print(f"Part 2: {part2(program)}")


if __name__ == "__main__":
    run()
