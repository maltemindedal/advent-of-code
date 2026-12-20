from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from graphlib import CycleError, TopologicalSorter

from utils.io import read_input_lines

YEAR = 2025
DAY = 11
START_PART1 = "you"
START_PART2 = "svr"
END = "out"
REQUIRED_PART2 = ("dac", "fft")

Graph = dict[str, list[str]]


def parse_input(lines: Iterable[str]) -> Graph:
    """Parse device connections into an adjacency list.

    Each line is of the form ``src: dst1 dst2 ...``. Blank lines are ignored.
    """

    graph: Graph = {}
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if ":" not in line:
            raise ValueError(f"Missing ':' separator in line: {line}")

        src_part, targets_part = line.split(":", 1)
        src = src_part.strip()
        if not src:
            raise ValueError(f"Missing source device in line: {line}")

        targets = [t for t in targets_part.strip().split() if t]
        graph[src] = targets

    return graph


def _collect_reachable(graph: Graph, start: str) -> set[str]:
    reachable = {start}
    stack = [start]
    while stack:
        node = stack.pop()
        for nxt in graph.get(node, []):
            if nxt not in reachable:
                reachable.add(nxt)
                stack.append(nxt)
    return reachable


def _count_paths(graph: Graph, start: str, end: str, required: tuple[str, ...]) -> int:
    reachable = _collect_reachable(graph, start)
    if end not in reachable:
        return 0

    # Only reachable cycles matter. Each device must follow all its predecessors.
    sorter: TopologicalSorter[str] = TopologicalSorter()
    sorter.add(start)
    for node in reachable:
        for nxt in graph.get(node, []):
            sorter.add(nxt, node)
    try:
        order = tuple(sorter.static_order())
    except CycleError as exc:
        raise ValueError("Cycle detected in graph reachable from start") from exc

    if any(r not in reachable for r in required):
        return 0

    # With no required devices there is just one count per node.
    k = len(required)
    all_mask = (1 << k) - 1
    req_bits = {name: 1 << i for i, name in enumerate(required)}

    def bit_for(node: str) -> int:
        return req_bits.get(node, 0)

    dp: dict[str, list[int]] = defaultdict(lambda: [0] * (1 << k))
    start_mask = bit_for(start)
    dp[start][start_mask] = 1

    for node in order:
        node_state = dp[node]
        for nxt in graph.get(node, []):
            nxt_bit = bit_for(nxt)
            nxt_state = dp[nxt]
            for mask, count in enumerate(node_state):
                if count == 0:
                    continue
                nxt_state[mask | nxt_bit] += count

    return dp[end][all_mask]


def part1(graph: Graph, start: str = START_PART1, end: str = END) -> int:
    """Count distinct paths from ``start`` to ``end`` in a DAG."""

    return _count_paths(graph, start, end, ())


def part2(
    graph: Graph,
    start: str = START_PART2,
    end: str = END,
    required: tuple[str, ...] = REQUIRED_PART2,
) -> int:
    """Count paths that visit every required node in a DAG.

    Tracks reachable states with a bitmask DP over a topological ordering,
    avoiding the need for a general-purpose solver.
    """

    return _count_paths(graph, start, end, required)


def run(variant: str | None = None) -> None:
    lines = read_input_lines(YEAR, DAY, variant)
    graph = parse_input(lines)
    print(f"Part 1: {part1(graph)}")
    print(f"Part 2: {part2(graph)}")


if __name__ == "__main__":
    run()
