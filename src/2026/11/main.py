from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from itertools import pairwise
from typing import Literal

from utils.io import read_input_lines

YEAR = 2026
DAY = 11

_INSTRUCTION = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?")


@dataclass(frozen=True)
class Instruction:
    operation: Literal["add", "subtract"]
    operand: int
    condition: tuple[Literal["<", ">"], int] | None

    def __post_init__(self) -> None:
        if self.operation not in ("add", "subtract"):
            raise ValueError(f"Unknown accumulator operation: {self.operation!r}")
        if self.condition is not None:
            comparison, _ = self.condition
            if comparison not in ("<", ">"):
                raise ValueError(f"Unknown accumulator comparison: {comparison!r}")

    def apply(self, acc: int) -> int:
        if self.condition is not None:
            comparison, threshold = self.condition
            if comparison == "<" and acc >= threshold:
                return acc
            if comparison == ">" and acc <= threshold:
                return acc
        if self.operation == "add":
            return acc + self.operand
        return self.operand - acc


def _parse_line(line: str) -> Instruction:
    match = _INSTRUCTION.fullmatch(line)
    if not match:
        raise ValueError(f"Invalid accumulator instruction: {line!r}")
    add, subtract, comparison, threshold = match.groups()
    condition = (comparison, int(threshold)) if comparison in ("<", ">") else None
    if add is not None:
        return Instruction("add", int(add), condition)
    return Instruction("subtract", int(subtract), condition)


def parse_input(lines: list[str]) -> list[Instruction]:
    instructions = [_parse_line(line.strip()) for line in lines if line.strip()]
    if not instructions:
        raise ValueError("Expected instructions, got an empty input")
    return instructions


def part1(instructions: list[Instruction], item: int = 2026) -> int:
    """Run the program with the given initial accumulator."""

    acc = item
    for instruction in instructions:
        acc = instruction.apply(acc)
    return acc


def part2(instructions: list[Instruction], target: int = 2026) -> int:
    """Count the starting locations whose final accumulator equals target."""

    # A step either left the accumulator alone or applied an invertible operation.
    # Check both possibilities against the condition and count fixed points only once.
    for index in reversed(range(len(instructions))):
        step = instructions[index]
        inverse = target - step.operand if step.operation == "add" else step.operand - target
        previous: set[int] = {value for value in (target, inverse) if step.apply(value) == target}
        if not previous:
            return 0
        if len(previous) > 1:
            # Keep the branching step in the prefix. Following every branch backwards
            # could double the number of candidates at each step.
            return _count_by_ranges(instructions[: index + 1], target)
        target = previous.pop()
    return 1


def _count_by_ranges(instructions: list[Instruction], target: int) -> int:
    # Working backwards, each step can increase |acc| by at most |operand|.
    bound = abs(target) + sum(abs(step.operand) for step in instructions)
    # The running sum of changes counts how many locations reach each value.
    # Initially every integer in [-bound, bound] has one location.
    changes = Counter({-bound: 1, bound + 1: -1})
    for step in instructions:
        # Adjacent ranges with equal counts need only be split at the current condition.
        boundaries = {value for value, delta in changes.items() if delta}
        if step.condition is not None:
            comparison, threshold = step.condition
            cut = threshold if comparison == "<" else threshold + 1
            boundaries.add(cut)

        updated: Counter[int] = Counter()
        count = 0
        for start, stop in pairwise(sorted(boundaries)):
            count += changes[start]
            if not count:
                continue
            # The condition is constant on [start, stop). Subtraction reverses
            # the endpoints, and overlapping output ranges add their counts.
            low, high = sorted((step.apply(start), step.apply(stop - 1)))
            updated[low] += count
            updated[high + 1] -= count
        changes = updated
    return sum(delta for value, delta in changes.items() if value <= target)


def run(variant: str | None = None) -> None:
    instructions = parse_input(read_input_lines(YEAR, DAY, variant))
    print(f"Part 1: {part1(instructions)}")
    print(f"Part 2: {part2(instructions)}")


if __name__ == "__main__":
    run()
