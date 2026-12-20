from __future__ import annotations

import random
from collections import deque
from heapq import heappop
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day12Module(Protocol):
    def Room(self, recursive: tuple[str, ...], mundane: tuple[str, ...]) -> object: ...

    def parse_input(self, lines: list[str]) -> dict[str, object]: ...

    def part1(self, rooms: dict[str, object], expansions: int = 8) -> int: ...

    def part2(self, rooms: dict[str, object], expansions: int = 8) -> int: ...


day12 = cast(Day12Module, load_day(2026, 12))


def test_sample_parts() -> None:
    rooms = day12.parse_input(read_input_lines(2026, 12, variant="sample"))
    assert day12.part1(rooms, expansions=0) == 40
    assert day12.part1(rooms, expansions=1) == 222
    assert day12.part1(rooms) == 19472200
    assert day12.part2(rooms) == 19472200


def _expand(grid: list[str], tiles: dict[str, list[str]]) -> list[str]:
    return ["".join(tiles[name][i] for name in row) for row in grid for i in range(len(tiles["T"]))]


def _cross(grid: list[str]) -> int | None:
    size = len(grid)
    queue = deque((0, y, 0) for y, row in enumerate(grid) if row[0] == ".")
    seen: set[tuple[int, int]] = set()
    while queue:
        x, y, steps = queue.popleft()
        if x == size - 1:
            return steps
        if (x, y) in seen:
            continue
        seen.add((x, y))
        for u, v in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= u < size and 0 <= v < size and grid[v][u] == ".":
                queue.append((u, v, steps + 1))
    return None


@pytest.mark.parametrize(
    "floors",
    [
        {"T": ["#.#", "...", "#.#"], "t": ["#.#", ".#.", "#.#"]},
        # Adjacent doors only match when the two rooms have opposite offsets.
        {"T": ["#.##", "...#", "#...", "##.#"], "t": ["##.#", "#...", "...#", "#.##"]},
        {"T": ["#.#", "...", "#.#"], "t": [".##", "###", "##."]},
    ],
)
def test_matches_breadth_first_search_on_small_workshops(floors: dict[str, list[str]]) -> None:
    rng = random.Random(20250928)
    for _ in range(30):
        templates = {name: ["".join(rng.choices("TTt", k=3)) for _ in range(3)] for name in floors}
        lines: list[str] = []
        for name in floors:
            lines.extend([f'Room "{name}":', "", *templates[name], "", *floors[name], ""])
        rooms = day12.parse_input(lines)
        grid = templates["T"]
        for expansions in range(2):
            expected = _cross(_expand(grid, floors))
            if expected is None:
                with pytest.raises(ValueError, match="No path"):
                    day12.part1(rooms, expansions=expansions)
            else:
                assert day12.part1(rooms, expansions=expansions) == expected
            grid = _expand(grid, templates)


@pytest.mark.parametrize(
    ("template", "floor", "message"),
    [
        ((), (".",), "square"),
        (("T",), (), "square"),
        (("TT",), (".",), "square"),
        (("T",), ("?",), "tile"),
        (("T",), ("#",), "opening"),
        (("X",), (".",), "Unknown"),
    ],
)
def test_direct_room_validation(
    template: tuple[str, ...], floor: tuple[str, ...], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        day12.part1({"T": day12.Room(template, floor)}, expansions=0)


def test_direct_workshop_validation() -> None:
    start = day12.Room(("T",), (".",))
    with pytest.raises(ValueError, match="Missing"):
        day12.part1({})
    with pytest.raises(ValueError, match="name"):
        day12.part1({"T": start, "TT": start})
    with pytest.raises(ValueError, match="sizes"):
        day12.part2({"T": start, "X": day12.Room(("TT", "TT"), (".",))})


def test_negative_expansions() -> None:
    rooms = day12.parse_input(read_input_lines(2026, 12, variant="sample"))
    with pytest.raises(ValueError, match="non-negative"):
        day12.part1(rooms, expansions=-1)


_ROOM = 'Room "T":\n\nTTT\nTTT\nTTT\n\n#.#\n...\n#.#'


def test_single_cell_room() -> None:
    rooms = day12.parse_input(['Room "T":', "", "T", "", "."])
    assert day12.part1(rooms) == 0


def test_straight_crossing_at_full_depth() -> None:
    rooms = day12.parse_input([*_ROOM.splitlines()])
    assert day12.part1(rooms) == 3**10 - 1


def test_straight_row_bypasses_blocked_rooms(monkeypatch: pytest.MonkeyPatch) -> None:
    template = ("TTT", "TtT", "TTT")
    rooms = {
        "T": day12.Room(template, ("#.#", "...", "#.#")),
        "t": day12.Room(template, ("#.#", ".#.", "#.#")),
    }

    # Guard the full-depth test against expanding the workshop if the shortcut regresses.
    pops = 0

    def bounded_pop(queue: list[tuple[int, tuple[int, int]]]) -> tuple[int, tuple[int, int]]:
        nonlocal pops
        pops += 1
        if pops > 1000:
            pytest.fail("A straight crossing already attains the minimum possible distance")
        return heappop(queue)

    monkeypatch.setattr(day12, "heappop", bounded_pop)
    assert day12.part1(rooms) == 3**10 - 1


def test_repeated_bent_crossing_at_full_depth() -> None:
    floor = ["##.##", "#...#", "..#..", "#...#", "##.##"]
    lines = ['Room "T":', "", *(["TTTTT"] * 5), "", *floor]
    rooms = day12.parse_input(lines)
    assert day12.part1(rooms) == 7 * 5**9 - 1


def test_cheapest_row_crosses_every_template() -> None:
    template = ["TTTTT", "ttttt", "TTTTT", "ttttt", "TTTTT"]
    straight = ["##.##", "##.##", ".....", "##.##", "##.##"]
    bent = ["##.##", "#...#", "..#..", "#...#", "##.##"]
    lines = ['Room "T":', "", *template, "", *straight, "", 'Room "t":', "", *template, "", *bent]
    assert day12.part1(day12.parse_input(lines)) == 5**10 - 1


def test_unused_room_does_not_expand() -> None:
    lines = read_input_lines(2026, 12, variant="sample")
    lines.extend(
        ["", 'Room "X":', "", *(["XXXXX"] * 5), "", "##.##", "##.##", ".....", "##.##", "##.##"]
    )
    assert day12.part1(day12.parse_input(lines)) == 19472200


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("", "header"),
        (_ROOM.replace('"T"', '"TT"'), "header"),
        (_ROOM.replace("T", "t"), "Missing"),
        (_ROOM + "\n\n" + _ROOM, "Duplicate"),
        (_ROOM.replace("TTT", "TT"), "square"),
        (_ROOM.replace("TTT", "TtT"), "Unknown"),
        (_ROOM.replace("...", ".?."), "tile"),
        (_ROOM.replace("#.#", "###"), "opening"),
        (_ROOM + '\n\nRoom "t":\n\nT\n\n.', "sizes"),
    ],
)
def test_invalid_schematic(text: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day12.parse_input(text.splitlines())
