#!/usr/bin/env bash
# Run the Advent of Code solutions the way the owner does, and keep the evidence.
# Usage: verify.sh <doctor|test|days|real|cleanup|all>
set -uo pipefail
umask 077

ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 1
cd "$ROOT" || exit 1

if [ -n "${VERIFY_ARTIFACTS:-}" ] || [ -n "${VERIFY_RUN:-}" ]; then
  ART="${VERIFY_ARTIFACTS:-/tmp/advent-of-code-verify/$VERIFY_RUN}"
  mkdir -p -- "$ART" || exit 1
else
  ART="$(mktemp -d "${TMPDIR:-/tmp}/advent-of-code-verify.XXXXXXXX")" || exit 1
fi

# run <name> <cmd...>: records command, stdout, stderr and exit code under $ART/<name>.*
run() {
  local name="$1"; shift
  printf '%q ' "$@" > "$ART/$name.cmd" || return 1
  echo >> "$ART/$name.cmd" || return 1
  "$@" > "$ART/$name.stdout" 2> "$ART/$name.stderr"
  local rc=$?
  echo "$rc" > "$ART/$name.exit" || return 1
  echo "[$name] exit=$rc  ($ART/$name.*)"
  return "$rc"
}

# gate <name> <cmd...>: a command that must exit 0
gate() {
  local name="$1"; shift
  if run "$name" "$@"; then echo "  PASS $name"; else echo "  FAIL $name (see $ART/$name.stdout/.stderr)"; FAILED=1; fi
}

FAILED=0
SKIPPED=0

doctor_common() {
  echo "artifacts: $ART"
  echo "repo: $ROOT @ $(git rev-parse --short HEAD) ($(git rev-parse --abbrev-ref HEAD))"
  command -v uv >/dev/null || { echo "  FAIL uv not on PATH (https://docs.astral.sh/uv/)"; return 1; }
  echo "  PASS uv $(uv --version | cut -d' ' -f2)"
}

result() {
  if [ "$FAILED" != 0 ]; then echo "RESULT: FAIL ($1)"; elif [ "$SKIPPED" != 0 ]; then echo "RESULT: PASS with SKIP ($1): skipped features are unverified"; else echo "RESULT: PASS ($1)"; fi
  exit "$FAILED"
}

doctor() {
  doctor_common || return 1
  run sync uv sync --locked --all-groups || { echo "  FAIL uv sync --locked --all-groups (stale uv.lock?)"; return 1; }
  local pv; pv="$(uv run --no-sync python -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
  if uv run --no-sync python -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then echo "  PASS python $pv >= 3.11"; else echo "  FAIL python $pv < 3.11"; return 1; fi
  echo "days: $(ls -d src/[0-9][0-9][0-9][0-9]/[0-9][0-9]/main.py 2>/dev/null | wc -l) day scripts"
}

# CI's steps in order.
test_gate() {
  gate pytest uv run --no-sync pytest -q
  local line; line="$(grep -E '[0-9]+ passed' "$ART/pytest.stdout" | tail -1)"; echo "  pytest: ${line:-no summary line}"
  gate lint uv run --no-sync ruff check .
  gate format uv run --no-sync ruff format --check .
  gate ty uv run --no-sync ty check
}

# Each day in its own process on its committed sample, compared byte for byte
# with the pinned EXPECTED_SAMPLE_OUTPUT in tests/test_cli.py.
days() {
  local f y d name rc total=0 bad=0
  for f in src/[0-9][0-9][0-9][0-9]/[0-9][0-9]/main.py; do
    y="${f#src/}"; y="${y%%/*}"; d="${f#src/*/}"; d="${d%%/*}"; name="day-$y-$d"; total=$((total + 1))
    run "$name" uv run --no-sync python -c "import runpy; runpy.run_path('$f')['run']('sample')"
    rc=$?
    if ! uv run --no-sync python -c "from tests.test_cli import EXPECTED_SAMPLE_OUTPUT as E; print(E[$y, ${d#0}], end='')" > "$ART/$name.expected"; then
      echo "  FAIL $y/$d could not load its pinned sample answers"
    elif [ "$rc" -ne 0 ]; then
      echo "  FAIL $y/$d (exit $rc; see $ART/$name.stderr)"
    elif cmp -s "$ART/$name.expected" "$ART/$name.stdout"; then
      echo "  PASS $y/$d prints its pinned sample answers"
      continue
    else
      echo "  FAIL $y/$d (diff $ART/$name.expected $ART/$name.stdout)"
    fi
    bad=$((bad + 1))
    FAILED=1
  done
  [ "$total" -gt 0 ] || { echo "  FAIL no day scripts found"; FAILED=1; }
  echo "  $((total - bad)) of $total days match"
}

skip_real() {
  echo "  SKIP real: $1"
  echo "$1" > "$ART/real.skip" || FAILED=1
  SKIPPED=1
}

# Owner-only smoke check. Never look for personal files in the default gate.
real() {
  local f y d inp n=0 missing=0
  for f in src/[0-9][0-9][0-9][0-9]/[0-9][0-9]/main.py; do
    y="${f#src/}"; y="${y%%/*}"; d="${f#src/*/}"; d="${d%%/*}"; inp="inputs/$y/$d.txt"
    if [ ! -f "$inp" ]; then
      missing=$((missing + 1))
      continue
    fi
    n=$((n + 1))
    gate "real-$y-$d" uv run --no-sync python "$f"
  done
  echo "  real: $n days attempted, $missing unavailable. Answers are unverified."
  if [ "$missing" -gt 0 ]; then
    skip_real "$missing days without real inputs"
  fi
}

cleanup() {
  # Nothing long-lived is started; evidence stays.
  echo "cleanup done; evidence kept in $ART"
}

case "${1:-}" in
  doctor) doctor || FAILED=1 ;;
  test) test_gate ;;
  days) days ;;
  real) real ;;
  cleanup) cleanup ;;
  all)
    if doctor; then
      test_gate
      days
      skip_real "owner-only check excluded from all"
    else
      FAILED=1
      echo "  doctor failed: not driving this checkout"
    fi
    cleanup ;;
  *) sed -n '2,3p' "$0"; exit 2 ;;
esac
result "$1"
