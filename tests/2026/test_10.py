from __future__ import annotations

import random
from collections import deque
from itertools import product
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class RegionLike(Protocol):
    @property
    def robots(self) -> tuple[tuple[int, int], ...]: ...

    @property
    def shelters(self) -> tuple[tuple[int, int], ...]: ...


class Day10Module(Protocol):
    def Region(
        self,
        rows: tuple[str, ...],
        robots: tuple[tuple[int, int], ...],
        shelters: tuple[tuple[int, int], ...],
    ) -> RegionLike: ...

    def parse_input(self, lines: list[str]) -> list[RegionLike]: ...

    def fewest_instructions(self, region: RegionLike) -> int: ...

    def part1(self, regions: list[RegionLike]) -> int: ...

    def fewest_broadcasts(self, region: RegionLike) -> int: ...

    def part2(self, regions: list[RegionLike]) -> int: ...


day10 = cast(Day10Module, load_day(2026, 10))


def test_sample_parts() -> None:
    regions = day10.parse_input(read_input_lines(2026, 10, variant="sample"))
    assert [day10.fewest_instructions(region) for region in regions] == [28, 36, 48]
    assert day10.part1(regions) == 48384
    assert [day10.fewest_broadcasts(region) for region in regions] == [21, 16, 34]
    assert day10.part2(regions) == 11424


def _naive_fewest(rows: list[str]) -> int | None:
    # Breadth-first search over where every robot is, one robot moving one step at a time.
    cells = {(r, c) for r, line in enumerate(rows) for c, tile in enumerate(line) if tile != "#"}
    shelters = {(r, c) for r, c in cells if rows[r][c] == "S"}
    start = frozenset((r, c) for r, c in cells if rows[r][c] == "@")
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        robots, moves = queue.popleft()
        if robots <= shelters:
            return moves
        for robot in robots:
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                step = (robot[0] + dr, robot[1] + dc)
                if step in cells and step not in robots:
                    state = robots - {robot} | {step}
                    if state not in seen:
                        seen.add(state)
                        queue.append((state, moves + 1))
    return None


