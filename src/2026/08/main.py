from __future__ import annotations

import re
from dataclasses import dataclass
from math import isqrt

from utils.io import read_input_lines

YEAR = 2026
DAY = 8

_FIELDS = {"Seed": re.compile(r"[A-Za-z]+"), "Password start": re.compile(r"\d+")}
_FIELDS["Password length"] = _FIELDS["Password start"]


@dataclass(frozen=True)
class Parameters:
    """The seed and where in the extended string the password sits (`start` counts from 1)."""

    seed: str
    start: int
    length: int


def parse_input(lines: list[str]) -> Parameters:
    """Return the seed and password parameters."""

    values: dict[str, str] = {}
    for line in filter(str.strip, lines):
        key, sep, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if not sep or key not in _FIELDS or not _FIELDS[key].fullmatch(value):
            raise ValueError(
                "Expected 'Seed: <letters>', 'Password start: <n>' or 'Password length: <n>', "
                f"got {line!r}"
            )
        if key in values:
            raise ValueError(f"{key} is given twice")
        values[key] = value
    if missing := [key for key in _FIELDS if key not in values]:
        raise ValueError(f"Missing {', '.join(missing)}")
    start, length = int(values["Password start"]), int(values["Password length"])
    if start < 1 or length < 1:
        raise ValueError(f"Password start and length must be positive, got {start} and {length}")
    return Parameters(values["Seed"], start, length)


def letter_at(seed: str, index: int) -> str:
    """Return the letter at 0-based `index` of the extended string, without building it.

    Step n appends n letters after the `len(seed) + n(n-1)/2` already there, so an index past the
    seed names its step and its offset k in that step's block, and the letter is a copy of the one
    at `2n - 2 - k`, much earlier in the string. Follow copies back until one lands in the seed.
    """

    if index < 0:
        raise ValueError("Letter index cannot be negative")

    while index >= len(seed):
        offset = index - len(seed)
        done = (isqrt(8 * offset + 1) - 1) // 2  # steps completed before the one that wrote index
        step = done + 1
        if 2 * step - 2 >= len(seed) + done * step // 2:
            raise ValueError(
                f"Step {step} copies letters past the end of the {len(seed)}-letter seed's string"
            )
        index = 2 * step - 2 - (offset - done * step // 2)
    return seed[index]


def _word(parameters: Parameters, shift: int) -> str:
    first = parameters.start + shift - 1
    return "".join(
        letter_at(parameters.seed, index) for index in range(first, first + parameters.length)
    )


def part1(parameters: Parameters) -> str:
    """Return the password: `length` letters of the extended string from letter `start`."""

    return _word(parameters, 0)


def part2(parameters: Parameters, shift: int = 100_000_000_000_000) -> str:
    """Return the password under the new protocol, which starts `shift` letters later."""

    return _word(parameters, shift)


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    parameters = parse_input(read_input_lines(YEAR, DAY, variant))
    print(f"Part 1: {part1(parameters)}")
    print(f"Part 2: {part2(parameters)}")


if __name__ == "__main__":
    run()
