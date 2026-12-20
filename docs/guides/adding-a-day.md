# Adding a day

How to add a solution for a new puzzle day, including the first day of a new year. The examples use 2027 day 1 as a placeholder. Substitute the intended year and day, then check that the script, test and sample paths are unused. Run every command from the repository root.

The structure the module must follow is specified in [Day modules: module layout](../reference/day-modules.md#module-layout).

## 1. Create the module

```bash
mkdir -p src/2027
mkdir src/2027/01
```

Create `src/2027/01/main.py` with this skeleton. It already satisfies ruff and ty, so you can start with a green check run:

```python
from __future__ import annotations

from utils.io import read_input_lines

YEAR = 2027
DAY = 1


def parse_input(lines: list[str]) -> list[str]:
    """Return the non-empty input lines."""

    return [line for line in lines if line.strip()]


def part1(data: list[str]) -> int:
    """Solve part 1."""

    return 0


def part2(data: list[str]) -> int:
    """Solve part 2."""

    return 0


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    lines = read_input_lines(YEAR, DAY, variant)
    data = parse_input(lines)
    print(f"Part 1: {part1(data)}")
    print(f"Part 2: {part2(data)}")


if __name__ == "__main__":
    run()
```

Set `YEAR` and `DAY` to match the folder: `run` uses them, not the path, to find the input.

## 2. Add the inputs

```bash
mkdir -p inputs/2027
```

- Check [fixture provenance](../../SECURITY.md#fixture-provenance) with the maintainer. Save the approved example as `inputs/2027/01.sample.txt`. Review and stage that file before the full gate.
- Only the owner runs personal inputs, in a separate checkout.

## 3. Write the tests

Create `tests/2027/test_01.py`. No `__init__.py` is needed in `tests/2027/`; pytest's importlib import mode keeps `tests/2027/test_01.py` apart from `tests/2025/test_01.py`.

```python
from __future__ import annotations

from typing import Protocol, cast

from tests._helpers import load_day
from utils.io import read_input_lines


class Day01Module(Protocol):
    def parse_input(self, lines: list[str]) -> list[str]: ...

    def part1(self, data: list[str]) -> int: ...

    def part2(self, data: list[str]) -> int: ...


day01 = cast(Day01Module, load_day(2027, 1))


def test_sample_parts() -> None:
    data = day01.parse_input(read_input_lines(2027, 1, variant="sample"))
    assert day01.part1(data) == 0  # replace 0 with the example answer from the puzzle
    assert day01.part2(data) == 0
```

Two details matter:

- `load_day(2027, 1)` loads `src/2027/01/main.py` and registers it in `sys.modules` as `aoc2027_day01`, so two years' modules never replace each other. It loads each day once per test session, so every test file that asks for the same day gets the same module.
- The `Protocol` gives ty the module's types. Declare every function the tests call.

Then replace the `0`s with the example answers from the puzzle description and run the test. It fails until the solution is right:

```bash
uv run --no-sync pytest tests/2027/test_01.py
```

## 4. Pin the printed output

`tests/test_cli.py` runs `run("sample")` for every day in its `EXPECTED_SAMPLE_OUTPUT` table, checks that the module's `YEAR` and `DAY` match its folder, and compares the printed text. Add an entry keyed by year and day:

```python
EXPECTED_SAMPLE_OUTPUT = {
    # ...
    (2025, 12): "Solution: 2\n",
    (2027, 1): "Part 1: <answer>\nPart 2: <answer>\n",
}
```

The entry is required: `test_every_day_has_pinned_output` finds every `src/<year>/<DD>/main.py` in the repository and fails until each one has an entry.

## 5. Implement and check

Implement `parse_input`, `part1` and `part2` until the tests pass. Add edge cases and a synthetic default-path test like `tests/test_cli.py` if the sample uses different parameters. Run the [full gate](../../CONTRIBUTING.md#checks).

```bash
.agents/skills/verify-advent-of-code/scripts/verify.sh all
```
