from __future__ import annotations

import random
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Parameters(Protocol):
    seed: str
    start: int
    length: int


class Day08Module(Protocol):
    def parse_input(self, lines: list[str]) -> Parameters: ...

    def letter_at(self, seed: str, index: int) -> str: ...

    def part1(self, parameters: Parameters) -> str: ...

    def part2(self, parameters: Parameters, shift: int = ...) -> str: ...


day08 = cast(Day08Module, load_day(2026, 8))


def _naive_extend(seed: str, length: int) -> str:
    # Runs the steps as the puzzle describes them until the string has `length` letters.
    text, step = seed, 0
    while len(text) < length:
        step += 1
        text += text[step - 1 : 2 * step - 1][::-1]
    return text


def test_sample_parts() -> None:
    parameters = day08.parse_input(read_input_lines(2026, 8, variant="sample"))
    assert (parameters.seed, parameters.start, parameters.length) == ("abcde", 60, 8)
    assert day08.part1(parameters) == "dceacbed"
    assert day08.part2(parameters) == "edebcaac"


def test_sample_walkthrough() -> None:
    # The string after step 11 of the example.
    expected = "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
    assert _naive_extend("abcde", len(expected)) == expected
    assert "".join(day08.letter_at("abcde", index) for index in range(len(expected))) == expected


def test_random_seeds_match_naive_extension() -> None:
    rng = random.Random(20250928)
    for _ in range(200):
        seed = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=rng.randint(2, 12)))
        text = _naive_extend(seed, rng.randint(1, 5000))
        assert "".join(day08.letter_at(seed, index) for index in range(len(text))) == text


def test_part2_shift_matches_a_later_start() -> None:
    parameters = day08.parse_input(["Seed: abcde", "Password start: 60", "Password length: 8"])
    later = day08.parse_input(["Seed: abcde", "Password start: 3060", "Password length: 8"])
    assert day08.part2(parameters, shift=3000) == day08.part1(later)
    assert day08.part1(later) == _naive_extend("abcde", 3067)[3059:3067]


@pytest.mark.parametrize("index", [-1, -4])
def test_negative_indices_cannot_wrap_around_the_seed(index: int) -> None:
    with pytest.raises(ValueError, match="index"):
        day08.letter_at("abc", index)


def test_negative_shift_may_reach_the_first_letter_but_cannot_pass_it() -> None:
    parameters = day08.parse_input(["Seed: xyz", "Password start: 2", "Password length: 3"])
    assert day08.part2(parameters, shift=-1) == "xyz"
    with pytest.raises(ValueError, match="index"):
        day08.part2(parameters, shift=-2)


def test_one_letter_seed_runs_out_at_step_2() -> None:
    # Step 1 doubles the letter; step 2 needs letters 2 and 3, and only 2 exist.
    assert day08.letter_at("a", 1) == "a"
    with pytest.raises(ValueError, match="Step 2 copies letters past the end"):
        day08.letter_at("a", 2)


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        (["Seed: abc", "Password start: 1"], "Missing Password length"),
        (["Seed: abc", "Seed: abd", "Password start: 1", "Password length: 1"], "given twice"),
        (["Seed: ab1", "Password start: 1", "Password length: 1"], "Expected 'Seed: <letters>'"),
        (["Seed abc", "Password start: 1", "Password length: 1"], "Expected 'Seed: <letters>'"),
        (["Seed: abc", "Password start: -1", "Password length: 1"], "Expected 'Seed"),
        (["Seed: abc", "Password start: 0", "Password length: 1"], "must be positive"),
        (["Seed: abc", "Password start: 1", "Password length: 0"], "must be positive"),
        (["", "  "], "Missing Seed, Password start, Password length"),
    ],
)
def test_rejects_malformed_input(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day08.parse_input(lines)
