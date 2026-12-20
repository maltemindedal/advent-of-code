from __future__ import annotations

from collections import deque

from utils.io import read_input_lines

YEAR = 2026
DAY = 9

OBSTRUCTION = "#"
DAMAGED = "."

_NORTH, _EAST, _SOUTH, _WEST = (-1, 0), (0, 1), (1, 0), (0, -1)
_DIRECTIONS = (_NORTH, _EAST, _SOUTH, _WEST)
# The two directions each trace connects in.
SHAPES: dict[str, frozenset[tuple[int, int]]] = {
    "|": frozenset({_NORTH, _SOUTH}),
    "-": frozenset({_EAST, _WEST}),
    "F": frozenset({_SOUTH, _EAST}),
    "7": frozenset({_SOUTH, _WEST}),
    "L": frozenset({_NORTH, _EAST}),
    "J": frozenset({_NORTH, _WEST}),
}
PRINT_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def parse_input(lines: list[str]) -> list[str]:
    """Return the rows of the mainboard sketch."""

    rows = [line.strip() for line in lines if line.strip()]
    _validate_board(rows)
    return rows


def _validate_board(rows: list[str]) -> None:
    if not rows or not rows[0]:
        raise ValueError("Expected a mainboard sketch, got an empty input")
    width = len(rows[0])
    allowed = {OBSTRUCTION, DAMAGED, *SHAPES}
    for number, row in enumerate(rows, start=1):
        if len(row) != width:
            raise ValueError(f"Row {number} has {len(row)} tiles; expected {width}")
        if unknown := sorted(set(row) - allowed):
            raise ValueError(f"Row {number} has unknown tiles {unknown}; expected only '#.|-F7LJ'")


def repair(board: list[str]) -> list[str]:
    """Return the board with every damaged trace whose shape its neighbours force filled in.

    Each trace keeps the shapes that agree with every neighbour: it connects towards a neighbour
    exactly when some shape the neighbour can still take connects back, and never towards the edge
    or an obstruction. Removing a shape can rule out shapes next to it, so repeat until nothing
    changes. This is the deduction the puzzle walks through; reasoning further ahead (trying a shape
    and following its consequences) settles tiles of the larger example that its answer leaves out.
    """

    _validate_board(board)
    height, width = len(board), len(board[0])
    options = {
        (row, col): set(SHAPES) if tile == DAMAGED else {tile}
        for row, line in enumerate(board)
        for col, tile in enumerate(line)
        if tile != OBSTRUCTION
    }
    pending = deque(options)
    while pending:
        tile = pending.popleft()
        kept = {shape for shape in options[tile] if _fits(options, tile, shape)}
        if kept == options[tile]:
            continue
        if not kept:
            raise ValueError(f"No trace fits at row {tile[0] + 1}, column {tile[1] + 1}")
        options[tile] = kept
        pending.extend(
            neighbour
            for d_row, d_col in _DIRECTIONS
            if (neighbour := (tile[0] + d_row, tile[1] + d_col)) in options
        )
    return [
        "".join(
            _known(options.get((row, col))) if board[row][col] != OBSTRUCTION else OBSTRUCTION
            for col in range(width)
        )
        for row in range(height)
    ]


def _fits(options: dict[tuple[int, int], set[str]], tile: tuple[int, int], shape: str) -> bool:
    for direction in _DIRECTIONS:
        connects = direction in SHAPES[shape]
        neighbour = (tile[0] + direction[0], tile[1] + direction[1])
        back = (-direction[0], -direction[1])
        if neighbour not in options:
            if connects:
                return False
        elif not any((back in SHAPES[other]) == connects for other in options[neighbour]):
            return False
    return True


def _known(shapes: set[str] | None) -> str:
    if shapes is None or len(shapes) != 1:
        return DAMAGED
    return next(iter(shapes))


def print_time(board: list[str]) -> int:
    """Return the microseconds to print the known traces of `board` (without deducing any)."""

    _validate_board(board)
    return sum(
        PRINT_TIMES[tile] * (1 + row + 1000 * col)
        for row, line in enumerate(board)
        for col, tile in enumerate(line)
        if tile in PRINT_TIMES
    )


