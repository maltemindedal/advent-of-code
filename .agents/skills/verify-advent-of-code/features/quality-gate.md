# Pre-PR gate

## Sub-features

- `pytest`, `ruff check`, `ruff format --check` (also fenced python blocks in Markdown), and `ty check`, in CI's order.
- `tests/test_cli.py` executes 2026 days 6 and 7 in temporary trees. A generated grid locates light 2026 at `40,48`. Synthetic instructions put SHOVEL at `3,5` and X at `2,4`. Both scripts must report missing inputs in an empty tree.
- `tests/test_project_policy.py` checks the Git index. Stage one regular `inputs/<year>/<DD>.sample.txt` per day and no other inputs. Review content separately before pushing.
- `tests/test_verify.py` runs concurrent `cleanup` probes to check private evidence directories and verifies that creation failures stop the script.

## How to get to it (user POV)

The gate in `AGENTS.md`. CI runs it on Python 3.11 to 3.15.

## Driving it with verify.sh

`verify.sh test`. Every step must exit 0. The pytest summary line is printed.
To repeat the CLI and policy tests after setup, run `uv run --no-sync pytest tests/test_cli.py tests/test_project_policy.py`.

## Gotchas

- Locally only the `.venv` interpreter runs.
