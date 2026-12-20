---
name: verify-advent-of-code
description: Verify the Advent of Code solutions by running CI's gate and every `src/<year>/<DD>/main.py` in its own process on its committed sample, compared byte for byte with the answers pinned in tests/test_cli.py. Use after changing a day, src/utils/, tests, the lockfile or tooling config.
---

# verify-advent-of-code

The surface is one standalone script per day, `src/<year>/<DD>/main.py`, whose
`run(variant)` reads `inputs/<year>/<DD>[.<variant>].txt` and prints the
answers pinned in `tests/test_cli.py` for the sample. There is no app to keep alive:
launch means `uv sync --locked --all-groups`, and each drive is one Python
process per day, started from the repo root through uv (a bare `python` cannot
import `utils`).

## Launch

```bash
.agents/skills/verify-advent-of-code/scripts/verify.sh doctor
```

Ready means the sync exited 0 and Python is at least 3.11. Doctor also counts
the day scripts.

## Doctor

`verify.sh doctor` checks uv, syncs `.venv` as CI does and checks the
interpreter. `all` stops if it fails.

## Drive

```bash
.agents/skills/verify-advent-of-code/scripts/verify.sh test   # pytest, ruff check, ruff format --check, ty (CI order)
.agents/skills/verify-advent-of-code/scripts/verify.sh days   # every day on its sample vs EXPECTED_SAMPLE_OUTPUT
.agents/skills/verify-advent-of-code/scripts/verify.sh all    # doctor, test, days, cleanup
```

`days` runs `runpy.run_path('src/<year>/<DD>/main.py')['run']('sample')` in a new
process per day and compares its stdout with that day's entry in
`EXPECTED_SAMPLE_OUTPUT`. A missing entry or an error loading the table fails the check even if the script prints nothing.

`test` runs both sample-specific scripts on synthetic default inputs and checks the exact set of regular samples in the Git index. `all` always skips personal inputs without looking for them.
Expect `real.skip` and `RESULT: PASS with SKIP (all)` on success.
Leave the separate [real input smoke check](features/real-inputs.md) to the owner.

## Evidence

Each invocation creates a private directory with `mktemp -d` under `TMPDIR`
(default `/tmp`). The verifier uses `umask 077` and stops if creation fails.
For related steps you can set `VERIFY_ARTIFACTS` to a private path or
`VERIFY_RUN` to reuse `/tmp/advent-of-code-verify/<run-id>/`. Existing
permissions stay unchanged. Give concurrent runs separate directories.

Each step leaves `<name>.cmd`, `.stdout`, `.stderr` and `.exit`. A failure to create a command record or save its exit status fails verification.
Each day also gets `day-<year>-<DD>.expected` next to its
stdout, so `diff` shows any mismatch. Quote the `RESULT:` line, the pytest
summary and `N of M days match`.

## Cleanup

`verify.sh cleanup` starts nothing and deletes nothing. Evidence stays.

## Feature map

See [features/README.md](features/README.md).
