from __future__ import annotations

import random
from fractions import Fraction
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines

Point = tuple[int, int]
Exact = tuple[Fraction, Fraction]


class Instruction(Protocol):
    kind: str
    name: str
    sources: tuple[str, ...]
    point: Point


class Day07Module(Protocol):
    def parse_input(self, lines: list[str]) -> list[Instruction]: ...

    def solve(self, instructions: list[Instruction]) -> dict[str, Exact]: ...

    def part1(self, instructions: list[Instruction], target: str = ...) -> str: ...

    def part2(self, instructions: list[Instruction], target: str = ...) -> str: ...


day07 = cast(Day07Module, load_day(2026, 7))


def _naive_locate(instructions: list[Instruction]) -> dict[str, Exact]:
    # Sweeps every instruction forward until a sweep places nothing new.
    known: dict[str, Exact] = {}
    changed = True
    while changed:
        changed = False
        for instruction in instructions:
            if instruction.name in known or any(s not in known for s in instruction.sources):
                continue
            x, y = map(Fraction, instruction.point)
            if instruction.kind == "offset":
                x, y = x + known[instruction.sources[0]][0], y + known[instruction.sources[0]][1]
            elif instruction.kind == "between":
                (ax, ay), (bx, by) = (known[source] for source in instruction.sources)
                x, y = (ax + bx) / 2, (ay + by) / 2
            known[instruction.name] = x, y
            changed = True
    return known


def _name(index: int) -> str:
    letters = ""
    index += 1
    while index:
        index, digit = divmod(index - 1, 26)
        letters = chr(ord("A") + digit) + letters
    return letters


def _instructions(rng: random.Random) -> tuple[list[str], dict[str, Point], set[str]]:
    # Builds locations in order, each from earlier ones, then adds consistent second descriptions
    # (which form cycles), hidden locations only reachable through a twin described the same way
    # from them, and descriptions that pin nothing down. Returns the lines, every location they
    # determine, and the hidden ones.
    truth: dict[str, Point] = {}
    lines: list[str] = []
    for index in range(rng.randint(5, 60)):
        name = _name(index)
        placed = list(truth)
        first, second = rng.choice(placed or [""]), rng.choice(placed or [""])
        (ax, ay), (bx, by) = truth.get(first, (0, 0)), truth.get(second, (0, 0))
        if len(placed) >= 2 and (ax + bx) % 2 == 0 and (ay + by) % 2 == 0 and rng.random() < 0.5:
            truth[name] = (ax + bx) // 2, (ay + by) // 2
            lines.append(f"{name} is between {first} and {second}")
        elif placed and rng.random() < 0.7:
            dx, dy = rng.randint(-500, 500), rng.randint(-500, 500)
            truth[name] = ax + dx, ay + dy
            lines.append(f"{name} is {dx:+},{dy:+} from {first}")
        else:
            truth[name] = rng.randint(-20000, 20000), rng.randint(-20000, 20000)
            lines.append(f"{name} is at {truth[name][0]},{truth[name][1]}")
    names = list(truth)
    for _ in range(rng.randint(0, len(names))):
        name, other = rng.sample(names, 2)
        (x, y), (other_x, other_y) = truth[name], truth[other]
        lines.append(f"{name} is {x - other_x:+},{y - other_y:+} from {other}")
    hidden: set[str] = set()
    for index in range(rng.randint(0, 5)):
        # TWIN is described exactly as a known location is, from a HIDDEN one nobody gives.
        known = rng.choice(names)
        dx, dy = rng.randint(-500, 500), rng.randint(-500, 500)
        hide, twin = f"HIDDEN{_name(index)}", f"TWIN{_name(index)}"
        truth[hide] = truth[known][0] - dx, truth[known][1] - dy
        truth[twin] = truth[known]
        lines += [f"{name} is {dx:+},{dy:+} from {hide}" for name in (known, twin)]
        hidden |= {hide, twin}
    for index in range(rng.randint(0, 10)):
        # Two unknowns behind one midpoint leave both free.
        lost = f"LOST{_name(index)}"
        lines.append(f"{rng.choice(names)} is between {lost} and MISSING{_name(index)}")
        lines.append(f"FAR{_name(index)} is +1,-1 from {lost}")
    rng.shuffle(lines)
    return lines, truth, hidden


