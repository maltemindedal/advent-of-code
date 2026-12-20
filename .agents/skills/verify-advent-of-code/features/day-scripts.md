# Day scripts on samples

## Sub-features

- `run("sample")` for every `src/<year>/<DD>/main.py`, with exact output including line endings.

## How to get to it (user POV)

`uv run --no-sync python -c "import runpy; runpy.run_path('src/2025/01/main.py')['run']('sample')"`

## Driving it with verify.sh

`verify.sh days`. Every day must exit 0 and print its pinned
`EXPECTED_SAMPLE_OUTPUT` byte for byte. The lookup must also succeed. If it fails, check the traceback and the `(year, day)` key in `tests/test_cli.py`.

## Gotchas

- In 2025, day 8 prints `Part 1: 20` and day 11 prints `Part 2: 0`. Both 2025 and 2026 day 12 print one `Solution:` line.
- The 2026 day 7 sample locates SHOVEL twice. The [synthetic CLI test](quality-gate.md) exercises the default X target.