def test_random_regions_match_naive_search() -> None:
    rng = random.Random(20250928)
    checked = blocked = 0
    for _ in range(300):
        height, width = rng.randint(1, 4), rng.randint(2, 6)
        tiles = [["#" if rng.random() < 0.25 else "." for _ in range(width)] for _ in range(height)]
        open_cells = [(r, c) for r in range(height) for c in range(width) if tiles[r][c] == "."]
        if len(open_cells) < 2:
            continue
        robots = rng.randint(1, min(3, len(open_cells) // 2))
        shelters = rng.randint(robots, min(robots + 1, len(open_cells) - robots))
        chosen = rng.sample(open_cells, robots + shelters)
        for r, c in chosen[:robots]:
            tiles[r][c] = "@"
        for r, c in chosen[robots:]:
            tiles[r][c] = "S"
        rows = ["".join(row) for row in tiles]
        expected = _naive_fewest(rows)
        (region,) = day10.parse_input(rows)
        if expected is None:
            blocked += 1
            with pytest.raises(ValueError, match="cannot all reach"):
                day10.fewest_instructions(region)
        else:
            checked += 1
            assert day10.fewest_instructions(region) == expected, rows
    assert checked >= 100
    assert blocked >= 20


def test_too_few_shelters_cannot_enter_assignment(monkeypatch: pytest.MonkeyPatch) -> None:
    # Without a free column, the matching loop would never finish.
    def unexpected_assignment(_costs: object) -> None:
        pytest.fail("More robots than shelters cannot be matched")

    monkeypatch.setattr(day10, "_assignment_cost", unexpected_assignment)
    for region in (
        day10.Region(("@",), ((0, 0),), ()),
        day10.Region(("@@S",), ((0, 0), (0, 1)), ((0, 2),)),
    ):
        with pytest.raises(ValueError, match="shelter"):
            day10.fewest_instructions(region)


def test_robots_swap_goals_in_a_corridor() -> None:
    # The second robot stands in the way of the first, but sending it on to the far shelter costs
    # the same 7 steps as any order that lets the first robot pass. The total also exceeds the
    # number of cells, so it cannot be mistaken for an unreachable shelter.
    (region,) = day10.parse_input(["@@.S.S"])
    assert day10.fewest_instructions(region) == 7


def test_part1_multiplies_the_regions() -> None:
    assert day10.part1(day10.parse_input(["#@S#", "", "", "#S.@#"])) == 2


_INSTRUCTIONS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def _naive_broadcasts(rows: list[str]) -> int | None:
    # Breadth-first search over where every robot is, all robots taking each instruction.
    cells = {(r, c) for r, line in enumerate(rows) for c, tile in enumerate(line) if tile != "#"}
    shelters = {(r, c) for r, c in cells if rows[r][c] == "S"}
    start = tuple((r, c) for r, c in sorted(cells) if rows[r][c] == "@")
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        robots, sent = queue.popleft()
        if all(robot in shelters for robot in robots):
            return sent
        for dr, dc in _INSTRUCTIONS.values():
            state = tuple(
                (r + dr, c + dc) if (r + dr, c + dc) in cells else (r, c) for r, c in robots
            )
            if state not in seen:
                seen.add(state)
                queue.append((state, sent + 1))
    return None


def _random_compartment(rng: random.Random, height: int, width: int) -> list[str]:
    # A walled box holding one robot and a shelter, with random crystals; one box in 20 may cut
    # the robot off from its shelter.
    while True:
        inner = [["#" if rng.random() < 0.3 else "." for _ in range(width)] for _ in range(height)]
        (r1, c1), (r2, c2) = rng.sample([(r, c) for r in range(height) for c in range(width)], 2)
        inner[r1][c1], inner[r2][c2] = "@", "S"
        box = ["#" * (width + 2), *("#" + "".join(row) + "#" for row in inner), "#" * (width + 2)]
        if rng.random() < 0.05 or _naive_fewest(box) is not None:
            return box


def test_random_broadcast_regions_match_naive_search() -> None:
    rng = random.Random(20250928)
    solved = blocked = grouped = 0
    for _ in range(1000):
        height, width = rng.randint(2, 3), rng.randint(2, 3)
        boxes = [_random_compartment(rng, height, width) for _ in range(rng.randint(1, 5))]
        rows = ["".join(box[row] for box in boxes) for row in range(height + 2)]
        expected = _naive_broadcasts(rows)
        (region,) = day10.parse_input(rows)
        if expected is None:
            blocked += 1
            with pytest.raises(ValueError, match="No sequence of broadcast"):
                day10.fewest_broadcasts(region)
        else:
            solved += 1
            grouped += len(boxes) > 3
            assert day10.fewest_broadcasts(region) == expected, rows
    assert solved >= 50
    assert grouped >= 20
    assert blocked >= 20


def test_grouped_broadcasts_match_naive_search_on_short_corridors() -> None:
    # Include two possible shelters in one compartment and conflicting goals in others.
    for rooms in product(("@S", "S@", "@.S", "S.@", "S@S"), repeat=4):
        rows: list[str] = ["#".join(rooms)]
        expected = _naive_broadcasts(rows)
        (region,) = day10.parse_input(rows)
        if expected is None:
            with pytest.raises(ValueError, match="No sequence of broadcast"):
                day10.fewest_broadcasts(region)
        else:
            assert day10.fewest_broadcasts(region) == expected, rooms


@pytest.mark.parametrize(("line", "expected_groups"), [("@#S#@S#@S#@S", 0), ("@S#S@#@S#@S#@S", 1)])
def test_broadcast_stops_at_first_impossible_group(
    line: str, expected_groups: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = 0

    def impossible_group(_compartments: object) -> dict[tuple[int, ...], int]:
        nonlocal calls
        calls += 1
        return {}

    monkeypatch.setattr(day10, "_instructions_left", impossible_group)
    (region,) = day10.parse_input([line])
    with pytest.raises(ValueError, match="No sequence of broadcast"):
        day10.fewest_broadcasts(region)
    assert calls == expected_groups


def test_broadcast_rejects_robots_sharing_a_compartment() -> None:
    (region,) = day10.parse_input(["#@.@#", "#S.S#"])
    with pytest.raises(ValueError, match="share a compartment"):
        day10.fewest_broadcasts(region)


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        ([], "empty input"),
        (["", "  "], "empty input"),
        (["#@x#"], r"Region 1 row 1 has unknown tiles \['x'\]"),
        (["@S", "", "@@S"], "Region 2 has 2 robots and 1 shelter"),
    ],
)
def test_rejects_malformed_input(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day10.parse_input(lines)
