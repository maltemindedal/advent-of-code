# Day scripts on real inputs (owner only)

## Sub-features

- `run()` with no variant reads `inputs/<year>/<DD>.txt`.

## How to get to it (user POV)

The owner saves a real input locally (git-ignored) and runs the day.

## Driving it with verify.sh

`verify.sh all` records a skip without checking for personal files.
Only the owner should run `verify.sh real`. It launches each available script
directly, checks its exit status and reports attempted and unavailable days.
Any missing inputs count as a skip. Any script failure fails the check.
Answers remain unverified. Keep the captured output private.

## Gotchas

- Never commit real inputs or `git add -f` under `inputs/`. No expected real answers exist in the repo.
