from __future__ import annotations

import re
from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass

from utils.io import read_input_lines
from utils.z3_helpers import (
    SAT,
    UNSAT,
    ArithExpr,
    add_constraints,
    check_solver,
    eval_int,
    int_var,
    make_optimizer,
    minimize_expr,
    sum_expr,
)

YEAR = 2025
DAY = 10
INF = 10**18

_MACHINE_RE = re.compile(r"\[([.#]+)\]\s*((?:\([^()]*\)\s*)+)(?:\{([^{}]*)\})?")
_BUTTON_RE = re.compile(r"\(([^()]*)\)")


@dataclass(frozen=True)
class Machine:
    lights_mask: int
    button_masks: list[int]
    button_indices: list[list[int]]
    joltage_targets: list[int]


def _parse_numbers(values: str) -> list[int]:
    if not values.strip():
        return []
    parts = [part.strip() for part in values.split(",")]
    if not all(part.isdecimal() for part in parts):
        raise ValueError(f"Expected comma-separated nonnegative integers, got {values!r}")
    return [int(part) for part in parts]


def parse_input(lines: Iterable[str]) -> list[Machine]:
    """Parse machine definitions from the input lines.

    Each line contains an indicator diagram in ``[]``, one or more button
    definitions in ``()``, and optional joltage targets in ``{}``.
    """

    machines: list[Machine] = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        match = _MACHINE_RE.fullmatch(line)
        if not match:
            raise ValueError(f"Invalid machine definition: {line!r}")
        diagram, wiring, target_text = match.groups()
        target_mask = sum(1 << i for i, light in enumerate(diagram) if light == "#")
        targets = _parse_numbers(target_text or "")
        width = max(len(diagram), len(targets))

        button_masks: list[int] = []
        button_indices: list[list[int]] = []
        for button in _BUTTON_RE.findall(wiring):
            indices = _parse_numbers(button)
            if len(set(indices)) != len(indices):
                raise ValueError("Indicator indices within a single button must be unique")
            # A button may address a counter beyond the displayed lights.
            if any(i >= width for i in indices):
                raise ValueError("Button index exceeds number of counters and lights")
            button_masks.append(sum(1 << i for i in indices))
            button_indices.append(indices)

        machines.append(Machine(target_mask, button_masks, button_indices, targets))

    return machines


def _min_presses(target_mask: int, buttons: list[int]) -> int:
    """Find the shortest sequence of presses by visiting each light pattern once."""

    if target_mask == 0:
        return 0
    if not buttons:
        raise ValueError("No buttons available to toggle lights")

    toggles = set(buttons) - {0}
    seen = {0}
    queue = deque([(0, 0)])
    while queue:
        pattern, presses = queue.popleft()
        for toggle in toggles:
            after = pattern ^ toggle
            if after == target_mask:
                return presses + 1
            if after not in seen:
                seen.add(after)
                queue.append((after, presses + 1))

    raise ValueError("Target configuration is unreachable with the available buttons")


def _compress_vectors(vectors: list[list[int]]) -> list[tuple[int, ...]]:
    """Remove duplicate button vectors; order by descending coverage size."""

    unique: dict[tuple[int, ...], None] = {}
    for vec in vectors:
        t = tuple(vec)
        unique[t] = None
    return sorted(unique.keys(), key=sum, reverse=True)


def _min_presses_counters(targets: list[int], buttons: list[list[int]]) -> int:
    """Return minimal presses to reach exact joltage targets via ILP (z3)."""

    if not targets:
        return 0

    m = len(targets)

    vectors: list[list[int]] = []
    for idxs in buttons:
        vec = [0] * m
        for idx in idxs:
            if idx >= m:
                raise ValueError("Button index exceeds number of counters")
            vec[idx] = 1
        if any(vec):
            vectors.append(vec)

    if not vectors:
        raise ValueError("No buttons affect any counters")

    compressed_vectors = _compress_vectors(vectors)

    solver = make_optimizer()
    vars_: list[ArithExpr] = [int_var(f"x{j}") for j in range(len(compressed_vectors))]
    for v in vars_:
        add_constraints(solver, v >= 0)

    for i in range(m):
        contrib: list[ArithExpr] = [vars_[j] for j, vec in enumerate(compressed_vectors) if vec[i]]
        if not contrib and targets[i] != 0:
            return INF
        add_constraints(solver, sum_expr(contrib) == targets[i])

    minimize_expr(solver, sum_expr(vars_))
    result = check_solver(solver)
    if result == UNSAT:
        return INF
    if result != SAT:
        raise ValueError("The solver was inconclusive about the joltage targets")
    model = solver.model()
    total = 0
    for v in vars_:
        total += eval_int(model, v)
    return total


def part1(machines: list[Machine]) -> int:
    """Sum the fewest button presses required for every machine."""

    return sum(_min_presses(machine.lights_mask, machine.button_masks) for machine in machines)


def part2(machines: list[Machine]) -> int:
    """Fewest presses to satisfy all joltage requirements."""

    return sum(_min_presses_counters(m.joltage_targets, m.button_indices) for m in machines)


def run(variant: str | None = None) -> None:
    lines = read_input_lines(YEAR, DAY, variant)
    machines = parse_input(lines)
    print(f"Part 1: {part1(machines)}")
    print(f"Part 2: {part2(machines)}")


if __name__ == "__main__":
    run()
