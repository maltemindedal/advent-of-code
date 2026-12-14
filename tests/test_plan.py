from __future__ import annotations

import os
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

from tests._helpers import PROJECT_ROOT

PYTEST = "uv run --no-sync pytest"


def _git(*args: str) -> None:
    subprocess.run(["git", *args], check=True)  # noqa: S603, S607


def _plan(base: str = "base") -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603
        [sys.executable, "-I", "-S", str(PROJECT_ROOT / "tests/plan.py"), base],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    for name in list(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    _git("init", "-b", "main")
    _git("config", "user.name", "Test")
    _git("config", "user.email", "test@example.org")
    Path(".gitignore").write_text("inputs/*/??.txt\n")
    for year in (2025, 2026):
        for day in ("01", "12"):
            for name in (
                f"src/{year}/{day}/main.py",
                f"tests/{year}/test_{day}.py",
                f"inputs/{year}/{day}.sample.txt",
            ):
                path = Path(name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("raise RuntimeError\n")
    _git("add", ".")
    _git("commit", "-m", "base")
    _git("branch", "base")


@pytest.mark.usefixtures("repo")
def test_plan_combines_branch_index_worktree_and_untracked_days() -> None:
    _git("switch", "base")
    Path("upstream").touch()
    _git("add", ".")
    _git("commit", "-m", "unrelated upstream change")
    _git("switch", "main")
    Path("src/2025/01/main.py").write_text("changed")
    _git("commit", "-am", "change solution")
    Path("tests/2026/test_01.py").write_text("staged")
    _git("add", ".")
    Path("tests/2026/test_01.py").write_text("raise RuntimeError\n")
    Path("inputs/2025/12.sample.txt").write_text("unstaged")
    Path("tests/2025/test_12.py").write_text("same day")
    Path("src/2026/02").mkdir()
    Path("src/2026/02/main.py").touch()
    Path("tests/2026/test_02.py").touch()
    Path("inputs/2026/02.sample.txt").touch()
    Path("inputs/2026/12.txt").write_text("private")

    index = Path(".git/index").read_bytes()
    result = _plan()
    assert result.returncode == 0, result.stderr
    assert Path(".git/index").read_bytes() == index
    assert "Advisory" in result.stdout
    assert "private" not in result.stdout
    expected = [*PYTEST.split(), "tests/test_cli.py::test_every_day_has_pinned_output"]
    for year, day in ((2025, 1), (2025, 12), (2026, 1), (2026, 2)):
        expected.extend(
            (
                f"tests/{year}/test_{day:02d}.py",
                f"tests/test_cli.py::test_run_prints_sample_answers[{year}-{day}]",
            )
        )
    assert shlex.split(result.stdout.splitlines()[-1]) == expected


@pytest.mark.usefixtures("repo")
@pytest.mark.parametrize(
    ("name", "reason"),
    [
        ("src/utils/io.py", "Shared utils"),
        ("tests/test_cli.py", "tests/test_cli.py"),
        ("pyproject.toml", "pyproject.toml"),
        ("uv.lock", "uv.lock"),
        ("unusual\nfile", r"unusual\nfile"),
    ],
)
def test_shared_or_unknown_change_widens_day_selection(name: str, reason: str) -> None:
    Path("src/2025/01/main.py").write_text("changed")
    path = Path(name)
    path.parent.mkdir(exist_ok=True)
    path.touch()
    result = _plan()
    assert result.returncode == 0, result.stderr
    assert reason in result.stdout
    assert result.stdout.splitlines()[-1] == PYTEST


@pytest.mark.usefixtures("repo")
def test_deleted_and_renamed_files_show_both_sides() -> None:
    _git("mv", "tests/2025/test_01.py", "tests/2025/test_02.py")
    Path("inputs/2026/12.sample.txt").unlink()
    result = _plan()
    assert result.returncode == 0, result.stderr
    assert "tests/2025/test_01.py" in result.stdout
    assert "2025/02" in result.stdout
    assert "inputs/2026/12.sample.txt" in result.stdout
    assert result.stdout.splitlines()[-1] == PYTEST


@pytest.mark.usefixtures("repo")
def test_clean_checkout_and_invalid_base_are_distinct() -> None:
    result = _plan()
    assert result.returncode == 0, result.stderr
    assert "No changes" in result.stdout
    assert result.stdout.splitlines()[-1] == PYTEST
    invalid = _plan("missing")
    assert invalid.returncode != 0
    assert PYTEST not in invalid.stdout


@pytest.mark.usefixtures("repo")
def test_ambiguous_base_requires_a_qualified_ref() -> None:
    Path("src/2025/01/main.py").write_text("committed")
    _git("commit", "-am", "change solution")
    _git("tag", "base")
    Path("tests/2026/test_01.py").write_text("unstaged")
    _git("config", "core.warnAmbiguousRefs", "false")

    ambiguous = _plan()
    assert ambiguous.returncode != 0, ambiguous.stdout
    assert PYTEST not in ambiguous.stdout
    qualified = _plan("refs/heads/base")
    assert qualified.returncode == 0, qualified.stderr
    assert "2025/01" in qualified.stdout
    assert "2026/01" in qualified.stdout
