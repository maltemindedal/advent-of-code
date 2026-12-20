from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass
from itertools import combinations, product
from math import prod

from utils.io import read_input_lines

YEAR = 2026
DAY = 10

CRYSTAL = "#"
PATH = "."
ROBOT = "@"
SHELTER = "S"

_STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))
# Part 2 estimates the instructions left from every group of this many robots, solved exactly.
_GROUP_SIZE = 3


@dataclass(frozen=True)
class Region:
    """One region's map: its rows, robot positions and shelter positions as (row, column)."""

    rows: tuple[str, ...]
    robots: tuple[tuple[int, int], ...]
    shelters: tuple[tuple[int, int], ...]


def parse_input(lines: list[str]) -> list[Region]:
    """Return the regions, which blank lines separate."""

    blocks: list[list[str]] = [[]]
    for line in lines:
        if line.strip():
            blocks[-1].append(line.strip())
        elif blocks[-1]:
            blocks.append([])
    regions = [_parse_region(block, number) for number, block in enumerate(blocks, 1) if block]
    if not regions:
        raise ValueError("Expected at least one region, got an empty input")
    return regions


def _parse_region(rows: list[str], number: int) -> Region:
    allowed = {CRYSTAL, PATH, ROBOT, SHELTER}
    robots: list[tuple[int, int]] = []
    shelters: list[tuple[int, int]] = []
    for row, line in enumerate(rows):
        if unknown := sorted(set(line) - allowed):
            raise ValueError(
                f"Region {number} row {row + 1} has unknown tiles {unknown}; expected only '#.@S'"
            )
        for col, tile in enumerate(line):
            if tile == ROBOT:
                robots.append((row, col))
            elif tile == SHELTER:
                shelters.append((row, col))
    if len(shelters) < len(robots):
        raise ValueError(
            f"Region {number} has {len(robots)} robots and {len(shelters)} shelter"
            f"{'' if len(shelters) == 1 else 's'}; every robot needs its own"
        )
    return Region(tuple(rows), tuple(robots), tuple(shelters))