def part1(board: list[str]) -> int:
    """Return the print time of the board with every trace that can be deduced filled in."""

    return print_time(repair(board))


def _can_span(tiles: list[tuple[int, int]]) -> bool:
    # Each step changes checkerboard colour. A cycle needs equally many of each.
    if not tiles or 2 * sum((row + col) % 2 for row, col in tiles) != len(tiles):
        return False

    # Even with all trace shapes free, a loop cannot cross an obstruction.
    remaining = set(tiles)
    stack = [remaining.pop()]
    while stack:
        row, col = stack.pop()
        for dr, dc in _DIRECTIONS:
            neighbour = (row + dr, col + dc)
            if neighbour in remaining:
                remaining.remove(neighbour)
                stack.append(neighbour)
    return not remaining


def close_loop(board: list[str]) -> list[str]:
    """Return the board with every trace filled in so that all of them form one closed loop.

    Raises `ValueError` when no loop fits the board or when more than one does.
    """

    _validate_board(board)
    tiles = [
        (row, col)
        for row, line in enumerate(board)
        for col, tile in enumerate(line)
        if tile != OBSTRUCTION
    ]
    loops = _LoopSearch(board, tiles).loops(limit=2) if _can_span(tiles) else []
    if not loops:
        raise ValueError("No single loop through every trace fits the board")
    if len(loops) > 1:
        raise ValueError("More than one loop through every trace fits the board")
    return loops[0]


_UNKNOWN, _OFF, _ON = -1, 0, 1


