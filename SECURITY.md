# Security policy

## Supported versions

The project has no releases. Only the latest commit on `main` is supported, and fixes land there.

## Scope

The solutions run locally: each one reads an input file under `inputs/` and prints its answers. The day scripts make no network calls. Development tools and CI download dependencies.

In scope:

- The code in this repository: the day modules, `src/utils/` and `tests/`.
- The CI workflow and Dependabot configuration under `.github/`.
- A secret, credential or real puzzle input committed by mistake.

A vulnerability in a dependency such as `z3-solver`, `pytest`, `ruff` or `ty` belongs with that project. Report it here as well if this repository uses the affected code in a way that exposes it.

## Fixture provenance

The [publisher's guidance](https://adventofcode.com/about) asks people to link to puzzles, avoid redistributing puzzle material and solve puzzles themselves (checked 2026-12-20). Keep agent work focused on tooling, review, tests and maintenance. Leave live participation and submissions to the owner.

The committed `inputs/*/*.sample.txt` files are existing puzzle examples. Inline examples also need review, including `tests/2025/test_08.py`, `tests/2025/test_09.py`, `tests/2026/test_04.py` and `tests/2026/test_09.py`. TODO(verify) Confirm permission or another basis for continued distribution with the maintainer. The code license does not grant rights to third-party material.

Before adding a copied example, record its source and permission in the PR. If unresolved, link to the puzzle and discuss an independently written fixture with the maintainer. Use synthetic data for new regression cases. Coordinate replacements and expected answers together. Never use personal input as a fixture.

## Private workspaces and incidents

- Run untrusted changes in an isolated clone without personal inputs, secrets or access to other checkouts. Worktrees share Git metadata. Review changes to CI, dependency files and verification scripts before running them with credentials.
- Review staged content before pushing. The policy test can reject wrong names and symlinks, but cannot recognize private content renamed as a sample. Redact input fragments and local paths from reports. Keep evidence private and delete it when investigation ends.
- If sensitive data is published, stop further pushes, revoke exposed credentials immediately and report privately. Identify affected commits, logs, artifacts and forks. Coordinate removal with the maintainer before rewriting history. See [GitHub's removal guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) (checked 2026-12-20).

## Reporting a vulnerability

Do not open a public issue or pull request. Report it privately: on the repository's **Security** tab, choose **Report a vulnerability**, or go directly to the [new advisory form](https://github.com/maltemindedal/advent-of-code/security/advisories/new).

Include:

- the affected file, commit or dependency;
- steps to reproduce;
- what an attacker could do with it.
