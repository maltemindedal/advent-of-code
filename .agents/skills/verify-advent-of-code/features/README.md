# Advent of Code feature map

| Feature | File | verify.sh step |
| --- | --- | --- |
| Pre-PR gate, synthetic CLI tests and tracked input policy | [quality-gate.md](quality-gate.md) | `test`, `all` |
| Day scripts on samples | [day-scripts.md](day-scripts.md) | `days`, `all` |
| Owner-only smoke check | [real-inputs.md](real-inputs.md) | `real` (always skipped by `all`) |
