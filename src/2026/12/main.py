from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from heapq import heapify, heappop, heappush

from utils.io import read_input_lines

YEAR = 2026
DAY = 12

Grid = tuple[str, ...]
Point = tuple[int, int]
Graph = dict[Point, dict[Point, int]]


@dataclass(frozen=True)
class Room:
    recursive: Grid
    mundane: Grid


def parse_input(lines: list[str]) -> dict[str, Room]:
    blocks = re.split(r"\n\s*\n", "\n".join(lines).strip())
    if len(blocks) % 3:
        raise ValueError("Expected a room header and two diagrams per room")

    rooms: dict[str, Room] = {}
    for i in range(0, len(blocks), 3):
        header, template, floor = blocks[i : i + 3]
        match = re.fullmatch(r'Room "(\S)":', header)
        if not match:
            raise ValueError(f"Invalid room header: {header}")
        name = match[1]
        if name in rooms:
            raise ValueError(f"Duplicate room {name}")

        rooms[name] = Room(tuple(template.splitlines()), tuple(floor.splitlines()))
    _validate_rooms(rooms)
    return rooms


def _validate_rooms(rooms: dict[str, Room]) -> None:
    if "T" not in rooms:
        raise ValueError("Missing starting room T")
    start = rooms["T"]
    for name, room in rooms.items():
        if len(name) != 1 or name.isspace():
            raise ValueError(f"Invalid room name: {name!r}")
        for grid in (room.recursive, room.mundane):
            if not grid or any(len(row) != len(grid) for row in grid):
                raise ValueError(f"Expected square diagrams for room {name}")
        tiles = room.mundane
        if set("".join(tiles)) - {"#", "."}:
            raise ValueError(f"Invalid floor tile in room {name}")
        walls = (tiles[0], tiles[-1], *("".join(row[x] for row in tiles) for x in (0, -1)))
        if any(wall.count(".") != 1 for wall in walls):
            raise ValueError(f"Expected one opening per wall in room {name}")
        if len(room.recursive) != len(start.recursive) or len(room.mundane) != len(start.mundane):
            raise ValueError(f"Inconsistent diagram sizes in room {name}")
        unknown = set("".join(room.recursive)) - rooms.keys()
        if unknown:
            raise ValueError(f"Unknown room names in {name}: {sorted(unknown)}")


def _distances(graph: Graph, starts: Iterable[Point]) -> Iterator[tuple[Point, int]]:
    """Yield each reachable point in order of distance from its nearest start."""

    best = dict.fromkeys(starts, 0)
    queue = [(0, start) for start in best]
    heapify(queue)
    while queue:
        distance, point = heappop(queue)
        if distance != best[point]:
            continue
        yield point, distance
        for other, cost in graph[point].items():
            candidate = distance + cost
            if other not in best or candidate < best[other]:
                best[other] = candidate
                heappush(queue, (candidate, other))


def _boundary_distances(graph: Graph, size: int) -> Graph:
    """Replace the interior by shortest paths between distinct boundary cells."""

    edges = {0, size - 1}
    boundary = {(x, y) for x, y in graph if x in edges or y in edges}
    result: Graph = {}
    for start in boundary:
        paths = {
            point: distance
            for point, distance in _distances(graph, [start])
            if point != start and point in boundary
        }

        # A dead end cannot help a crossing. Keep corners because they can
        # connect two neighbours even without a path through the interior.
        if paths or (start[0] in edges and start[1] in edges):
            result[start] = paths
    return result


def _join(grid: Grid, tiles: dict[str, Graph], width: int) -> Graph:
    """Join adjacent tiles at matching openings, paying one step per crossing."""

    graph: Graph = {}
    for row, line in enumerate(grid):
        for col, name in enumerate(line):
            dx, dy = col * width, row * width
            for (x, y), paths in tiles[name].items():
                point = dx + x, dy + y
                graph[point] = {(dx + u, dy + v): cost for (u, v), cost in paths.items()}
                # Only the tiles above and to the left have already been placed.
                if x == 0 and (left := (dx - 1, dy + y)) in graph:
                    graph[point][left] = graph[left][point] = 1
                if y == 0 and (above := (dx + x, dy - 1)) in graph:
                    graph[point][above] = graph[above][point] = 1
    return graph


def _assemble(grid: Grid, tiles: dict[str, Graph], width: int) -> Graph:
    return _boundary_distances(_join(grid, tiles, width), width * len(grid))


def part1(rooms: dict[str, Room], expansions: int = 8) -> int:
    if expansions < 0:
        raise ValueError("Expected a non-negative expansion count")

    _validate_rooms(rooms)
    # Track which names actually occur at each depth, starting with T's template.
    start = rooms["T"]
    width = len(start.mundane)
    total_width = width * len(start.recursive)
    levels = [set("".join(start.recursive))]
    for _ in range(expansions):
        total_width *= len(start.recursive)
        levels.append({c for name in levels[-1] for row in rooms[name].recursive for c in row})

    right = total_width - 1
    if width == 1:
        return right

    cells: dict[str, Graph] = {"#": {}, ".": {(0, 0): {}}}
    tiles = {name: _assemble(rooms[name].mundane, cells, 1) for name in levels.pop()}

    # Each column of rooms must be crossed from left to right. When all doors
    # align at the same height, exiting in a different row costs at least
    # width extra vertical steps. Returning through the same door is a loop.
    # A row of minimum-cost crossings in every bottom template at the same
    # height therefore attains the lower bound across the entire workshop.
    templates = levels[-1] if levels else {"T"}
    for y in range(width):
        costs = {
            name: tile[0, y][width - 1, y]
            for name, tile in tiles.items()
            if (width - 1, y) in tile.get((0, y), {})
        }
        if not costs:
            continue
        best = min(costs.values())
        # A straight row attains the horizontal distance alone, even if other rooms
        # are blocked or have misaligned doors. Bent rows need the bound above.
        if best > width - 1 and (len(costs) != len(tiles) or best > 2 * width - 1):
            continue
        if any(
            all(costs.get(c) == best for name in templates for c in rooms[name].recursive[i])
            for i in range(len(start.recursive))
        ):
            return (best + 1) * (total_width // width) - 1

    for names in reversed(levels):
        tiles = {name: _assemble(rooms[name].recursive, tiles, width) for name in names}
        width *= len(start.recursive)

    # The final workshop is never reused. Search once from every left entrance.
    workshop = _join(start.recursive, tiles, width)
    entrances = (point for point in workshop if point[0] == 0)
    for (x, _), distance in _distances(workshop, entrances):
        if x == right:
            return distance
    raise ValueError("No path crosses the workshop")


def part2(rooms: dict[str, Room], expansions: int = 8) -> int:
    return part1(rooms, expansions)


def run(variant: str | None = None) -> None:
    rooms = parse_input(read_input_lines(YEAR, DAY, variant))
    print(f"Solution: {part1(rooms)}")


if __name__ == "__main__":
    run()