class _LoopSearch:
    """Decides which pairs of neighbouring traces connect, so that every trace has two connections
    and together they form one loop.

    Each decision is propagated: a trace with two connections drops the rest, a trace with only two
    possible connections takes both, and a connection that would close a loop before it takes in
    every trace is ruled out. When that settles nothing more, branch on one undecided connection
    (on, then off) at a trace already half-connected, and undo through the trail on a dead end.
    """

    def __init__(self, board: list[str], tiles: list[tuple[int, int]]) -> None:
        self.tiles = tiles
        index = {tile: number for number, tile in enumerate(self.tiles)}
        self.height, self.width = len(board), len(board[0])
        # Each edge joins a tile to its neighbour to the east or south.
        self.edges: list[tuple[int, int, tuple[int, int]]] = []
        self.edges_at: list[list[int]] = [[] for _ in self.tiles]
        for number, (row, col) in enumerate(self.tiles):
            for direction in (_EAST, _SOUTH):
                other = index.get((row + direction[0], col + direction[1]))
                if other is not None:
                    self.edges_at[number].append(len(self.edges))
                    self.edges_at[other].append(len(self.edges))
                    self.edges.append((number, other, direction))
        self.state = [_UNKNOWN] * len(self.edges)
        self.connected = [0] * len(self.tiles)
        self.undecided = [len(edges) for edges in self.edges_at]
        # The tile at the other end of the chain of connections a tile ends (itself if unconnected).
        self.partner = list(range(len(self.tiles)))
        self.used = 0
        self.trail: list[tuple[bool, int, int]] = []  # (is_edge, edge or tile, value or partner)
        self.pending: list[int] = []
        self.consistent = self._place_given(board, index)

    def _place_given(self, board: list[str], index: dict[tuple[int, int], int]) -> bool:
        for number, (row, col) in enumerate(self.tiles):
            shape = SHAPES.get(board[row][col])
            if shape is None:
                continue
            for direction in _DIRECTIONS:
                other = index.get((row + direction[0], col + direction[1]))
                if other is None:
                    if direction in shape:
                        return False
                    continue
                edge = self._edge_between(number, other)
                if edge is None or not self._assign(edge, _ON if direction in shape else _OFF):
                    return False
        return True

    def _edge_between(self, tile: int, other: int) -> int | None:
        return next((edge for edge in self.edges_at[tile] if other in self.edges[edge][:2]), None)

    def _assign(self, edge: int, value: int) -> bool:
        if self.state[edge] != _UNKNOWN:
            return self.state[edge] == value
        tile, other, _ = self.edges[edge]
        end, other_end = self.partner[tile], self.partner[other]
        if value == _ON:
            if end == other and self.used + 1 < len(self.tiles):
                return False  # closes a loop that leaves traces out
            self.trail.append((False, end, self.partner[end]))
            self.trail.append((False, other_end, self.partner[other_end]))
            self.partner[end], self.partner[other_end] = other_end, end
            self.used += 1
            self.connected[tile] += 1
            self.connected[other] += 1
        self.state[edge] = value
        self.undecided[tile] -= 1
        self.undecided[other] -= 1
        self.trail.append((True, edge, value))
        self.pending += (tile, other)
        if value == _ON and end != other and self.used + 1 < len(self.tiles):
            # The edge joining the new chain's two ends would close it before it holds every tile.
            closing = self._edge_between(end, other_end)
            if closing not in (None, edge) and not self._assign(closing, _OFF):
                return False
        return True

    def _propagate(self) -> bool:
        while self.pending:
            tile = self.pending.pop()
            connected, undecided = self.connected[tile], self.undecided[tile]
            if connected > 2 or connected + undecided < 2:
                return False
            if undecided and (connected == 2 or connected + undecided == 2):
                value = _OFF if connected == 2 else _ON
                for edge in self.edges_at[tile]:
                    if self.state[edge] == _UNKNOWN and not self._assign(edge, value):
                        return False
        return True

    def _undo(self, mark: int) -> None:
        while len(self.trail) > mark:
            is_edge, key, value = self.trail.pop()
            if not is_edge:
                self.partner[key] = value
                continue
            tile, other, _ = self.edges[key]
            self.state[key] = _UNKNOWN
            self.undecided[tile] += 1
            self.undecided[other] += 1
            if value == _ON:
                self.used -= 1
                self.connected[tile] -= 1
                self.connected[other] -= 1

    def _branch_edge(self) -> int:
        open_tiles = [tile for tile, undecided in enumerate(self.undecided) if undecided]
        tile = min(open_tiles, key=lambda tile: (self.connected[tile] != 1, self.undecided[tile]))
        return next(edge for edge in self.edges_at[tile] if self.state[edge] == _UNKNOWN)

    def loops(self, limit: int) -> list[list[str]]:
        """Return up to `limit` boards whose traces form one loop."""

        found: list[list[str]] = []
        self.pending = list(range(len(self.tiles)))
        if not self.consistent or not self._propagate():
            return found
        branches: list[tuple[int, int, list[int]]] = []  # (trail mark, edge, values left)
        while True:
            if self.used == len(self.tiles):
                found.append(self._render())
                if len(found) == limit:
                    return found
            else:
                branches.append((len(self.trail), self._branch_edge(), [_OFF, _ON]))
            while branches:
                mark, edge, values = branches[-1]
                self._undo(mark)
                if not values:
                    branches.pop()
                    continue
                self.pending.clear()
                if self._assign(edge, values.pop()) and self._propagate():
                    break
            else:
                return found

    def _render(self) -> list[str]:
        directions: list[set[tuple[int, int]]] = [set() for _ in self.tiles]
        for edge, (tile, other, direction) in enumerate(self.edges):
            if self.state[edge] == _ON:
                directions[tile].add(direction)
                directions[other].add((-direction[0], -direction[1]))
        rows = [[OBSTRUCTION] * self.width for _ in range(self.height)]
        for (row, col), connects in zip(self.tiles, directions, strict=True):
            rows[row][col] = next(shape for shape, dirs in SHAPES.items() if dirs == connects)
        return ["".join(row) for row in rows]


def part2(board: list[str]) -> int:
    """Return the print time of the board repaired into one loop through every trace."""

    return print_time(close_loop(board))


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    board = parse_input(read_input_lines(YEAR, DAY, variant))
    print(f"Part 1: {part1(board)}")
    print(f"Part 2: {part2(board)}")


if __name__ == "__main__":
    run()
