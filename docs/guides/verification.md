# Verify a change

## Choose tests during edits

From the root of a trusted clone, check `git status`, `git diff --cached` and
`git worktree list`. Give concurrent tasks separate worktrees, inputs and
`.venv` directories. Check for an ongoing install and environment overrides
that point elsewhere. When the install is missing, stale or the interpreter,
`pyproject.toml` or `uv.lock` changed, run `uv sync --locked --all-groups`
before the first check. Reuse that environment between edits.

Run the read-only planner before and after edits, using the current integration
ref available locally. It prints a suggestion and runs no tests.

```bash
uv run --no-sync python -I -S tests/plan.py origin/main
```

It combines the branch diff from the merge base with staged, unstaged and
non-ignored untracked paths. It considers both sides of moves. Check the
printed revisions. Git errors or warnings stop the plan. Resolve the cause
and rerun with a full ref such as `refs/remotes/origin/main`. Never treat a failed plan as clean.

A day module, its test or its sample selects the day tests, the CLI pin
inventory and the matching printed output. For example, run this for 2025 day 7:

```bash
uv run --no-sync pytest tests/test_cli.py::test_every_day_has_pinned_output tests/2025/test_07.py 'tests/test_cli.py::test_run_prints_sample_answers[2025-7]'
```

Check the [architecture](../architecture/overview.md) and actual imports.
Shared changes widen to all pytest tests, including `tests/test_io.py`,
`tests/test_z3_helpers.py`, their day consumers and the CLI pins. Configuration,
unmapped paths, missing day files and clean trees also suggest full pytest.
Inspect deletions manually. A missing test can disappear from collection.
If a selector is absent, check the [day layout and pins](adding-a-day.md)
and run full pytest. Review suggestions before running them.

## Prove the behaviour

For fixes, reproduce the specific symptom on the clean base, then run the
same command with identical data and defaults on the change. For example,
use an unused synthetic [input variant](running-a-day.md#run-against-another-input-file)
in each worktree and compare the expected answers, stdout, stderr and status.

```bash
uv run --no-sync python -c "import runpy; runpy.run_path('src/2025/07/main.py')['run']('edge-case')"
```

Add a regression test. A setup error or skip leaves the result unproven.
Keep private inputs local. Commit only the puzzle example as a sample.

For speed changes, first pin equivalent answers with a naive reference and
seeded cases as in `tests/2025/test_08.py`. Alternate warmed base and candidate
runs with `uv run --no-sync python -m timeit` on identical fixtures, hardware,
Python, flags and cache conditions. Keep the commands, sizes, raw timings,
medians and spread. Report noise and costs outside the timed section.

## Before a PR

Run the complete [CI commands](../../CONTRIBUTING.md#checks) and exercise the
changed command directly. Keep pytest's cache and last-failed history enabled.
Inspect `uv run --no-sync pytest --cache-show` for context. Rerun affected tests
fresh. When results conflict, compare revisions, environment, tool versions,
flags, lockfile and uv sync diagnostics before repairing a specific cache entry.
Reused downloads or an unchanged install tell you nothing about test results.

For per-day evidence, run the existing verifier in a sample-only checkout:

```bash
export VERIFY_ARTIFACTS="$(mktemp -d)"
.agents/skills/verify-advent-of-code/scripts/verify.sh all
```

Check that the directory was created and use a new one per run. Keep the
transcript, exit status, raw streams, counts, skips and sample comparisons.
The verifier uses `pytest -q` and also runs any available real inputs, checking
only their exit status. Missing real inputs leave those runs unverified.
Local checks cover one interpreter. Keep the full CI matrix.

Give a fresh independent reviewer the issue, exact base and head, full diff
including additions and secret-free raw logs. Ask them to repeat decisive
checks and challenge changed pins, malformed inputs, missing days, skips
and cache assumptions. Reproduce findings, repeat review after substantial
fixes and report the evidence and remaining gaps in the PR.
