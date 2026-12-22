# Configuration reference

Every configuration file and key in the repository, with its value and effect.

The solutions read no environment variables and no configuration files at runtime. Their only runtime input is puzzle files under `inputs/`, whose naming rules are in [API reference: input file layout](api.md#input-file-layout).

## `pyproject.toml`

### `[project]`

| Key | Value | Effect |
| --- | --- | --- |
| `name` | `"advent-of-code"` | Distribution name of the editable install. |
| `version` | `"1.0.0"` | Package version in the install metadata. No code reads it. |
| `license` | `"MIT"` | SPDX license expression, written to the install metadata as `License-Expression`. |
| `license-files` | `["LICENSE"]` | Bundles `LICENSE` into the built wheel. |
| `requires-python` | `">=3.11"` | Lowest supported Python. ty assumes this floor when type-checking. |
| `dependencies` | `z3-solver` with a tested lower bound | The only runtime dependency, used by `utils.z3_helpers` (2025 day 10). |

### `[build-system]` and `[tool.hatch.build.targets.wheel]`

| Key | Value | Effect |
| --- | --- | --- |
| `build-system.requires` | Exact Hatchling pin | Build backend for the editable install. The backend is resolved separately from `uv.lock`. |
| `build-system.build-backend` | `"hatchling.build"` | Same. |
| `tool.hatch.build.targets.wheel.packages` | `["src/utils"]` | `utils` is the only package in the built wheel, installed as top-level `utils`. Because it sits under `src/`, the editable install puts `src/` on `sys.path`, which is how day scripts import it. The year folders and `tests/` are not packaged. |

### `[tool.uv]`

| Key | Value | Effect |
| --- | --- | --- |
| `package` | `true` | `uv sync` installs the project itself in editable mode, which puts `src/` on `sys.path`. |

No `required-version` is set, so uv does not enforce a minimum uv version.

### `[dependency-groups]`

| Group | Members |
| --- | --- |
| `dev` | `pytest`, `ruff`, `ty` |

`pyproject.toml` holds each floor and `uv.lock` holds each locked version; this page copies neither, because Dependabot changes them weekly. To list the locked versions of the direct dependencies, run `uv tree --depth 1 --frozen`.

The `ty` floor names the release this tree was last type-checked against. With `rules.all = "error"`, an upgrade can expose new diagnostics. Read the changelog and sync the updated lockfile with `uv sync --locked --all-groups`. Check that `uv run --no-sync ty --version` matches the proposed floor, then run `uv run --no-sync ty check`. Fix any diagnostics before merging the new floor.

### `[tool.pytest]`

| Key | Value | Effect |
| --- | --- | --- |
| `strict` | `true` | Enables `strict_config`, `strict_markers`, `strict_xfail` and `strict_parametrization_ids`: config warnings, unregistered markers, unexpectedly passing `xfail` tests and duplicate parametrize IDs are errors. |
| `markers` | `requirement(id)` | Connects stable contract IDs to executable tests. See [the command reference](cli.md#contract-checks). |
| `filterwarnings` | `["error"]` | Every warning raised during a test fails it. |
| `addopts` | `["--import-mode=importlib"]` | Each test file gets a module name derived from its path, so `tests/2025/test_01.py` and `tests/2026/test_01.py` can coexist. |
| `pythonpath` | `[".", "src"]` | Adds the repository root and `src/` to `sys.path`, so tests can import `tests._helpers` and `utils`. |
| `testpaths` | `["tests"]` | A bare `pytest` collects only `tests/`. |

### `[tool.ruff]`

| Key | Value | Effect |
| --- | --- | --- |
| `line-length` | `100` | Maximum line length for the formatter and for `E501`. |
| `target-version` | `"py311"` | Lint and format for Python 3.11 syntax. |
| `lint.select` | `ANN`, `B`, `BLE`, `C4`, `E`, `F`, `I`, `ISC`, `PGH`, `PIE`, `PLE`, `PLW`, `PT`, `PTH`, `RUF`, `S`, `T10`, `UP`, `W` | Enabled rule families. `ANN` requires annotations on every function's parameters and return type. |
| `lint.ignore` | `["PLW2901"]` | Allows reassigning a loop variable, for example `line = line.strip()`, the parsing idiom the solutions use. |
| `lint.isort.required-imports` | `["from __future__ import annotations"]` | `I002` fails any `.py` file that lacks this import. |
| `lint.per-file-ignores` | `"tests/**" = ["S101", "S311"]`, `"**/__init__.py" = ["I002"]` | Tests may use plain `assert` and the non-cryptographic `random` module. `__init__.py` files need no `from __future__` import. |
| `format.quote-style` | `"double"` | Formatter uses double quotes. |
| `format.indent-style` | `"space"` | Formatter indents with spaces. |

ruff 0.16 includes Markdown files when formatting and reformats their fenced `python` code blocks.

### `[tool.ty]`

| Key | Value | Effect |
| --- | --- | --- |
| `analysis.respect-type-ignore-comments` | `false` | `# type: ignore` comments suppress nothing. The only suppression is `# ty: ignore[<rule>]`, and ty reports one that no longer suppresses anything. |
| `rules.all` | `"error"` | Every ty rule is enabled at error severity. |

## `.gitignore`

| Pattern | Effect |
| --- | --- |
| `inputs/**`, `!inputs/**/`, `!inputs/**/*.sample.txt` | Everything under `inputs/` is ignored except files ending in `.sample.txt`. Real inputs (`01.txt`) and any other variant (`01.example.txt`) stay local. |
| `.env`, `.env.*`, `!.env.example` | Local secret files, such as an Advent of Code session cookie, are ignored. `.env.example` stays trackable. No code in the repository reads `.env`. |
| `__pycache__/`, `*.py[cod]`, `.venv/`, `.uv/`, `build/`, `dist/`, `*.egg-info/`, `.coverage`, `htmlcov/`, `.pytest_cache/`, `.ruff_cache/`, `.vscode/`, `.idea/` | Build, cache, virtual environment and editor files. |

## `.editorconfig`

| Section | Settings |
| --- | --- |
| `[*]` | 4-space indentation, UTF-8, trim trailing whitespace, final newline. |
| `[*.md]` | No maximum line length; trailing whitespace is kept. |

## `.github/workflows/ci.yml`

| Setting | Value |
| --- | --- |
| Triggers | Pushes to `main`; every pull request. |
| Token permissions | `contents: read`. Checkout runs with `persist-credentials: false`. |
| Concurrency | Group by workflow, event and PR number or run ID. New commits cancel older runs of the same PR. Forks sharing a branch name and individual main pushes stay separate. |
| Runner | `ubuntu-24.04`, 15-minute timeout per job. |
| Matrix | Python `3.11`, `3.12`, `3.13`, `3.14`, `3.15`, with `fail-fast: false`. |
| Environment | `UV_PYTHON` is set to the matrix Python, so uv uses the interpreter that `actions/setup-python` installed. |
| Actions | `actions/checkout`, `actions/setup-python` and `astral-sh/setup-uv` (uv cache enabled and pruned), each pinned by commit SHA. |
| Steps | Run the [common gate](cli.md#summary). One matrix job also runs the sample sweep with `PYTHONPATH` unset. |

The [workflow](../../.github/workflows/ci.yml) pins uv separately from the setup action. Verify tool updates in a fresh environment. Local uv remains unconstrained. When changing the matrix, coordinate the [required checks on main](https://github.com/maltemindedal/advent-of-code/rules/30053941) with the job names, keeping the sample sweep on one supported interpreter. The ruleset requires a PR and up-to-date Python jobs from GitHub Actions (checked 2026-12-20).

## `.github/dependabot.yml`

| Ecosystem | Schedule | `versioning-strategy` |
| --- | --- | --- |
| `uv` (updates `uv.lock`) | Weekly | `increase-if-necessary` |
| `github-actions` (updates the pinned SHAs and their version comments) | Weekly | not set |

`increase-if-necessary` leaves a `pyproject.toml` requirement unchanged when it already allows the new release, and only updates `uv.lock`. Without it, Dependabot raised the `z3-solver` minimum to the locked version on each bump (`0d3ddba`, `942388f`), and it raises the dev-tool floors the same way. Dependabot's `uv` updater is the Python `RequirementsUpdater`, which returns a `pyproject.toml` requirement unchanged under this strategy when the new version already satisfies it (`uv/lib/dependabot/uv/update_checker/requirements_updater.rb` and `python/lib/dependabot/python/update_checker/requirements_updater.rb` in `dependabot/dependabot-core` at `main`, checked 2026-11-12). That code still bumps requirements it classes as `dev-dependencies`, so the dev-tool floors may keep rising. `tests/test_project_policy.py` fails if the `z3-solver` floor rises anyway.

Neither entry sets `cooldown`, so Dependabot applies its own default cooldown to version updates. That default is GitHub's to change; it is currently 3 days after a release before it is proposed (per the [Dependabot options reference](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference), checked 2026-10-06). Security updates are never delayed.
