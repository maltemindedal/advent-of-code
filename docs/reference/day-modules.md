# Day modules reference

The layout every solution module follows, and an index of the functions each day exposes. To create a new module, follow [Adding a day](../guides/adding-a-day.md).

## Module layout

Each puzzle day is one file, `src/<year>/<DD>/main.py`, for example `src/2025/01/main.py`. The year and day folders are plain directories, not Python packages. Their names are not valid identifiers, so `import 2025.01.main` is a syntax error; load a module by file path instead (see [Running a day](../guides/running-a-day.md#call-the-functions-from-python)).

Every module defines:

| Name | Signature | Purpose |
| --- | --- | --- |
| `YEAR` | `int` | Puzzle year, passed to `read_input_lines`. Must match the year folder; `tests/test_cli.py` checks it. |
| `DAY` | `int` | Puzzle day, passed to `read_input_lines`. Must match the day folder; `tests/test_cli.py` checks it. |
| `parse_input` | `(lines) -> <parsed>` | Turns input lines into the day's data structure. 2025 day 7 uses raw lines. |
| `part1` | `(<parsed>, ...) -> int \| str` | Answer to part 1. |
| `part2` | `(<parsed>, ...) -> int \| str` | Answer to part 2. |
| `run` | `(variant: str \| None = None) -> None` | Reads `inputs/<YEAR>/<DD>[.<variant>].txt` with `read_input_lines`, parses it and prints the answers. |

A module run as a script calls `run()` with no arguments, so it always reads the real input.

`run` prints exactly two lines, `Part 1: <answer>` and `Part 2: <answer>`. Day 12 in both years is the exception: it prints one line, `Solution: <answer>`. `tests/test_cli.py` pins this output for every day.

Names starting with `_` are internal helpers.

## 2025 entry points

| Day | `parse_input` returns | `part1` | `part2` |
| --- | --- | --- | --- |
| 1 | `list[Rotation]` (each rotation is `L` or `R` followed by an unsigned decimal click count) | `(rotations, start=50)` | `(rotations, start=50)` |
| 2 | `list[IdRange]` | `(ranges)` | `(ranges)` |
| 3 | `list[str]` | `(banks)` | `(banks)` |
| 4 | `list[str]` (rows containing only `@` and `.`, with equal widths) | `(grid)` | `(grid)` |
| 5 | `tuple[list[IdRange], list[int]]` | `(ranges, available_ids)` | `(ranges, available_ids=None)`: `available_ids` does not affect the result |
| 6 | `list[Problem]` (both reading orders require exactly one `+` or `*` per problem) | `(problems)` | `(lines)`: takes the raw input lines and parses them with `parse_input_columns` |
| 7 | No `parse_input`. Both parts require exactly one `S` and only `.` or `^` elsewhere. Short rows are padded with `.`. | `(lines)` | `(lines)` |
| 8 | `list[Point3D]` | `(points, pairs_to_connect=1000)` | `(points)` |
| 9 | `list[Point]` | `(points)` | `(points)` counts whole tiles. The polygon sweep uses exact half-tile coordinates so large translations preserve the area. |
| 10 | `list[Machine]`. Each line contains a light diagram, one or more buttons and an optional target list. Indices and targets are nonnegative integers. Each index must refer to a light or counter. | `(machines)` searches reachable light patterns breadth-first for the fewest presses. An unreachable pattern raises `ValueError`. | `(machines)`: solved with `utils.z3_helpers`. Infeasible machines contribute `INF`. Inconclusive checks raise `ValueError` |
| 11 | `Graph` (`dict[str, list[str]]`). Each nonblank line has one source name, a colon and zero or more target names. Duplicate sources raise `ValueError`. | `(graph, start="you", end="out")` | `(graph, start="svr", end="out", required=("dac", "fft"))`. Part 2 treats `required` as a set, which may include the endpoints. Both parts count in topological order without recursion. An unreachable end gives zero. Otherwise a cycle reachable from the start raises `ValueError`. |
| 12 | `ParsedInput`. Shape IDs must be unique and consecutive starting at zero. Each grid must be rectangular, use only `.` and `#`, and contain at least one `#`. | `(parsed)` | `(parsed)`: returns the same value as `part1` |

`parse_input` accepts `list[str]` on days 1 to 9 and any `Iterable[str]` on days 10 to 12.

## 2025 sample output

What `run("sample")` prints for each day, as pinned in `tests/test_cli.py`:

| Day | Output | Note |
| --- | --- | --- |
| 1 | `Part 1: 3` / `Part 2: 6` | |
| 2 | `Part 1: 1227775554` / `Part 2: 4174379265` | |
| 3 | `Part 1: 357` / `Part 2: 3121910778619` | |
| 4 | `Part 1: 13` / `Part 2: 43` | |
| 5 | `Part 1: 3` / `Part 2: 14` | |
| 6 | `Part 1: 4277556` / `Part 2: 3263827` | |
| 7 | `Part 1: 21` / `Part 2: 40` | |
| 8 | `Part 1: 20` / `Part 2: 25272` | `run` uses the default 1000 pairs. The puzzle's example answer, 40, comes from `part1(points, pairs_to_connect=10)`. |
| 9 | `Part 1: 50` / `Part 2: 24` | |
| 10 | `Part 1: 7` / `Part 2: 33` | |
| 11 | `Part 1: 5` / `Part 2: 0` | The sample is the part 1 example and has no `svr` node, so part 2 finds no paths. |
| 12 | `Solution: 2` | Single line; see [Module layout](#module-layout). |

## 2026 entry points

| Day | `parse_input` returns | `part1` | `part2` |
| --- | --- | --- | --- |
| 1 | `list[int]` | `(ids, top=3)` multiplies the most common IDs. Both parts raise `ValueError` if `top` is below 1, exceeds the distinct ID count or splits a tie. | `(ids, top=3)` multiplies the least common IDs. |
| 2 | `str` (the program; raises `ValueError` on a colour outside `roygbv` or an empty input) | `(program)`: total distance from a red waypoint to the next waypoint of each colour in turn | `(program)`: total distance when each move greedily uses the remaining colour that travels furthest |
| 3 | `list[frozenset[int]]` (the tree columns in each row; raises `ValueError` on a cell other than `#` or `.`, ragged rows or an empty input) | `(trees)`: number of grid-aligned squares with a tree at all four corners | `(trees)`: number of squares at any rotation with a tree at all four corners |
| 4 | `list[str]` (the barcodes; raises `ValueError` on a character outside `roygbv?` or an empty input) | `(barcodes)`: sum of the fewest instructions that reprint each barcode | `(barcodes)`: fewest instructions that reprint all the lines joined as one barcode |
| 5 | `list[Button]` (the buttons in input order; raises `ValueError` on an unknown button, `[/0]`, text outside `[...]` or an empty input) | `(buttons, presses=3)`: sum of the distinct values reachable from 0 in at most `presses` presses | `(buttons, max_value=9999)`: sum of the distinct values reachable in any number of presses, where a press past `max_value` does nothing |
| 6 | `dict[int, set[int]]` (each light's neighbours, both directions; raises `ValueError` on a line not shaped `<id>-<id>,...`, a light wired to itself or an empty input) | `(neighbours)`: ID of the light in the middle of the grid; raises `ValueError` when the grid has an even side | `(neighbours, anchors=ANCHORS, target=TARGET)`: `"x,y"` coordinates of light `target` once the grid is flipped and rotated onto `anchors` (lights 1, 2 and 3 at 47,30, 29,59 and 56,35; target 2026) |
| 7 | `list[Instruction]` (the location instructions in input order; raises `ValueError` on a line not shaped `<name> is at <x>,<y>`, `<name> is <+dx>,<+dy> from <name>` or `<name> is between <name> and <name>`, a location described from itself or an empty input) | `(instructions, target="SHOVEL")`: `"x,y"` coordinates of `target`; raises `ValueError` when the instructions do not pin it down or put it between whole coordinates | `(instructions, target="X")`: the same for the giant X, which no chain of instructions reaches from a given location |
| 8 | `Parameters` (seed, 1-based password start and length; raises `ValueError` on a line not shaped `Seed: <letters>`, `Password start: <n>` or `Password length: <n>`, a repeated or missing field, or a start or length below 1) | `(parameters)`: the `length` letters of the extended string from letter `start` | `(parameters, shift=100_000_000_000_000)`: the same with `shift` added to the start. A shifted start below 1 raises `ValueError` |
| 9 | `list[str]`. Parsing trims rows and skips blank lines. Direct calls take the board as given. Both raise `ValueError` for empty or ragged boards or tiles outside `#.\|-F7LJ`. | `(board)`: microseconds to print every trace that is given or deduced by `repair` | `(board)`: microseconds to print the board once `close_loop` has repaired every trace into one loop |
| 10 | `list[Region]` (the regions between blank lines, each with its rows, robots and shelters; raises `ValueError` on a tile outside `#.@S`, a region with fewer shelters than robots or an empty input) | `(regions)`: product over regions of `fewest_instructions` | `(regions)`: product over regions of `fewest_broadcasts` |
| 11 | `list[Instruction]` (in program order, raises `ValueError` for an invalid instruction or an empty program) | `(instructions, item=2026)` returns the final accumulator starting from `item` | `(instructions, target=2026)` counts all integer location IDs that produce `target`. It works backwards while each step has one possible input, returns zero if none exists and counts by ranges over the remaining prefix when two inputs are possible. |
| 12 | `dict[str, Room]` keyed by case-sensitive room name. Parsing and direct solver calls check the starting room, names, references, nonempty square diagrams, consistent sizes, floor tiles and wall openings. Invalid workshops raise `ValueError`. | `(rooms, expansions=8)` finds the shortest crossing by joining neighbouring rooms and keeping distances between their boundary openings at each level. The initial template of `T` is present even at zero expansions. Storing all connected pairs can be expensive for custom rooms with many connected openings. Raises `ValueError` if no path crosses. | `(rooms, expansions=8)` returns the same value as `part1` |

`parse_input` accepts `list[str]`.

## 2026 sample output

| Day | Output | Note |
| --- | --- | --- |
| 1 | `Part 1: 186276` / `Part 2: 193050` | |
| 2 | `Part 1: 16` / `Part 2: 25` | |
| 3 | `Part 1: 5` / `Part 2: 6` | |
| 4 | `Part 1: 16` / `Part 2: 29` | The sample is the part 1 example, so part 2 joins its six barcodes; the puzzle's part 2 example (16) is pinned in `tests/2026/test_04.py`. |
| 5 | `Part 1: 4268` / `Part 2: 35332647` | |
| 6 | `Part 1: 6` / `Part 2: 12,22` | The puzzle's real anchors do not fit the 3x3 example, so `run("sample")` passes the example's own, `SAMPLE_ANCHORS` and `SAMPLE_TARGET` (light 7). Days 6 and 7 are the only ones whose `run` branches on the variant. |
| 7 | `Part 1: 10185,13797` / `Part 2: 10185,13797` | The example names no X, so `run("sample")` asks part 2 for the SHOVEL. `tests/2026/test_07.py` pins part 2 on an instruction set built like the real one. |
| 8 | `Part 1: dceacbed` / `Part 2: edebcaac` | |
| 9 | `Part 1: 290521` / `Part 2: 662985` | The puzzle's other examples (50104, and 1853455 / 2663193 for the larger board) are pinned in `tests/2026/test_09.py`. |
| 10 | `Part 1: 48384` / `Part 2: 11424` | |
| 11 | `Part 1: 3545` / `Part 2: 40` | |
| 12 | `Solution: 19472200` | Single line, as for 2025 day 12. |

## Other public functions

Functions without a leading `_` beyond the entry points above. The tests call several of them directly.

2025:

| Day | Function | Description |
| --- | --- | --- |
| 1 | `apply_rotation(position, rotation) -> int` | Apply a rotation and return the new position on a dial numbered 0 to 99. |
| 3 | `max_bank_joltage(bank) -> int` | Return the maximum two-digit joltage that can be formed from a bank. |
| 6 | `parse_input_columns(lines) -> list[Problem]` | Parse problems whose numbers run top-to-bottom within columns. |
| 7 | `count_splits(lines) -> int` | Count beam splits while traversing the manifold. |
| 8 | `squared_euclidean(a, b) -> int`, `manhattan(a, b) -> int` | Squared Euclidean and Manhattan distance between two `Point3D`s. `part1` and `part2` use `squared_euclidean`. |
| 8 | `connect_closest(points, pairs_to_connect, distance) -> CircuitResult` | Stream pairs in input order and retain the closest requested pairs to compute circuit sizes. Ties use the two input indices. Selecting none or all skips distance calculations. |
| 8 | `last_connection_product(points, distance) -> int` | Return the X-coordinate product of the edge that finishes connectivity. With the same index tie-break, this is the largest edge of the minimum spanning tree. Prim's algorithm keeps one candidate per remaining point. |
| 9 | `largest_rectangle_two_corners(points) -> int` | Largest area using any two red tiles as opposite corners. |
| 12 | `can_fit_region(shapes, region) -> bool` | Both `parse_input` and direct calls require valid shapes, positive dimensions and one nonnegative count per shape ID. Exact up to 220 cells and 14 pieces. Above either bound, the area and individual shape checks can accept impossible packings. See [the decision](../architecture/overview.md#day-12-decides-large-regions-by-area-and-bounds-only). |

2026:

| Day | Function | Description |
| --- | --- | --- |
| 5 | `reachable(buttons, presses=None, max_value=None) -> set[int]` | Values reachable from 0 within the supplied limits. At least one limit must be set. Negative limits raise `ValueError`. A zero limit leaves only the initial 0. |
| 5 | `Button.press(value) -> int` | The displayed value after pressing one button, with no display limit. |
| 6 | `layout(neighbours) -> list[list[int]]` | Return the square grid in one of its eight orientations using distances from two corners. A direct call requires a neighbour map with both ends of each wire recorded, as produced by `parse_input`. Invalid wiring raises `ValueError`. |
| 6 | `place(grid, anchors) -> dict[int, tuple[int, int]]` | Return every light's coordinates after orienting and shifting the grid onto the anchors. Requires a square grid of at least two rows with distinct light IDs. Invalid grids or anchors that fail to select exactly one orientation raise `ValueError`. |
| 7 | `solve(instructions) -> dict[str, tuple[Fraction, Fraction]]` | Every location the instructions pin down, exactly, by Gauss-Jordan elimination of one linear equation per instruction (shared by both axes); raises `ValueError` when instructions contradict each other. A location described the same way as a known one, from an unknown, is found even though no chain of instructions reaches it. |
| 7 | `Instruction.equation() -> (coefficients, (x, y))` | The instruction as a linear equation over location names. |
| 8 | `letter_at(seed, index) -> str` | The letter at 0-based `index` of the extended string, found by following each copy back to the seed. A negative index or a step that needs letters that do not exist yet raises `ValueError`. |
| 9 | `repair(board) -> list[str]` | The board with each damaged trace whose shape its neighbours force filled in, found by repeatedly dropping shapes no neighbour can connect to (arc consistency); raises `ValueError` when a tile has no shape left. |
| 9 | `close_loop(board) -> list[str]` | Fill every non-obstruction tile with a trace forming one loop. Before searching, reject empty or disconnected trace sets and unequal checkerboard colour counts. Propagate forced connections and branch when needed. No solution or multiple solutions raise `ValueError`. |
| 9 | `print_time(board) -> int` | Microseconds to print the traces already on `board`: base time times `1 + row + 1000 * column`. |
| 10 | `fewest_instructions(region) -> int` | Fewest single-robot steps that put every robot on its own shelter: the cheapest assignment of robots to shelters by maze distance (Hungarian algorithm), which robots in each other's way never make longer, since they can swap goals. Raises `ValueError` if there are too few shelters or no assignment is reachable. |
| 10 | `fewest_broadcasts(region) -> int` | Fewest instructions sent to every robot at once that shelter all robots together, by A* over the robots' joint position with the largest exact answer for any three robots as its estimate. The reverse search generates joint predecessors on demand and stops building tables as soon as a robot or group cannot reach its goals. Raises `ValueError` when two robots share a compartment or no sequence works. |
| 11 | `Instruction.apply(acc) -> int` | The accumulator after one instruction, unchanged if its condition fails. Constructing an `Instruction` raises `ValueError` for an operation other than `add` or `subtract`, or a comparison other than `<` or `>`. |
