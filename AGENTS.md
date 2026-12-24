# Advent of Code

Keep real puzzle inputs and session cookies out of checkouts and CI. Leave live solving, submissions and real-input runs to the owner. Only commit the example input. Confirm permission and provenance before copying anything. Do not copy other puzzle text. Prefer generated edge cases.

## Verify from the root

- Use `uv sync --locked --all-groups` once per worktree and after interpreter or dependency changes. Day scripts import `utils` through the editable install. Plain `uv run` can rewrite the lock.
- During edits run `uv run --no-sync pytest tests/2025/test_01.py` or use the unpadded day in `uv run --no-sync pytest 'tests/test_cli.py::test_run_prints_sample_answers[2025-7]'`.
- **Stage the reviewed sample before verification.** The policy test reads the index. Never force-add under `inputs/`. Review inline fixtures too.
- Run `.agents/skills/verify-advent-of-code/scripts/verify.sh all`. It checks every pinned sample. Report failures and skips. The owner-only input skip is expected.

## Day changes

- Follow [adding a day](docs/guides/adding-a-day.md). Keep `YEAR` and `DAY` aligned with the folder. They select the input. Update `EXPECTED_SAMPLE_OUTPUT` in `tests/test_cli.py`, the [day reference](docs/reference/day-modules.md) and README count. Explain changed answers independently.
- Only `run` prints. Pass tuning parameters as keyword defaults. Use frozen dataclasses, private helpers and descriptive `ValueError` exceptions. Keep `sys.modules` registration in the test loader for postponed annotations.
- Before optimizing, commit a naive reference test using `random.Random(20250928)` under `test(dayNN)`. Follow with `perf(dayNN)`. Report pre-existing unused public code.
- On 2025 samples day 8 prints 20 with 1000 pairs (40 needs 10), day 11 part 2 prints 0 and day 12 prints one solution. Preserve day 10's sentinel and day 12's large-region shortcut.

## Coordination

Use an isolated environment and one writer per day. Coordinate shared files. Review utilities, verification, workflow permissions and pins with the maintainer. Rerun after integration. Leave merging to the owner unless delegated.

Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the PR template. End commit bodies with `Verified:`, commands and test count. Update affected docs together. Date external facts or mark them `TODO(verify)`. Ruff checks Markdown Python fences.

Commit `uv.lock` with `pyproject.toml`. Check new strict ty rules on upgrades. Keep the tested Z3 floor and default release timing. Pair repo skills with relative Claude links.
