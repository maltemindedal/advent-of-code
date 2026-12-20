# Advent of Code

Malte Mindedal's Python solutions to [Advent of Code](https://adventofcode.com/) puzzles, kept in one project across years.

Each puzzle day is a standalone script that parses its input, solves both parts and prints the answers. A small shared `utils` package locates and reads input files, and every day has tests that run on the sample input committed with it. The project is managed with [uv](https://docs.astral.sh/uv/), and CI tests it on Python 3.11 to 3.15 under strict ruff and ty checks. It currently contains days 1 to 12 for both 2025 and 2026.

## Quick start

Prerequisites: Git, Python 3.11 or later, and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/maltemindedal/advent-of-code.git
cd advent-of-code
uv sync --locked --all-groups
uv run --no-sync pytest
```

Run day 1 on its committed sample input:

```bash
uv run --no-sync python -c "import runpy; runpy.run_path('src/2025/01/main.py')['run']('sample')"
```

```text
Part 1: 3
Part 2: 6
```

## Usage

Save your own puzzle input as `inputs/<year>/<DD>.txt`, for example `inputs/2025/01.txt`, and run the day as a script:

```bash
uv run --no-sync python src/2025/01/main.py
```

```text
Part 1: <your answer>
Part 2: <your answer>
```

Git ignores real inputs; only `*.sample.txt` files are committed.

## Documentation

| Section | Contents |
| --- | --- |
| [Getting started](docs/getting-started.md) | Tutorial: from a fresh clone to an answer for your own input. |
| [How-to guides](docs/README.md#how-to-guides) | Running a day on any input; adding a day or a year. |
| [Reference](docs/README.md#reference) | Commands, configuration, the `utils` API, the day modules. |
| [Architecture](docs/architecture/overview.md) | How the parts fit together, and why. |

The full index is [docs/README.md](docs/README.md).

## Project structure

```text
src/             all code: one folder per year, one per day, plus the shared package
  2025/          src/2025/01/main.py to src/2025/12/main.py
  2026/          src/2026/01/main.py to src/2026/12/main.py
  utils/         shared package: input file I/O and typed z3 wrappers
inputs/          puzzle inputs by year; only <DD>.sample.txt files are tracked
tests/           pytest suite: per-day tests in tests/<year>/, plus utils and output tests
docs/            documentation
.github/         CI workflow and Dependabot configuration
.agents/         verify-advent-of-code, a skill for AI coding agents
.claude/         a symlink to that skill, which is where Claude Code loads skills from
AGENTS.md        guidelines for AI coding agents
CONTRIBUTING.md  checks and conventions for contributors
LICENSE          MIT License for the code
SECURITY.md      security policy and how to report a vulnerability
pyproject.toml   project metadata and tool configuration
uv.lock          locked dependency versions
```

## Contributing

Run `.agents/skills/verify-advent-of-code/scripts/verify.sh all` before a PR. It checks every day on its sample and always skips personal inputs. See [Contributing](CONTRIBUTING.md) for the checks CI runs and the conventions for commits and pull requests.

## License

The code is released under the [MIT License](LICENSE). This grant excludes third-party material, including the Advent of Code examples under `inputs/` and any copied examples in tests. See [fixture provenance](SECURITY.md#fixture-provenance) before contributing data. The [Code of Conduct](CODE_OF_CONDUCT.md#attribution) has its own license.
