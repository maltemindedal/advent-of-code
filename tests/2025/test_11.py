from __future__ import annotations

import random
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines

Graph = dict[str, list[str]]


class Day11Module(Protocol):
    def parse_input(self, lines: list[str]) -> Graph: ...

    def part1(self, graph: Graph, start: str = "you", end: str = "out") -> int: ...

    def part2(
        self,
        graph: Graph,
        start: str = "svr",
        end: str = "out",
        required: tuple[str, ...] = ("dac", "fft"),
    ) -> int: ...


day11 = cast(Day11Module, load_day(2025, 11))


def test_sample_paths_part1() -> None:
    lines = read_input_lines(2025, 11, variant="sample")
    graph = day11.parse_input(lines)
    assert day11.part1(graph) == 5


def test_sample_paths_part2_required_nodes() -> None:
    lines = [
        "svr: dac fft",
        "dac: fft",
        "fft: mid out",
        "mid: out",
        "out:",
    ]
    graph = day11.parse_input(lines)
    assert day11.part2(graph) == 2


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        (["svr: a", " svr : b"], "Duplicate source"),
        (["a b: out"], "source device"),
        ([": out"], "source device"),
        (["a: b: out"], "separator"),
        (["a out"], "separator"),
    ],
)
def test_rejects_ambiguous_connections(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day11.parse_input(lines)


def test_empty_target_lists_and_blank_lines_are_allowed() -> None:
    assert day11.parse_input([" a : b  c ", "", "b:"]) == {"a": ["b", "c"], "b": []}


def test_unreachable_output() -> None:
    graph = day11.parse_input(
        [
            "you: a",
            "a: b",
            "b: c",
            "c: d",
        ]
    )
    assert day11.part1(graph) == 0
    # Part 2 starts at "svr" by default, so this graph returns 0.
    assert day11.part2(graph) == 0


def _enumerate_paths(graph: Graph, start: str, end: str) -> list[list[str]]:
    paths = [[start]]
    complete: list[list[str]] = []
    while paths:
        path = paths.pop()
        if path[-1] == end:
            complete.append(path)
        else:
            paths.extend([*path, nxt] for nxt in graph.get(path[-1], []))
    return complete


def test_paths_match_enumeration_on_small_dags() -> None:
    rng = random.Random(20250928)
    middle = ["a", "dac", "b", "fft", "c"]
    for _ in range(100):
        rng.shuffle(middle)
        nodes = ["svr", *middle, "out"]
        graph = {
            node: [other for other in nodes[i + 1 :] if rng.random() < 0.5]
            for i, node in enumerate(nodes)
        }
        complete = _enumerate_paths(graph, "svr", "out")

        assert day11.part1(graph, start="svr") == len(complete)
        assert day11.part2(graph, required=()) == len(complete)
        assert day11.part2(graph) == sum("dac" in p and "fft" in p for p in complete)


def test_required_devices_match_enumeration_with_custom_endpoints() -> None:
    rng = random.Random(20250928)
    nodes = ["a", "b", "c", "d", "e", "f"]
    for _ in range(100):
        graph = {
            node: [other for other in nodes[i + 1 :] if rng.random() < 0.5]
            for i, node in enumerate(nodes)
        }
        start = rng.choice(nodes[:2])
        end = rng.choice(nodes[1:])
        paths = _enumerate_paths(graph, start, end)
        for size in range(len(nodes) + 1):
            required = tuple(rng.sample(nodes, size))
            expected = sum(set(required).issubset(path) for path in paths)
            assert day11.part2(graph, start, end, required) == expected, (
                graph,
                start,
                end,
                required,
            )


def test_required_devices_are_a_set_and_may_include_the_endpoints() -> None:
    graph = {"svr": ["a", "out"], "a": ["out"], "out": ["later"]}
    assert day11.part2(graph, required=("out", "a", "svr", "a")) == 1
    assert day11.part2(graph, required=("later",)) == 0
    assert day11.part2(graph, required=("missing",)) == 0


def test_many_required_devices_exclude_paths_that_skip_a_stop() -> None:
    nodes = [f"n{i}" for i in range(100)]
    graph = {node: nodes[i + 1 : i + 3] for i, node in enumerate(nodes)}
    assert day11.part2(graph, nodes[0], nodes[-1], tuple(reversed(nodes))) == 1


def test_deep_chain_counts_paths_and_rejects_a_back_edge() -> None:
    graph = {f"n{i}": [f"n{i + 1}"] for i in range(2000)}
    graph.update({"svr": ["dac"], "dac": ["n0"], "n2000": ["fft"], "fft": ["out"]})
    assert day11.part1(graph, start="svr") == 1
    assert day11.part2(graph) == 1
    graph["n2000"].append("n0")
    with pytest.raises(ValueError, match="Cycle detected"):
        day11.part2(graph)


def test_disconnected_cycle_does_not_affect_paths() -> None:
    graph = {"you": ["out"], "loop": ["loop"]}
    assert day11.part1(graph) == 1
    assert day11.part2(graph, start="loop") == 0


def test_cycle_detection() -> None:
    graph = day11.parse_input(
        [
            "you: a dac",
            "a: you fft",
            "dac: out",
            "fft: out",
            "out:",
        ]
    )
    with pytest.raises(ValueError, match="Cycle detected"):
        day11.part1(graph)
    with pytest.raises(ValueError, match="Cycle detected"):
        day11.part2(graph, start="you")
