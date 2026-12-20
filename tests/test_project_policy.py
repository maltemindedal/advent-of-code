from __future__ import annotations

import ast
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from tests._helpers import PROJECT_ROOT, find_days


def _read(relative: str) -> str:
    return (PROJECT_ROOT / relative).read_text(encoding="utf-8")


def _git(root: Path, *args: str) -> bytes:
    git = shutil.which("git")
    assert git is not None, "Git is required to check tracked input paths"
    return subprocess.run(  # noqa: S603 - resolved Git executable and fixed arguments
        [git, *args], cwd=root, capture_output=True, check=True
    ).stdout


def _check_samples(root: Path, days: list[tuple[int, int]]) -> None:
    expected = {f"inputs/{year}/{day:02d}.sample.txt".encode() for year, day in days}
    tracked: set[bytes] = set()
    for entry in _git(root, "ls-files", "--stage", "-z", "--", "inputs/").split(b"\0"):
        if not entry:
            continue
        metadata, path = entry.split(b"\t", 1)
        mode, _, stage = metadata.split()
        assert mode in {b"100644", b"100755"}, f"Expected a regular file: {path!r}"
        assert stage == b"0", f"Unresolved input conflict: {path!r}"
        tracked.add(path)
    assert tracked == expected, "Stage exactly one sample per day and no other inputs"


@pytest.mark.requirement(id="DATA-01")
def test_only_day_samples_are_tracked_under_inputs() -> None:
    _check_samples(PROJECT_ROOT, find_days())


@pytest.mark.parametrize("case", ["missing", "extra", "symlink"])
def test_rejects_invalid_sample_index(
    tmp_path: Path, case: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A caller running verification from a Git hook may have exported its own index.
    for variable in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        monkeypatch.delenv(variable, raising=False)
    _git(tmp_path, "init", "--quiet")
    sample = tmp_path / "inputs/2025/01.sample.txt"
    sample.parent.mkdir(parents=True)
    if case == "symlink":
        sample.symlink_to("elsewhere")
    elif case == "extra":
        sample.touch()
        (sample.parent / "extra.sample.txt").touch()
    if case != "missing":
        _git(tmp_path, "add", "inputs/")
    with pytest.raises(AssertionError, match=r"regular file|exactly one sample"):
        _check_samples(tmp_path, [(2025, 1)])


def test_every_day_has_a_test_module() -> None:
    for year, day in find_days():
        test = PROJECT_ROOT / f"tests/{year}/test_{day:02d}.py"
        assert not test.is_symlink(), test
        assert test.is_file(), test


def test_day_imports_use_only_stdlib_and_utils() -> None:
    for year, day in find_days():
        script = PROJECT_ROOT / f"src/{year}/{day:02d}/main.py"
        for node in ast.walk(ast.parse(script.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                assert node.level == 0, script
                assert node.module is not None, script
                modules = [node.module]
            else:
                continue
            for module in modules:
                name = module.split(".")[0]
                assert name == "utils" or name in sys.stdlib_module_names, (script, module)


def test_z3_floor_stays_at_the_oldest_verified_version() -> None:
    dependencies = tomllib.loads(_read("pyproject.toml"))["project"]["dependencies"]
    assert "z3-solver>=4.12.4" in dependencies, (
        "Keep the z3-solver floor at >=4.12.4 (the suite passes on 4.12.4.0). "
        "Dependabot raises it with each bump: restore the specifier in pyproject.toml, "
        "run `uv lock`, and keep the new locked version."
    )


def test_dependabot_sets_no_cooldown() -> None:
    assert "cooldown" not in _read(".github/dependabot.yml"), (
        "The owner removed the Dependabot cooldown in b9f512f: leave release timing "
        "to Dependabot's default and delete the cooldown block."
    )


def test_uv_sets_no_release_age_rule() -> None:
    assert "exclude-newer" not in _read("pyproject.toml"), (
        "No release-age rule for uv (b9f512f): delete `exclude-newer` from pyproject.toml "
        "and run `uv lock`."
    )