def test_sample_parts() -> None:
    instructions = day07.parse_input(read_input_lines(2026, 7, variant="sample"))
    assert day07.part1(instructions) == "10185,13797"
    # The example names no X.
    with pytest.raises(ValueError, match="do not pin down X"):
        day07.part2(instructions)


def test_sample_walkthrough() -> None:
    located = day07.solve(day07.parse_input(read_input_lines(2026, 7, variant="sample")))
    # G and H are only described from each other, so neither is pinned down.
    assert located == {
        "A": (10606, 13707),
        "B": (10623, 13546),
        "C": (10410, 13777),
        "D": (10501, 13717),
        "E": (10379, 13888),
        "F": (9960, 13817),
        "SHOVEL": (10185, 13797),
    }


def test_twins_pin_down_x() -> None:
    # D and M are described the same way from W, so D is M; S is halfway between P and Q and
    # between Q and B, so P is B. Following instructions forward never reaches X.
    lines = [
        "R is +5,-3 from X",
        "R is between D and P",
        "D is +2,+2 from W",
        "M is +2,+2 from W",
        "M is at 10,20",
        "S is between P and Q",
        "S is between Q and B",
        "B is at 4,6",
    ]
    instructions = day07.parse_input(lines)
    assert "X" not in _naive_locate(instructions)
    assert day07.part2(instructions) == "2,16"
    assert day07.solve(instructions)["R"] == (7, 13)


def test_random_instructions_match_truth_and_extend_naive_sweep() -> None:
    rng = random.Random(20250928)
    hidden_seen = 0
    for _ in range(200):
        lines, truth, hidden = _instructions(rng)
        instructions = day07.parse_input(lines)
        located = day07.solve(instructions)
        assert located == truth
        naive = _naive_locate(instructions)
        assert naive == {name: located[name] for name in naive}
        assert not hidden & set(naive)
        hidden_seen += len(hidden)
    assert hidden_seen > 0


def test_follows_any_description_that_resolves() -> None:
    # X's first description hangs off a location nobody gives; its second one resolves.
    lines = [
        "X is between Y and NOWHERE",
        "Y is at 4,6",
        "X is -2,-2 from Y",
        "SHOVEL is +1,+1 from X",
    ]
    assert day07.part1(day07.parse_input(lines)) == "3,5"
    assert day07.part2(day07.parse_input(lines)) == "2,4"


def test_target_must_be_a_whole_coordinate() -> None:
    lines = ["A is +1,+0 from B", "B is -1,+0 from A", "B is at 0,0", "SHOVEL is between A and B"]
    with pytest.raises(ValueError, match="SHOVEL is at 1/2,0, which is not a whole coordinate"):
        day07.part1(day07.parse_input(lines))
    # Other locations may sit between whole coordinates.
    lines[2:] = ["B is at 0,0", "C is between A and B", "SHOVEL is -1,+0 from A"]
    assert day07.part1(day07.parse_input(lines)) == "0,0"


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        (["A is at 1;2"], "Expected '<name> is at"),
        (["a is at 1,2"], "Expected '<name> is at"),
        (["A is 1,2 from B"], "Expected '<name> is at"),
        (["A is +1,+2 from A"], "described from itself"),
        (["A is between B and A"], "described from itself"),
        (["", "  "], "empty input"),
    ],
)
def test_rejects_malformed_input(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day07.parse_input(lines)


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        (["A is at 1,2", "A is at 1,3"], "for A contradicts"),
        (["A is at 0,0", "B is +1,+1 from A", "B is at 2,2"], "for B contradicts"),
        # A cycle with no given location can still contradict itself.
        (["A is +1,+0 from B", "B is +1,+0 from A"], "for B contradicts"),
        (["C is between A and B", "C is +1,+0 from A", "C is +0,+1 from B"], "contradicts"),
    ],
)
def test_rejects_contradictions(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day07.solve(day07.parse_input(lines))


def test_target_not_pinned_down() -> None:
    instructions = day07.parse_input(["SHOVEL is between A and B", "A is at 0,0", "X is at 1,1"])
    with pytest.raises(ValueError, match="do not pin down SHOVEL"):
        day07.part1(instructions)
    assert day07.part2(instructions) == "1,1"
