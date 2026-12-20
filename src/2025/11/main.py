from __future__ import annotations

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
        if line.count(":") != 1:
            raise ValueError(f"Expected exactly one ':' separator in line: {line}")

        src_part, targets_part = line.split(":", 1)
        src = src_part.strip()
        if len(src.split()) != 1:
            raise ValueError(f"Expected one source device in line: {line}")
        if src in graph:
            raise ValueError(f"Duplicate source device: {src}")

        graph[src] = targets_part.split()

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

    required_nodes = set(required)
    if not required_nodes <= reachable:
        return 0

    counts = {start: 1}
    for node in order:
        count = counts.get(node, 0)
        if node in required_nodes:
            # All predecessors have been processed. Any other partial path
            # has bypassed this device and can never visit it later.
            counts = {node: count}
        for nxt in graph.get(node, []):
            counts[nxt] = counts.get(nxt, 0) + count

    return counts.get(end, 0)


def part1(graph: Graph, start: str = START_PART1, end: str = END) -> int:
    """Count distinct paths from ``start`` to ``end`` in a DAG."""

    return _count_paths(graph, start, end, ())


def part2(
    graph: Graph,
    start: str = START_PART2,
    end: str = END,
    required: tuple[str, ...] = REQUIRED_PART2,
) -> int:
    """Count paths visiting every required device, ignoring order and duplicates."""

    return _count_paths(graph, start, end, required)


def run(variant: str | None = None) -> None:
    lines = read_input_lines(YEAR, DAY, variant)
    graph = parse_input(lines)
    print(f"Part 1: {part1(graph)}")
    print(f"Part 2: {part2(graph)}")


if __name__ == "__main__":
    run()
