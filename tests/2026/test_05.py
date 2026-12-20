from __future__ import annotations

import random
from itertools import product
from typing import Protocol, cast

import pytest

from tests._helpers import load_day
from utils.io import read_input_lines


class Button(Protocol):
    def press(self, value: int) -> int: ...


class Day05Module(Protocol):
    def parse_input(self, lines: list[str]) -> list[Button]: ...

    def reachable(
        self, buttons: list[Button], presses: int | None = None, max_value: int | None = None
    ) -> set[int]: ...

    def part1(self, buttons: list[Button], presses: int = 3) -> int: ...

    def part2(self, buttons: list[Button], max_value: int = 9999) -> int: ...


day05 = cast(Day05Module, load_day(2026, 5))

SAMPLE_REACHABLE = {
    0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99,
    119, 121, 143, 729, 819, 891, 999,
}  # fmt: skip


def _press(label: str, value: int) -> int:
    (button,) = day05.parse_input([f"[{label}]"])
    return button.press(value)


def _naive_press(label: str, display: str) -> str:
    # Works on the screen's text, as the puzzle describes the buttons.
    if label == "oct":
        return oct(int(display))[2:]
    if label == "bksp":
        return display[:-1] or "0"
    if label.startswith("*"):
        return str(int(display) * int(label[1:]))
    if label.startswith("/"):
        return str(int(display) // int(label[1:]))
    if "->" in label:
        old, new = label.split("->")
        return str(int(display.replace(old, new)))
    return label if display == "0" else display + label


def _naive_closure(labels: list[str], max_value: int) -> set[int]:
    # Sweep every screen value until no press adds a new one, instead of searching outwards.
    reached = {0}
    changed = True
    while changed:
        changed = False
        for value in range(max_value + 1):
            if value not in reached:
                continue
            for label in labels:
                after = int(_naive_press(label, str(value)))
                if after <= max_value and after not in reached:
                    reached.add(after)
                    changed = True
    return reached


def _naive_reachable(labels: list[str], presses: int) -> set[int]:
    # Try every sequence of presses instead of expanding a set of values.
    reached: set[int] = set()
    for length in range(presses + 1):
        for sequence in product(labels, repeat=length):
            display = "0"
            for label in sequence:
                display = _naive_press(label, display)
            reached.add(int(display))
    return reached


def test_sample_parts() -> None:
    buttons = day05.parse_input(read_input_lines(2026, 5, variant="sample"))
    assert day05.reachable(buttons, 3) == SAMPLE_REACHABLE
    assert day05.part1(buttons) == 4268
    assert day05.part2(buttons) == 35332647


@pytest.mark.parametrize(
    ("label", "before", "after"),
    [
        ("3", 0, 3),
        ("3", 3, 33),
        ("*11", 0, 0),
        ("*11", 123, 1353),
        ("/7", 118, 16),
        ("/7", 16, 2),
        ("1->8", 101, 808),
        ("0->8", 0, 8),
        ("oct", 123, 173),
        ("oct", 173, 255),
        ("bksp", 26, 2),
        ("bksp", 2, 0),
        ("bksp", 0, 0),
    ],
)
def test_button_examples(label: str, before: int, after: int) -> None:
    assert _press(label, before) == after


def _random_labels(rng: random.Random) -> list[str]:
    return [
        rng.choice(
            [
                str(rng.randint(0, 12)),
                f"*{rng.randint(0, 9)}",
                f"/{rng.randint(1, 9)}",
                f"{rng.randint(0, 9)}->{rng.randint(0, 11)}",
                "oct",
                "bksp",
            ]
        )
        for _ in range(rng.randint(1, 5))
    ]


def _parse_labels(labels: list[str]) -> list[Button]:
    return day05.parse_input([" ".join(f"[{label}]" for label in labels)])


def test_reachable_matches_naive_search() -> None:
    rng = random.Random(20250928)
    for _ in range(200):
        labels = _random_labels(rng)
        presses = rng.randint(0, 3)
        reached = day05.reachable(_parse_labels(labels), presses=presses)
        assert reached == _naive_reachable(labels, presses)


def test_capped_reachable_matches_naive_closure() -> None:
    rng = random.Random(20250928)
    for _ in range(200):
        labels = _random_labels(rng)
        max_value = rng.choice([9, 99, 999])
        reached = day05.reachable(_parse_labels(labels), max_value=max_value)
        assert reached == _naive_closure(labels, max_value)


def test_press_past_four_digits_does_nothing() -> None:
    # The puzzle's example: [*2] doubles 4096 to 8192 but does nothing at 8192.
    buttons = day05.parse_input(["[4096] [*2]"])
    assert day05.reachable(buttons, max_value=9999) == {0, 4096, 8192}


def test_negative_limits_are_invalid_even_with_another_bound() -> None:
    buttons = day05.parse_input(["[5]"])
    with pytest.raises(ValueError, match="presses"):
        day05.part1(buttons, presses=-1)
    with pytest.raises(ValueError, match="max_value"):
        day05.part2(buttons, max_value=-1)
    with pytest.raises(ValueError, match="presses"):
        day05.reachable(buttons, presses=-1, max_value=0)
    with pytest.raises(ValueError, match="max_value"):
        day05.reachable(buttons, presses=0, max_value=-1)


def test_zero_limits_leave_only_the_initial_display() -> None:
    buttons = day05.parse_input(["[5]"])
    assert day05.reachable(buttons, presses=0) == {0}
    assert day05.reachable(buttons, max_value=0) == {0}
    assert day05.reachable(buttons, presses=0, max_value=0) == {0}


def test_reachable_needs_a_bound() -> None:
    with pytest.raises(ValueError, match="unbounded"):
        day05.reachable(day05.parse_input(["[9]"]))


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        (["[9] [sqrt]"], "Unknown button"),
        (["[/0]"], "divides by zero"),
        (["[9] 7"], "Expected only"),
        (["", "  "], "empty input"),
    ],
)
def test_rejects_malformed_input(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        day05.parse_input(lines)
