# Testoor on Smart Delivery Ops — Python support verdict and adoption path

*Spike for issue #384, verified 2026-12-21 against the Testoor book draft and the
public `mayouni` repositories. This guide records what Testoor is, what it actually
does with a Python program today, and how this repository will use it.*

---

## 1 · What Testoor is

Testoor is a testing and code-understanding tool built around one idea: a program is
a **graph** (functions are nodes, calls are edges), and each test run is a **tour**
through that graph. From the tours it answers four questions:

| Question | Testoor's record |
|---|---|
| Which functions did each test visit? | `[testoor node NAME]` lines, per tour |
| Which functions did no test visit? | functions whose grade stays `named` |
| Which tests should rerun after a change? | `testoor impact` — the changed function plus every function that calls it, directly or transitively, then the tests whose text names those functions |
| How strong is the evidence for a function? | a grade: `named` → `observed` → `exemplified` (→ `generalised` → `exhausted`, Haro only) |

The working definition adopted for this repository:

> **Testoor = visualize, understand and trace AI-generated code execution to build
> my own engineering understanding.**

Source: the book draft at <https://mayouni.github.io/ayouni/books/testoor/en/>
(chapters 8, 18, 19, 21, 27, 48–51).

## 2 · Verdict

| Question | Verdict |
|---|---|
| Is there a pip package / pytest plug-in? | **No.** `testoor` is a standalone binary built from Softanza's `stzlib` with Zig. |
| Does it run Python tests? | **Yes** — `testoor run` starts any command listed in a JSON manifest (including `pytest` or a plain Python test script) and judges the lines it prints. |
| Does it build the Python call graph by itself? | **No.** Python supplies the graph through a team-written AST tool that prints `LANG`/`FUNC`/`CALL` lines; `testoor graph --lines` turns them into Testoor's graph JSON. |
| Does it know which functions a Python test ran? | **Yes, if the test emits the lines.** A small `sys.setprofile` watcher prints `[testoor node NAME]`; Testoor reads them. |
| Does it integrate with pytest out of the box? | **No.** An adapter is needed: a wrapper/plug-in that prints `[testoor plan …]`, `[testoor stop …]`, `[testoor ok|fail …]` and installs the node watcher while pytest runs. |
| Change-impact selection on Python? | **Yes** — `testoor impact graph.json --changed <fn> --tours <dir> --suffix _test.py`. It reads every word of a Python test as a possible name (comments included), so it over-selects, never under-selects. |
| Mutation testing / refinement gate? | **Haro only.** `testoor mutants` and `testoor gate` need Haro's compiler; not available for Python. |
| Highest Python grade | `exemplified`: a test ran the function and that test kept at least one claim, had no false/unreached claims, ran to its end, and was deterministic. |

**Bottom line:** Testoor works on Python, but as a **protocol and record layer**, not
as a pytest replacement. Everything the book demonstrates for Python can be produced
with two small team files (the AST graph printer and the test-line watcher) plus the
`testoor` binary; the same records can also be produced by a stdlib fallback if the
binary is not built.

## 3 · The exact Python flow (from the book, chapters 48–51)

### 3.1 A test prints Testoor's line protocol

```python
def plan(n):
    print("[testoor plan %d]" % n)


def stop(title):
    print("[testoor stop %s]" % title)


def check(text, ok):
    print("[testoor %s %s]" % ("ok" if ok else "fail", text))
```

`plan(N)` announces how many claims the test will make; `stop(title)` opens a step;
`check` reports one claim as true (`ok`) or false (`fail`). A test that ends early
leaves the announced claims counted as `unreached`; a test that overruns its deadline
is recorded as `HUNG`; a test that halts with an error is recorded as `BROKE`.

### 3.2 The graph comes from a team-written AST tool

`graph_lines.py` (Python `ast`, top-level `def`/`import` only) prints one fact per
line:

```text
LANG|python
LOOKED|late
FILE|shop-python/shop.py
FUNC|total|3
FUNC|largest|6
CALL|average|total|static
CALL|receipt|largest|static
CALL|ask|*|late|2
```

