from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from utils.io import read_input_lines

YEAR = 2026
DAY = 5

_BUTTON = re.compile(r"\[([^\[\]]*)\]")
_REPLACE = re.compile(r"(\d+)->(\d+)")


@dataclass(frozen=True)
class Button:
    kind: Literal["append", "multiply", "divide", "replace", "oct", "bksp"]
    operand: str = ""
    replacement: str = ""

    def press(self, value: int) -> int:
        """Return the displayed value after pressing this button on `value`."""

        match self.kind:
            case "append":
                return int(self.operand) if value == 0 else int(f"{value}{self.operand}")
            case "multiply":
                return value * int(self.operand)
            case "divide":
                return value // int(self.operand)
            case "replace":
                return int(str(value).replace(self.operand, self.replacement))
            case "oct":
                return int(f"{value:o}")
            case "bksp":
                return value // 10


def _parse_button(label: str) -> Button:
    if label in ("oct", "bksp"):
        return Button(label)
    if label.isdigit():
        return Button("append", label)
    if label[:1] == "*" and label[1:].isdigit():
        return Button("multiply", label[1:])
    if label[:1] == "/" and label[1:].isdigit():
        if int(label[1:]) == 0:
            raise ValueError("Button [/0] divides by zero")
        return Button("divide", label[1:])
    if match := _REPLACE.fullmatch(label):
        return Button("replace", match[1], match[2])
    raise ValueError(f"Unknown button [{label}]")


def parse_input(lines: list[str]) -> list[Button]:
    """Return the microwave's buttons in input order."""

    text = " ".join(lines)
    leftover = _BUTTON.sub(" ", text).strip()
    if leftover:
        raise ValueError(f"Expected only [button] labels, found {leftover!r}")
    buttons = [_parse_button(label) for label in _BUTTON.findall(text)]
    if not buttons:
        raise ValueError("Expected buttons, got an empty input")
    return buttons


def reachable(
    buttons: list[Button], presses: int | None = None, max_value: int | None = None
) -> set[int]:
    """Return every value the screen can show starting from 0.

    `presses` caps the number of presses; None allows any number. A press whose result
    would exceed `max_value` does nothing. Give at least one of the two, or the search
    would not end.
    """

    if presses is None and max_value is None:
        raise ValueError("Give presses or max_value; with neither the values are unbounded")
    if presses is not None and presses < 0:
        raise ValueError("presses cannot be negative")
    if max_value is not None and max_value < 0:
        raise ValueError("max_value cannot be negative")

    seen: set[int] = {0}
    # Values first reached after exactly as many presses as the loop has made.
    frontier: set[int] = {0}
    pressed = 0
    while frontier and (presses is None or pressed < presses):
        results = {button.press(value) for value in frontier for button in buttons}
        if max_value is not None:
            results = {value for value in results if value <= max_value}
        frontier = results - seen
        seen.update(frontier)
        pressed += 1
    return seen


def part1(buttons: list[Button], presses: int = 3) -> int:
    """Sum the distinct values reachable in at most `presses` presses."""

    return sum(reachable(buttons, presses=presses))


def part2(buttons: list[Button], max_value: int = 9999) -> int:
    """Sum the distinct values reachable in any number of presses on a screen up to `max_value`."""

    return sum(reachable(buttons, max_value=max_value))


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    lines = read_input_lines(YEAR, DAY, variant)
    buttons = parse_input(lines)
    print(f"Part 1: {part1(buttons)}")
    print(f"Part 2: {part2(buttons)}")


if __name__ == "__main__":
    run()
