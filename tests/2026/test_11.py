from __future__ import annotations

import random
from collections import Counter
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day11Module(Protocol):
    def Instruction(
        self, operation: str, operand: int, condition: tuple[str, int] | None
    ) -> object: ...

    def parse_input(self, lines: list[str]) -> list[object]: ...

    def part1(self, instructions: list[object], item: int = 2026) -> int: ...

    def part2(self, instructions: list[object], target: int = 2026) -> int: ...


day11 = cast(Day11Module, load_day(2026, 11))


def test_sample_parts() -> None:
    instructions = day11.parse_input(read_input_lines(2026, 11, variant="sample"))
    assert day11.part1(instructions) == 3545
    assert day11.part2(instructions) == 40


def test_negative_location_and_skipped_instruction_reach_the_same_item() -> None:
    instructions = day11.parse_input(["acc = 0 - acc if acc < 0"])
    assert day11.part2(instructions, target=5) == 2
    assert day11.part2(instructions, target=0) == 1
    assert day11.part2(instructions, target=-5) == 0


def test_every_fold_doubles_the_count() -> None:
    instructions = day11.parse_input(
        [f"acc = acc + -{2**power} if acc > {2**power - 1}" for power in reversed(range(60))]
    )
    assert day11.part2(instructions, target=0) == 2**60


def test_part2_matches_exhaustive_search() -> None:
    rng = random.Random(20250928)
    for _ in range(100):
        lines: list[str] = []
        for _ in range(8):
            operand = rng.randint(-5, 5)
            operation = rng.choice([f"acc + {operand}", f"{operand} - acc"])
            threshold = rng.randint(-5, 5)
            condition = rng.choice(["", f" if acc < {threshold}", f" if acc > {threshold}"])
            lines.append(f"acc = {operation}{condition}")
        instructions = day11.parse_input(lines)
        target = rng.randint(-5, 5)
        # Each of eight steps can change the absolute value by at most five.
        expected = sum(day11.part1(instructions, start) == target for start in range(-45, 46))
        assert day11.part2(instructions, target) == expected


def test_all_targets_match_direct_execution_near_thresholds() -> None:
    rng = random.Random(20250928)
    for _ in range(80):
        lines: list[str] = []
        for _ in range(6):
            operand = rng.randint(-3, 3)
            operation = rng.choice([f"acc + {operand}", f"{operand} - acc"])
            comparison = rng.choice(["<", ">"])
            lines.append(f"acc = {operation} if acc {comparison} {rng.randint(-3, 3)}")
        program = day11.parse_input(lines)
        # Reaching [-6, 6] requires a start within 6 + 6 * 3 of zero.
        expected = Counter(day11.part1(program, start) for start in range(-24, 25))
        for target in range(-6, 7):
            assert day11.part2(program, target) == expected[target], (lines, target)


def test_unique_suffix_preserves_an_earlier_fold() -> None:
    program = day11.parse_input(
        ["acc = 0 - acc if acc < 0", "acc = acc + 2", "acc = 14 - acc if acc > 6"]
    )
    # Both -5 and 5 reach 7. The final reflection fixes 7, so it only counts once.
    assert day11.part2(program, target=7) == 2


def test_conditions_use_the_current_accumulator() -> None:
    instructions = day11.parse_input(
        ["acc = acc + -3", "acc = -10 - acc if acc < 0", "acc = acc + 5 if acc > -10"]
    )
    assert day11.part1(instructions, item=1) == -3


def test_equality_skips_both_operations() -> None:
    instructions = day11.parse_input(
        ["acc = acc + 10 if acc < 100", "acc = acc + 10 if acc < 100", "acc = 0 - acc if acc > 100"]
    )
    assert day11.part1(instructions, item=90) == 100


@pytest.mark.parametrize(
    "line",
    [
        "acc = acc - 5",
        "acc = 42 + acc",
        "acc = acc + 3 if acc <= 2",
        "acc = 2 - acc if acc > 0 if acc < 9",
    ],
)
def test_invalid_instruction(line: str) -> None:
    with pytest.raises(ValueError, match="Invalid accumulator instruction"):
        day11.parse_input([line])


def test_direct_instruction_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="operation"):
        day11.Instruction("multiply", 3, None)


@pytest.mark.parametrize("comparison", ["=", "<=", ">=", ""])
def test_direct_instruction_rejects_unknown_comparison(comparison: str) -> None:
    with pytest.raises(ValueError, match="comparison"):
        day11.Instruction("add", 3, (comparison, 2))


def test_empty_program() -> None:
    with pytest.raises(ValueError, match="empty input"):
        day11.parse_input(["", " "])