`LOOKED|late` is the tool's statement that it searched for calls it cannot resolve
statically (dynamic dispatch, functions held in variables). Without that statement,
Testoor marks the graph **not complete** and selects **every** test on an impact
query — safe, but imprecise.

### 3.3 The watcher tells Testoor what each test ran

```python
import sys

PROGRAM = "shop.py"
_seen = set()


def _watch(frame, event, arg):
    if event == "call" and frame.f_code.co_filename.endswith(PROGRAM):
        name = frame.f_code.co_name
        if name != "<module>" and name not in _seen:
            _seen.add(name)
            print("[testoor node %s]" % name)


sys.setprofile(_watch)
```

### 3.4 The manifest and commands

A manifest lists each test with its file, working directory and argv:

```json
{"run":{"by":"a person","root":"shop-python","topic":"shop"},
 "tours":[{"file":"shop-python/average_test.py","cwd":"shop-python",
           "argv":["python","average_test.py"],"readable":1}]}
```

```bash
python graph_lines.py shop.py > shop.lines.txt
testoor graph --lines shop.lines.txt --out shop.graph.json
testoor run manifest.json --graph shop.graph.json --ladder --json > shop.run.json
testoor recall shop.run.json --graph shop.graph.json --out shop.recall.json
testoor impact shop.graph.json --changed largest --tours . --suffix _test.py
```

- `testoor graph` writes nodes and edges and says whether the graph is **complete**.
- `testoor run --graph --ladder` starts the tests, judges the claims, and prints a
  grade per function; `--json` writes the machine-readable record.
- `testoor recall` checks the team's graph against what the tests actually ran — a
  test that reaches a function the graph cannot explain is reported as a pair "beyond"
  the graph's reach.
- `testoor impact` returns the reach of a change and the selected/skipped tours.

## 4 · Availability and build

- The book (chapter 9) builds the binary from `stzlib` with **Zig 0.15.2**:
  `git clone https://github.com/mayouni/stzlib`, `git checkout cf63db163`, then
  `cd libraries/stzlib/engine && zig build testoor-exe` → `zig-out/bin/testoor`.
- The book's runs used `testoor 3.5 (protocol 2; the Zig core)` on Python 3.13
  (20 Dec 2026); the Python examples live in
  <https://github.com/mayouni/testoor-book> under `examples/prices-python` and
  `examples/shop-python` (verified present 2026-12-21).
- `mayouni/haro` publishes release archives (`v0.51-269f15a`, Linux and Windows);
  `mayouni/stzlib` has no release assets — the binary is a local build.
- On this machine (2026-12-21) `testoor`, `zig` and `haro` are **not on PATH**.
  Building the binary is therefore a separate, optional step; it is not required to
  produce the records this repository needs.

## 5 · What is built vs designed (Python)

| Capability | Status for Python |
|---|---|
| `testoor run` from a manifest, judging printed lines, BROKE/HUNG records | Built |
| `testoor graph --lines` from a team tool | Built |
| `testoor recall`, `testoor impact` (incl. `--diff`) | Built |
| Reading a Python test before it runs to name an unreached claim by its words | Designed, not built (unreached claims are named by number) |
| Mutation testing (`mutants`) and the refinement gate | Needs Haro |
| Grades `generalised` / `exhausted` | Needs Haro |

## 6 · Decision for Smart Delivery Ops

