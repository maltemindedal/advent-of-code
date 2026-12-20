from __future__ import annotations

import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from tests._helpers import PROJECT_ROOT

VERIFY = PROJECT_ROOT / ".agents/skills/verify-advent-of-code/scripts/verify.sh"


def _probe(root: Path, artifacts: str = "") -> subprocess.CompletedProcess[str]:
    # cleanup exercises the evidence setup without running a day or nesting pytest.
    env = dict(os.environ, TMPDIR=str(root), VERIFY_RUN="", VERIFY_ARTIFACTS=artifacts)
    return subprocess.run(  # noqa: S603 - fixed repository script and subcommand
        [VERIFY, "cleanup"],
        cwd=PROJECT_ROOT,
        env=env,
        umask=0o022,
        capture_output=True,
        text=True,
        check=False,
    )


def test_concurrent_runs_create_separate_private_directories(tmp_path: Path) -> None:
    # Other tools (including macOS xcrun) may also write to TMPDIR.
    (tmp_path / "unrelated").touch()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for result in pool.map(_probe, [tmp_path, tmp_path]):
            assert result.returncode == 0, result.stderr
    directories = list(tmp_path.glob("advent-of-code-verify.*"))
    assert len(directories) == 2
    for directory in directories:
        assert directory.is_dir()
        assert directory.stat().st_mode & 0o777 == 0o700


def test_explicit_evidence_path_is_created_privately(tmp_path: Path) -> None:
    destination = tmp_path / "evidence"
    result = _probe(tmp_path, str(destination))
    assert result.returncode == 0, result.stderr
    assert destination.stat().st_mode & 0o777 == 0o700


def test_evidence_creation_failure_stops_verification(tmp_path: Path) -> None:
    blocked = tmp_path / "file"
    blocked.touch()
    for result in (_probe(blocked), _probe(tmp_path, str(blocked))):
        assert result.returncode != 0
        assert "RESULT: PASS" not in result.stdout


def _run_days(
    tmp_path: Path, pins: dict[tuple[int, int], str] | None, answer: str, exit_code: int
) -> subprocess.CompletedProcess[str]:
    # Exercise the actual verifier against one synthetic day without nesting pytest.
    git = shutil.which("git")
    assert git is not None
    env = {
        "PATH": os.environ["PATH"],
        "UV_CACHE_DIR": str(tmp_path / "cache"),
        "UV_OFFLINE": "1",
        "UV_PYTHON": sys.executable,
        "VERIFY_ARTIFACTS": str(tmp_path / "evidence"),
    }
    subprocess.run(  # noqa: S603 - resolved Git executable and fixed arguments
        [git, "init", "--quiet"], cwd=tmp_path, env=env, check=True
    )
    verify = shutil.copy2(VERIFY, tmp_path / "verify.sh")
    script = tmp_path / "src/2025/01/main.py"
    script.parent.mkdir(parents=True)
    script.write_text(
        f"def run(variant):\n    print({answer!r}, end='')\n    raise SystemExit({exit_code})\n",
        encoding="utf-8",
    )
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "__init__.py").touch()
    if pins is not None:
        (tests / "test_cli.py").write_text(f"EXPECTED_SAMPLE_OUTPUT = {pins!r}\n", encoding="utf-8")

    return subprocess.run(  # noqa: S603 - copy of the repository verifier
        [verify, "days"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


@pytest.mark.parametrize(
    ("pins", "answer", "exit_code", "passes"),
    [
        pytest.param({(2025, 1): "ok\n"}, "ok\n", 0, True, id="match"),
        pytest.param({(2025, 1): "ok\n"}, "ok", 0, False, id="missing-newline"),
        pytest.param({(2025, 1): "ok\n"}, "ok\n", 1, False, id="failed-day"),
        pytest.param({}, "<unpinned>", 0, False, id="missing-pin"),
        pytest.param(None, "", 0, False, id="failed-lookup"),
    ],
)
def test_days_requires_a_successful_run_and_pin_lookup(
    tmp_path: Path,
    pins: dict[tuple[int, int], str] | None,
    answer: str,
    exit_code: int,
    passes: bool,
) -> None:
    result = _run_days(tmp_path, pins, answer, exit_code)
    evidence = tmp_path / "evidence"
    assert (evidence / "day-2025-01.stdout").read_bytes() == answer.encode()
    assert (evidence / "day-2025-01.exit").read_text(encoding="utf-8").strip() == str(exit_code)
    assert result.returncode == (0 if passes else 1), result.stdout + result.stderr
    assert f"{int(passes)} of 1 days match" in result.stdout


@pytest.mark.parametrize("suffix", ["cmd", "exit", "expected"])
def test_days_fails_if_evidence_cannot_be_written(tmp_path: Path, suffix: str) -> None:
    (tmp_path / "evidence" / f"day-2025-01.{suffix}").mkdir(parents=True)
    result = _run_days(tmp_path, {(2025, 1): "ok\n"}, "ok\n", 0)
    assert result.returncode != 0
    assert "0 of 1 days match" in result.stdout