def _distances(rows: tuple[str, ...], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    seen: dict[tuple[int, int], int] = {start: 0}
    queue = deque([start])
    while queue:
        row, col = queue.popleft()
        for d_row, d_col in _STEPS:
            step = (row + d_row, col + d_col)
            if (
                step not in seen
                and 0 <= step[0] < len(rows)
                and 0 <= step[1] < len(rows[step[0]])
                and rows[step[0]][step[1]] != CRYSTAL
            ):
                seen[step] = seen[(row, col)] + 1
                queue.append(step)
    return seen


def fewest_instructions(region: Region) -> int:
    """Return the fewest single-step instructions that put every robot on its own shelter.

    This is the cheapest assignment of robots to shelters by maze distance. Robots never need to
    move more than that: when a robot's path runs into another robot, the two can swap goals and
    the blocking robot carries on along the rest of the path, which costs no more in total.
    """

    if len(region.robots) > len(region.shelters):
        raise ValueError("Every robot needs its own shelter")

    # More than any assignment that avoids unreachable shelters can cost.
    cells = sum(len(row) for row in region.rows)
    unreachable = len(region.robots) * cells + 1
    costs = []
    for robot in region.robots:
        distance = _distances(region.rows, robot)
        costs.append([distance.get(shelter, unreachable) for shelter in region.shelters])
    total = _assignment_cost(costs)
    if total >= unreachable:
        raise ValueError("Some robots cannot all reach their own shelter")
    return total


def _assignment_cost(costs: list[list[int]]) -> int:
    """Return the cheapest cost of giving each row its own column (Hungarian algorithm).

    `costs` has at most as many rows as columns. Uses row and column potentials and grows the
    matching one row at a time along a shortest augmenting path, in O(rows^2 * columns).
    """

    rows = len(costs)
    if rows == 0:
        return 0
    columns = len(costs[0])
    inf = float("inf")
    row_potential = [0.0] * (rows + 1)
    column_potential = [0.0] * (columns + 1)
    # owner[j] is the 1-based row matched to 1-based column j; column 0 holds the row being added.
    owner = [0] * (columns + 1)
    for row in range(1, rows + 1):
        owner[0] = row
        column = 0
        slack = [inf] * (columns + 1)
        previous = [0] * (columns + 1)
        used = [False] * (columns + 1)
        while owner[column]:
            used[column] = True
            current = owner[column]
            delta, next_column = inf, 0
            for other in range(1, columns + 1):
                if used[other]:
                    continue
                reduced = (
                    costs[current - 1][other - 1] - row_potential[current] - column_potential[other]
                )
                if reduced < slack[other]:
                    slack[other], previous[other] = reduced, column
                if slack[other] < delta:
                    delta, next_column = slack[other], other
            for other in range(columns + 1):
                if used[other]:
                    row_potential[owner[other]] += delta
                    column_potential[other] -= delta
                else:
                    slack[other] -= delta
            column = next_column
        while column:
            owner[column] = owner[previous[column]]
            column = previous[column]
    return sum(
        costs[owner[column] - 1][column - 1] for column in range(1, columns + 1) if owner[column]
    )


def part1(regions: list[Region]) -> int:
    """Return the product over regions of the fewest instructions that shelter every robot."""

    return prod(fewest_instructions(region) for region in regions)


@dataclass(frozen=True)
class _Compartment:
    """The walled-off cells one robot can reach, as an automaton over the four instructions."""

    moves: tuple[tuple[int, ...], ...]  # moves[instruction][cell] is the cell it leads to
    start: int
    shelters: frozenset[int]


def _compartments(region: Region) -> list[_Compartment]:
    compartments: list[_Compartment] = []
    for robot in region.robots:
        cells = list(_distances(region.rows, robot))
        index = {cell: number for number, cell in enumerate(cells)}
        if any(other in index for other in region.robots if other != robot):
            raise ValueError(
                f"Robots at row {robot[0] + 1}, column {robot[1] + 1} and another share a "
                "compartment; broadcast mode only handles robots walled off from each other"
            )
        moves = tuple(
            tuple(
                index.get((row + d_row, col + d_col), number)
                for number, (row, col) in enumerate(cells)
            )
            for d_row, d_col in _STEPS
        )
        shelters = frozenset(index[shelter] for shelter in region.shelters if shelter in index)
        compartments.append(_Compartment(moves, index[robot], shelters))
    return compartments


def _reverse_moves(moves: tuple[int, ...]) -> list[list[int]]:
    before: list[list[int]] = [[] for _ in moves]
    for cell, after in enumerate(moves):
        before[after].append(cell)
    return before


def _instructions_left(compartments: list[_Compartment]) -> dict[tuple[int, ...], int]:
    """Return, for every joint position of these robots, the fewest broadcasts that shelter all
    of them (positions that cannot be sheltered are left out)."""

    # Only combine predecessors for the same instruction, including robots stopped by walls.
    reverse = [
        [_reverse_moves(compartment.moves[instruction]) for compartment in compartments]
        for instruction in range(len(_STEPS))
    ]
    sheltered = product(*(sorted(compartment.shelters) for compartment in compartments))
    left = dict.fromkeys(sheltered, 0)
    queue = deque(left)
    while queue:
        state = queue.popleft()
        for moves in reverse:
            origins = (before[cell] for before, cell in zip(moves, state, strict=True))
            for earlier in product(*origins):
                if earlier not in left:
                    left[earlier] = left[state] + 1
                    queue.append(earlier)
    return left


def fewest_broadcasts(region: Region) -> int:
    """Return the fewest instructions, each sent to every robot at once, that shelter all robots.

    Every robot must be walled off in its own compartment, as in the puzzle's maps, so robots never
    block each other. The search is A* over the robots' joint position. Its estimate of the
    instructions left is the largest exact answer for any `_GROUP_SIZE` robots on their own, worked
    out beforehand for every joint position of every such group; an estimate that never overshoots
    keeps the first answer found the fewest. With no more robots than that, it is plain BFS.
    """

    compartments = _compartments(region)
    no_sequence = "No sequence of broadcast instructions shelters every robot at once"
    if any(not compartment.shelters for compartment in compartments):
        raise ValueError(no_sequence)

    start = tuple(compartment.start for compartment in compartments)
    first_estimate = 0
    groups: list[tuple[tuple[int, ...], dict[tuple[int, ...], int]]] = []
    if len(compartments) > _GROUP_SIZE:
        for group in combinations(range(len(compartments)), _GROUP_SIZE):
            distances = _instructions_left([compartments[robot] for robot in group])
            steps = distances.get(tuple(start[robot] for robot in group))
            if steps is None:
                raise ValueError(no_sequence)
            first_estimate = max(first_estimate, steps)
            groups.append((group, distances))

    def estimate(state: tuple[int, ...]) -> int | None:
        best = 0
        for group, left in groups:
            steps = left.get(tuple(state[robot] for robot in group))
            if steps is None:
                return None
            best = max(best, steps)
        return best

    best_known = {start: 0}
    heap = [(first_estimate, 0, start)]
    while heap:
        _, sent, state = heapq.heappop(heap)
        if sent > best_known[state]:
            continue
        if all(
            cell in compartment.shelters
            for compartment, cell in zip(compartments, state, strict=True)
        ):
            return sent
        for instruction in range(len(_STEPS)):
            after = tuple(
                compartment.moves[instruction][cell]
                for compartment, cell in zip(compartments, state, strict=True)
            )
            if sent + 1 >= best_known.get(after, sent + 2):
                continue
            left = estimate(after)
            if left is None:
                continue
            best_known[after] = sent + 1
            heapq.heappush(heap, (sent + 1 + left, sent + 1, after))
    raise ValueError(no_sequence)


def part2(regions: list[Region]) -> int:
    """Return the product over regions of the fewest broadcast instructions that shelter all."""

    return prod(fewest_broadcasts(region) for region in regions)


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    regions = parse_input(read_input_lines(YEAR, DAY, variant))
    print(f"Part 1: {part1(regions)}")
    print(f"Part 2: {part2(regions)}")


if __name__ == "__main__":
    run()