1. **Adopt Testoor's data model, not its runtime dependency.** The repository keeps
   its pytest suite as the source of truth; Testoor-style records are generated by
   additive tooling under `scripts/` (issue #385) and documented under `docs/guides/`.
2. **Try the real binary first, fall back without blocking.** If a local `testoor`
   binary can be built, the helper tools will emit the book's line protocol
   (`graph_lines` + watcher + manifest) so the real `testoor graph/run/recall/impact`
   commands work unchanged. If it cannot, the same graph/tour/impact records are
   produced by a stdlib fallback (`ast` + `sys.setprofile` + pytest collection) with
   the same JSON shape.
3. **Never touch the default test run.** No change to `pyproject.toml` `addopts`,
   `tests/conftest.py`, or `scripts/run_gates.py`. Instrumentation runs behind a
   separate command.
4. **Start with one vertical slice** — `POST /orders` → `orders` route →
   `order_service.create_order` → pricing / geocoder / route / outbox (#385) — then
   expand layer by layer (#386) and record the learning loop (#387).

## 7 · Evidence

- Book draft: <https://mayouni.github.io/ayouni/books/testoor/en/> — chapters 9
  (getting Haro/Testoor), 18 (functions as dots, calls as lines), 19 (what a tour
  ran), 21 (which tours to run after a change), 27 (six grades of evidence), 48
  (a program in Python, tested by Testoor), 49 (what Testoor does for any program,
  and what it does more with Haro), 51 (Testoor beside other testing tools).
- Python examples: <https://github.com/mayouni/testoor-book/tree/main/examples/shop-python>
  — `graph_lines.py`, `testoor_lines.py`, `manifest.json`, `shop.py`, `*_test.py`.
- Protocol documents: `libraries/stzlib/base/testoor/TESTOOR_PROTOCOL_3.md` in
  <https://github.com/mayouni/stzlib> at commit `cf63db163`.
- Repository metadata verified 2026-12-21: `mayouni/haro` (MIT, release
  `v0.51-269f15a`), `mayouni/stzlib` (MIT, no releases), `mayouni/testoor-book`
  (examples present).

## 8 · The change-impact workflow (this repository)

The records built by #385–#386 are not documentation-only: they are the input
to a repeatable post-change routine. After editing a function:

```mermaid
flowchart TD
  A["edit a function"] --> B["step 1 · ask the record: code_map.py --from docs/guides/assets/code-map.json --changed fn"]
  B --> C["reach + selected_by_test_text + selected_by_tour"]
  C --> D["step 2 · rerun only the selected tests (pytest -q)"]
  D --> E{"green?"}
  E -- "no" --> A
  E -- "yes" --> F["step 3 · full gate: scripts/run_gates.py → ALL GATES GREEN"]
  F --> G["branch + PR as always"]
  B -. "step 4 · code shape changed: regenerate (~5 min)" .-> H["code_map.py rewrites code-map.json + 7 layer .mmd files"]
```

1. **Ask what the change reaches** (instant, no test run — answers come from
   the saved record):

   ```bash
   .venv/Scripts/python.exe scripts/code_map.py \
       --from docs/guides/assets/code-map.json --changed order_service.create_order
   ```

   It prints the reach (the function plus every caller, transitively) and two
   selections: `selected_by_test_text` (the conservative Testoor-with-Python
   word match — over-selects, never under-selects) and `selected_by_tour`
   (tests whose recorded execution actually visited the reach).

2. **Rerun only the impacted tests** first, for a fast signal:

   ```bash
   .venv/Scripts/python.exe -m pytest tests/unit/test_order_lifecycle.py \
       tests/integration/test_api_orders.py -q
   ```

3. **Run the full gate before pushing** — always, unchanged from the standing
   rule (`scripts/run_gates.py`):

   ```bash
   PIP_USER=0 .venv/Scripts/python.exe scripts/run_gates.py
   ```

4. **Refresh the records when the code shape changed** (new functions, new
   call edges, new tests) so the next query sees the new graph:

   ```bash
   .venv/Scripts/python.exe scripts/code_map.py          # full suite, ~5 min
   .venv/Scripts/python.exe scripts/execution_map.py ...  # order slice only
   ```

The two maps: [code-map.md](code-map.md) answers "which tests does this
change concern?" per layer; [order-lifecycle-map.md](order-lifecycle-map.md)
shows the slice's tours and unvisited functions in detail.

**Known instrumented-run caveat:** `test_quote_path_floods_into_429` asserts
a wall-clock property (the rate limiter's bucket must not refill across 61
rapid requests). `sys.setprofile` slows each request enough to change that
outcome, so `TourPlugin` suspends profiling for it
(`TIMING_SENSITIVE_TESTS` in `scripts/execution_map.py`); the test itself is
untouched and the limiter's other paths stay covered by its sibling tests.
The general lesson stands: **a profiler is not observationally neutral —
wall-clock-sensitive tests feel it first.**
