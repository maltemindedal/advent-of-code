"""Print a suggested pytest command from the repository root, without loading solutions."""

from __future__ import annotations

import argparse
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

DAY_PATHS = (
    "src/{year}/{day}/main.py",
    "tests/{year}/test_{day}.py",
    "inputs/{year}/{day}.sample.txt",
)


def _git(*args: str) -> str:
    # Git can resolve an ambiguous name successfully while warning on stderr.
    result = subprocess.run(  # noqa: S603
        ["git", "--no-optional-locks", "-c", "core.warnAmbiguousRefs=true", *args],  # noqa: S607
        capture_output=True,
        check=False,
    )
    if result.stderr:
        sys.stderr.buffer.write(result.stderr)
    result.check_returncode()
    if result.stderr:
        raise ValueError("Check Git diagnostics and use a fully qualified ref.")
    return os.fsdecode(result.stdout)


def _changes(base: str) -> set[str]:
    if _git("rev-parse", "--show-prefix") != "\n":
        raise ValueError("Run from the repository root.")
    commit = _git("rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").strip()
    head = _git("rev-parse", "--verify", "HEAD").strip()
    bases = _git("merge-base", "--all", commit, head).splitlines()
    if len(bases) != 1:
        raise ValueError("Expected a single merge base.")
    print(f"Base {commit}, merge base {bases[0]}, HEAD {head}")

    # Keep the layers separate so an unstaged reversal cannot hide a staged change.
    diff = (
        "diff",
        "--name-only",
        "-z",
        "--no-renames",
        "--no-ext-diff",
        "--no-textconv",
        "--ignore-submodules=none",
    )
    paths = _git("ls-files", "--others", "--exclude-standard", "-z").split("\0")
    for revisions in ((bases[0], head), ("--cached", head), ()):
        paths.extend(_git(*diff, *revisions, "--").split("\0"))
    return set(paths) - {""}


def _day(path: str) -> tuple[str, str] | None:
    if match := re.search(r"/([1-9][0-9]{3})/(?:test_)?([0-9]{2})", path):
        year, day = str(match[1]), str(match[2])
        if any(path == template.format(year=year, day=day) for template in DAY_PATHS):
            return year, day
    return None


def _plan(paths: set[str]) -> None:
    reasons: set[str] = set()
    days: set[tuple[str, str]] = set()
    for path in paths:
        if day := _day(path):
            days.add(day)
        elif path.startswith("src/utils/"):
            reasons.add("Shared utils affect utility tests and their day consumers.")
        elif path.startswith("inputs/"):
            reasons.add("Unexpected input path. Check for private inputs before staging.")
        else:
            reasons.add(f"Shared, configuration or unmapped path: {path!a}")

    selectors = ["tests/test_cli.py::test_every_day_has_pinned_output"]
    for year, day in sorted(days):
        print(f"{year}/{day}: day tests and printed sample answers")
        for template in DAY_PATHS:
            path = Path(template.format(year=year, day=day))
            if not path.is_file() or path.is_symlink():
                reasons.add(f"Check missing, moved or linked file manually: {path}")
        selectors.extend(
            (
                f"tests/{year}/test_{day}.py",
                f"tests/test_cli.py::test_run_prints_sample_answers[{year}-{int(day)}]",
            )
        )

    if not paths:
        reasons.add("No changes found.")
    if reasons:
        for reason in sorted(reasons):
            print(reason)
        print("Full suite including utility, day, CLI and policy tests:")
        selectors.clear()
    print(shlex.join(["uv", "run", "--no-sync", "pytest", *selectors]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Integration ref, e.g. origin/main")
    args = parser.parse_args()
    print("Advisory only. No tests run. Keep the full pre-PR gate.")
    try:
        _plan(_changes(args.base))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Cannot plan: {error} Check the base and run the full gate.")


if __name__ == "__main__":
    main()
