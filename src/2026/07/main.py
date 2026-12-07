from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from utils.io import read_input_lines

YEAR = 2026
DAY = 7

Point = tuple[int, int]
Exact = tuple[Fraction, Fraction]
# A linear equation over location names, shared by both axes, with one right-hand side per axis.
Equation = tuple[dict[str, Fraction], Exact]

_AT = re.compile(r"([A-Z]+) is at (-?\d+),(-?\d+)")
_OFFSET = re.compile(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)")
_BETWEEN = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")


@dataclass(frozen=True)
class Instruction:
    """One way to find `name`: at `point`, `point` away from one source, or halfway between two."""

    kind: Literal["at", "offset", "between"]
    name: str
    sources: tuple[str, ...] = ()
    point: Point = (0, 0)

    def equation(self) -> Equation:
        """Return the instruction as coefficients on locations equal to `point`, on each axis."""

        coefficients: dict[str, Fraction] = {
            self.name: Fraction(2 if self.kind == "between" else 1)
        }
        for source in self.sources:
            coefficients[source] = coefficients.get(source, Fraction(0)) - 1
        return coefficients, (Fraction(self.point[0]), Fraction(self.point[1]))


def _parse_line(line: str) -> Instruction:
    if match := _AT.fullmatch(line):
        return Instruction("at", match[1], point=(int(match[2]), int(match[3])))
    if match := _OFFSET.fullmatch(line):
        instruction = Instruction("offset", match[1], (match[4],), (int(match[2]), int(match[3])))
    elif match := _BETWEEN.fullmatch(line):
        instruction = Instruction("between", match[1], (match[2], match[3]))
    else:
        raise ValueError(
            "Expected '<name> is at <x>,<y>', '<name> is <+dx>,<+dy> from <name>' "
            f"or '<name> is between <name> and <name>', got {line!r}"
        )
    if instruction.name in instruction.sources:
        raise ValueError(f"{instruction.name} is described from itself: {line!r}")
    return instruction


def parse_input(lines: list[str]) -> list[Instruction]:
    """Return the location instructions in input order."""

    instructions = [_parse_line(line.strip()) for line in lines if line.strip()]
    if not instructions:
        raise ValueError("Expected location instructions, got an empty input")
    return instructions


def solve(instructions: list[Instruction]) -> dict[str, Exact]:
    """Return every location the instructions pin down, exactly, by Gauss-Jordan elimination.

    Each instruction is one linear equation, the same on both axes, so one elimination serves
    x and y. This also finds locations no chain of instructions reaches from a given one, such
    as an unknown described the same way as a known location. Instructions that contradict each
    other raise `ValueError`.
    """

    # Each pivot's equation has coefficient 1 on its pivot and none on any other pivot.
    pivots: dict[str, Equation] = {}
    for instruction in instructions:
        row, (x, y) = instruction.equation()
        for name in [name for name in row if name in pivots]:
            factor = row.pop(name)
            pivot_row, (pivot_x, pivot_y) = pivots[name]
            for other, coefficient in pivot_row.items():
                if other != name:
                    row[other] = row.get(other, Fraction(0)) - factor * coefficient
            x, y = x - factor * pivot_x, y - factor * pivot_y
        row = {name: coefficient for name, coefficient in row.items() if coefficient}
        if not row:
            if x or y:
                raise ValueError(f"An instruction for {instruction.name} contradicts the others")
            continue

        pivot = instruction.name if instruction.name in row else next(iter(row))
        scale = row[pivot]
        row = {name: coefficient / scale for name, coefficient in row.items()}
        x, y = x / scale, y / scale
        for name, (other_row, (other_x, other_y)) in pivots.items():
            factor = other_row.pop(pivot, Fraction(0))
            if factor:
                for other, coefficient in row.items():
                    if other != pivot:
                        updated = other_row.get(other, Fraction(0)) - factor * coefficient
                        if updated:
                            other_row[other] = updated
                        else:
                            other_row.pop(other, None)
                pivots[name] = (other_row, (other_x - factor * x, other_y - factor * y))
        pivots[pivot] = (row, (x, y))
    return {name: point for name, (row, point) in pivots.items() if len(row) == 1}


def _coordinates(instructions: list[Instruction], target: str) -> str:
    located = solve(instructions)
    if target not in located:
        raise ValueError(f"The instructions do not pin down {target}")
    x, y = located[target]
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"{target} is at {x},{y}, which is not a whole coordinate")
    return f"{x},{y}"


def part1(instructions: list[Instruction], target: str = "SHOVEL") -> str:
    """Return the `x,y` coordinates of `target`."""

    return _coordinates(instructions, target)


def part2(instructions: list[Instruction], target: str = "X") -> str:
    """Return the `x,y` coordinates of `target`, the giant X the barrel is buried under."""

    return _coordinates(instructions, target)


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    lines = read_input_lines(YEAR, DAY, variant)
    instructions = parse_input(lines)
    print(f"Part 1: {part1(instructions)}")
    # The example names no X, so on the sample part 2 locates the SHOVEL again.
    if variant == "sample":
        print(f"Part 2: {part2(instructions, 'SHOVEL')}")
    else:
        print(f"Part 2: {part2(instructions)}")


if __name__ == "__main__":
    run()
