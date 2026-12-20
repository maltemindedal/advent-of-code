from __future__ import annotations

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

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
