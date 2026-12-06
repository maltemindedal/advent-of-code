from __future__ import annotations

import random
from itertools import product
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Day04Module(Protocol):
    def parse_input(self, lines: list[str]) -> list[str]: ...

    def part1(self, barcodes: list[str]) -> int: ...

    def part2(self, barcodes: list[str]) -> int: ...


day04 = cast(Day04Module, load_day(2026, 4))

PART2_EXAMPLE = [
    "rro??",
    "?g",
    "?g???",
    "??r?????",
    "??g?",
    "??",
    "yy?v?o",
    "???v",
    "b?g??",
    "?y??v?or",
    "????r?o",
    "??",
    "?????",
    "?r??v?r",
]


def _naive_fewest(barcode: str) -> int:
    # Print every candidate instruction list and compare; colours absent from the barcode
    # never help, so one stands in for them all.
    colours = sorted(set(barcode) - {"?"}) or ["r"]
    for length in range(1, len(barcode) + 1):
        for instructions in product(colours, repeat=length):
            printed = (instructions * len(barcode))[: len(barcode)]
            if all(want in ("?", got) for want, got in zip(barcode, printed, strict=True)):
                return length
    raise AssertionError("the barcode itself always reprints the barcode")


def test_sample_parts() -> None:
    barcodes = day04.parse_input(read_input_lines(2026, 4, variant="sample"))
    assert day04.part1(barcodes) == 16
    # The sample is the part 1 example; part 2 joins its six lines into one barcode.
    assert day04.part2(barcodes) == 29


@pytest.mark.parametrize(
    ("barcode", "instructions"),
    [
        ("rgbrgbrgbr", 3),
        ("?rv", 2),
        ("o??v???y", 5),
        ("??bg?v??", 4),
        ("??b?????", 1),
        ("???", 1),
    ],
)
def test_part1_examples(barcode: str, instructions: int) -> None:
    assert day04.part1(day04.parse_input([barcode])) == instructions


def test_part2_example() -> None:
    assert day04.part2(day04.parse_input(PART2_EXAMPLE)) == 16


def test_parts_match_naive_search() -> None:
    rng = random.Random(20250928)
    for _ in range(200):
        lines = [
            "".join(rng.choice("rgb??") for _ in range(rng.randint(1, 5)))
            for _ in range(rng.randint(1, 3))
        ]
        barcodes = day04.parse_input(lines)
        assert day04.part1(barcodes) == sum(_naive_fewest(barcode) for barcode in lines)
        assert day04.part2(barcodes) == _naive_fewest("".join(lines))


def test_rejects_unknown_colour() -> None:
    with pytest.raises(ValueError, match="unknown colours"):
        day04.parse_input(["r?x"])


def test_rejects_empty_input() -> None:
    with pytest.raises(ValueError, match="empty input"):
        day04.parse_input(["", "  "])
