from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from typing import Protocol, cast

import pytest

from tests._helpers import SOURCE_ROOT, find_days, load_day

# `run("sample")` output per (year, day). Pins the printed labels and the YEAR/DAY wiring that
# the day-level tests bypass. In 2025, day 8 part 1 is 20 (not the puzzle's 40) because `run`
# uses the default 1000 pairs; day 11 part 2 is 0 because the sample is the part 1 example and
# has no `svr` node; day 12 prints `Solution:` instead of `Part 1:`/`Part 2:`. In 2026, day 4
# part 2 is 29 (not the puzzle's 16) because the sample is the part 1 example joined into one line,
# day 6 places the sample with the example's own anchors, so part 2 is light 7's coordinates, and
# day 7 part 2 repeats part 1: the example names no X, so `run("sample")` asks for the SHOVEL.
EXPECTED_SAMPLE_OUTPUT = {
    (2025, 1): "Part 1: 3\nPart 2: 6\n",
    (2025, 2): "Part 1: 1227775554\nPart 2: 4174379265\n",
    (2025, 3): "Part 1: 357\nPart 2: 3121910778619\n",
    (2025, 4): "Part 1: 13\nPart 2: 43\n",
    (2025, 5): "Part 1: 3\nPart 2: 14\n",
    (2025, 6): "Part 1: 4277556\nPart 2: 3263827\n",
    (2025, 7): "Part 1: 21\nPart 2: 40\n",
    (2025, 8): "Part 1: 20\nPart 2: 25272\n",
    (2025, 9): "Part 1: 50\nPart 2: 24\n",
    (2025, 10): "Part 1: 7\nPart 2: 33\n",
    (2025, 11): "Part 1: 5\nPart 2: 0\n",
    (2025, 12): "Solution: 2\n",
    (2026, 1): "Part 1: 186276\nPart 2: 193050\n",
    (2026, 2): "Part 1: 16\nPart 2: 25\n",
    (2026, 3): "Part 1: 5\nPart 2: 6\n",
    (2026, 4): "Part 1: 16\nPart 2: 29\n",
    (2026, 5): "Part 1: 4268\nPart 2: 35332647\n",
    (2026, 6): "Part 1: 6\nPart 2: 12,22\n",
    (2026, 7): "Part 1: 10185,13797\nPart 2: 10185,13797\n",
    (2026, 8): "Part 1: dceacbed\nPart 2: edebcaac\n",
    (2026, 9): "Part 1: 290521\nPart 2: 662985\n",
    (2026, 10): "Part 1: 48384\nPart 2: 11424\n",
    (2026, 11): "Part 1: 3545\nPart 2: 40\n",
    (2026, 12): "Solution: 19472200\n",
}


class RunnableDay(Protocol):
    YEAR: int
    DAY: int

    def run(self, variant: str | None = None) -> None: ...


@pytest.mark.requirement(id="CLI-01")
def test_every_day_has_pinned_output() -> None:
    # A day missing from the table would otherwise go untested here.
    assert sorted(EXPECTED_SAMPLE_OUTPUT) == find_days()


@pytest.mark.requirement(id="CLI-01")
@pytest.mark.parametrize(("year", "day"), sorted(EXPECTED_SAMPLE_OUTPUT))
def test_run_prints_sample_answers(year: int, day: int, capsys: pytest.CaptureFixture[str]) -> None:
    module = cast(RunnableDay, load_day(year, day))
    # `run` finds its input from these constants, not from its path.
    assert (module.YEAR, module.DAY) == (year, day)
    module.run("sample")
    assert capsys.readouterr().out == EXPECTED_SAMPLE_OUTPUT[year, day]


def _run_script(root: Path, day: int) -> subprocess.CompletedProcess[str]:
    # utils.io resolves inputs relative to its own file. Keep the editable install
    # off sys.path (-S) so this process can only use the temporary input tree.
    src = root / "src"
    shutil.copytree(
        SOURCE_ROOT / "utils", src / "utils", ignore=shutil.ignore_patterns("__pycache__")
    )
    return subprocess.run(  # noqa: S603 - fixed script and current interpreter
        [sys.executable, "-S", SOURCE_ROOT / f"2026/{day:02d}/main.py"],
        cwd=root,
        timeout=10,
        env={"PYTHONPATH": str(src)},
        capture_output=True,
        text=True,
        check=False,
    )


def test_script_places_default_target(tmp_path: Path) -> None:
    # Keep the target off-centre so a wrong orientation changes the answer.
    lights = {(47, 30): 1, (29, 59): 2, (56, 35): 3, (40, 48): 2026}
    next_id = 4
    for x in range(29, 60):
        for y in range(30, 61):
            if (x, y) not in lights:
                lights[x, y] = next_id
                next_id += 1

    lines: list[str] = []
    for (x, y), light in lights.items():
        adjacent = [str(lights[p]) for p in ((x + 1, y), (x, y + 1)) if p in lights]
        if adjacent:
            lines.append(f"{light}-{','.join(adjacent)}")
    path = tmp_path / "inputs/2026/06.txt"
    path.parent.mkdir(parents=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    result = _run_script(tmp_path, 6)
    assert result.returncode == 0, result.stderr
    assert result.stdout == "Part 1: 482\nPart 2: 40,48\n"


def test_script_uses_default_input_and_locates_x(tmp_path: Path) -> None:
    path = tmp_path / "inputs/2026/07.txt"
    path.parent.mkdir(parents=True)
    path.write_text("SHOVEL is at 3,5\nX is at 2,4\n", encoding="utf-8")
    result = _run_script(tmp_path, 7)
    assert result.returncode == 0, result.stderr
    assert result.stdout == "Part 1: 3,5\nPart 2: 2,4\n"


@pytest.mark.parametrize("day", [6, 7])
def test_script_reports_missing_default_input(tmp_path: Path, day: int) -> None:
    result = _run_script(tmp_path, day)
    assert result.returncode != 0
    assert result.stdout == ""
    path = tmp_path.resolve() / f"inputs/2026/{day:02d}.txt"
    assert result.stderr.rstrip().endswith(
        f"FileNotFoundError: Input for 2026 day {day} not found at {path}. "
        "Create it or adjust the path."
    )
