"""Execution map for a vertical slice — a Testoor-style call graph plus test tours.

This is the stdlib fallback described in ``docs/guides/testoor.md`` (#384): the
Zig-built ``testoor`` binary is not installed in this environment, so the same
records are produced with ``ast`` (static call graph) and ``sys.setprofile``
(per-test function visits), driven through pytest.

What it produces:
  * a call graph of the chosen source files (functions = nodes, calls = edges);
  * one tour per test that touches the slice (which functions it visited);
  * the list of functions no selected test visited;
  * a change-impact query (``--changed``): the changed function, every function
    that calls it (transitively), and the tests selected the Testoor way (a
    word match in the test file) next to the tests whose tour actually visited
    the reach.

Run:
    .venv/Scripts/python.exe scripts/execution_map.py \
        --out docs/guides/assets/order-lifecycle.graph.json \
        --mermaid docs/guides/assets/order-lifecycle.graph.mmd \
        --changed domain.services.order_service.create_order
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import threading
from collections import defaultdict, deque
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_FILES: tuple[str, ...] = (
    "apps/api/routes/orders.py",
    "domain/services/order_service.py",
    "domain/services/pricing_service.py",
    "domain/services/promotion_service.py",
    "domain/services/geocoder.py",
    "domain/services/route_service.py",
    "domain/services/driver_matching_service.py",
    "domain/services/demand_service.py",
    "domain/services/eta_service.py",
    "domain/services/eta_model_service.py",
    "domain/services/tenant_service.py",
    "domain/services/driver_event_service.py",
    "domain/services/fuel_service.py",
    "domain/services/fuel_adapters.py",
    "domain/rules/geo.py",
    "domain/rules/pricing_rules.py",
    "domain/rules/driver_rules.py",
)

DEFAULT_TESTS: tuple[str, ...] = (
    "tests/integration/test_api_orders.py",
    "tests/integration/test_api_auth.py",
    "tests/integration/test_api_fuel.py",
    "tests/integration/test_api_loyalty.py",
    "tests/integration/test_api_priority.py",
    "tests/integration/test_api_promotions.py",
    "tests/integration/test_api_reviews.py",
    "tests/integration/test_geocode_precision.py",
    "tests/integration/test_tenancy_api.py",
    "tests/unit/test_order_lifecycle.py",
    "tests/unit/test_pricing_service.py",
    "tests/unit/test_geo_and_matching.py",
    "tests/unit/test_geo_providers.py",
    "tests/unit/test_geocoder.py",
    "tests/unit/test_route_service.py",
    "tests/unit/test_demand_service.py",
    "tests/unit/test_eta_model_service.py",
    "tests/unit/test_driver_location_updates.py",
    "tests/unit/test_fuel_adapters.py",
    "tests/unit/test_tenancy_isolation.py",
)

# Wall-clock-sensitive tests: the 429 flood test depends on the limiter's
# token bucket NOT refilling between 61 rapid requests. sys.setprofile slows
# each request enough that the bucket refills and the 61st passes with 200.
# Profiling is suspended for these tests (they are recorded as "not toured");
# the limiter's other paths stay covered by the non-flood rate-limit tests.
TIMING_SENSITIVE_TESTS: frozenset[str] = frozenset(
    {"tests/unit/test_rate_limit.py::test_quote_path_floods_into_429"}
)


@dataclass(frozen=True)
class FunctionInfo:
    node_id: str
    module: str
    qualname: str
    name: str
    file: str
    line: int


@dataclass
class ModuleInfo:
    module: str
    file: str
    functions: dict[str, FunctionInfo] = field(default_factory=dict)
    imports: dict[str, tuple[str, str | None]] = field(default_factory=dict)


def _module_name(rel_path: str) -> str:
    dotted = rel_path.removesuffix(".py").replace("/", ".")
    return dotted.removesuffix(".__init__")


def _module_exists(dotted: str) -> bool:
    base = REPO_ROOT.joinpath(*dotted.split("."))
    return base.with_suffix(".py").exists() or (base / "__init__.py").exists()


def _resolve_imports(tree: ast.Module) -> dict[str, tuple[str, str | None]]:
    """Map a local imported name to (module, symbol-or-None)."""
    mapped: dict[str, tuple[str, str | None]] = {}
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname:
                    mapped[alias.asname] = (alias.name, None)
                else:
                    root = alias.name.split(".")[0]
                    mapped[root] = (root, None)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            for alias in node.names:
                local = alias.asname or alias.name
                candidate = f"{node.module}.{alias.name}"
                if _module_exists(candidate):
                    mapped[local] = (candidate, None)
                else:
                    mapped[local] = (node.module, alias.name)
    return mapped


def _collect_functions(tree: ast.Module, rel_path: str, module: str) -> dict[str, FunctionInfo]:
    functions: dict[str, FunctionInfo] = {}

    def add(node: ast.FunctionDef | ast.AsyncFunctionDef, qualname: str) -> None:
        functions[qualname] = FunctionInfo(
            node_id=f"{module}.{qualname}",
            module=module,
            qualname=qualname,
            name=node.name,
            file=rel_path,
            line=node.lineno,
        )

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            add(node, node.name)
        elif isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    add(child, f"{node.name}.{child.name}")
    return functions


def _bound_names(func: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    own: set[str] = set()
    for node in ast.walk(func):
        if isinstance(node, ast.arg):
            own.add(node.arg)
        elif isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            own.add(node.id)
        elif (
            isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and node is not func
        ):
            own.add(node.name)
        elif isinstance(node, ast.alias):
            own.add((node.asname or node.name).split(".")[0])
        elif isinstance(node, ast.ExceptHandler) and node.name:
            own.add(node.name)
    return own


def _flatten_attribute(node: ast.expr) -> tuple[str, list[str]] | None:
    parts: list[str] = []
    current = node
    while isinstance(current, ast.Attribute):
        parts.append(current.attr)
        current = current.value
    if isinstance(current, ast.Name):
        parts.reverse()
        return current.id, parts
    return None


def _resolve_call(
    func: ast.expr,
    info: ModuleInfo,
    all_nodes: dict[str, FunctionInfo],
    current_class: str | None,
) -> str | None:
    if isinstance(func, ast.Name):
        if func.id in info.functions:
            return info.functions[func.id].node_id
        if func.id in info.imports:
            target_module, symbol = info.imports[func.id]
            if symbol is not None:
                candidate = f"{target_module}.{symbol}"
                if candidate in all_nodes:
                    return candidate
        return None

    if isinstance(func, ast.Attribute):
        flattened = _flatten_attribute(func)
        if flattened is None:
            return None
        root, attrs = flattened
        if root in {"self", "cls"} and current_class is not None:
            candidate = f"{info.module}.{current_class}.{'.'.join(attrs)}"
            return candidate if candidate in all_nodes else None
        if root in info.imports:
            target_module, symbol = info.imports[root]
            if symbol is not None:
                # Imported symbol (function or class); a call to its attribute is
                # not resolved unless it names a function in the slice.
                candidate = f"{target_module}.{symbol}.{'.'.join(attrs)}"
                return candidate if candidate in all_nodes else None
            # Imported module: try module.function, then module.sub.function.
            for index in range(1, len(attrs) + 1):
                candidate = f"{target_module}.{'.'.join(attrs[:index])}"
                if candidate in all_nodes:
                    return candidate
                candidate_module = f"{target_module}.{'.'.join(attrs[:index])}"
                if _module_exists(candidate_module) and index < len(attrs):
                    rest = ".".join(attrs[index:])
                    candidate = f"{candidate_module}.{rest}"
                    if candidate in all_nodes:
                        return candidate
        return None

    return None


def build_graph(
    files: Sequence[str],
) -> tuple[dict[str, FunctionInfo], list[dict[str, str]], dict[str, ModuleInfo]]:
    modules: dict[str, ModuleInfo] = {}
    all_nodes: dict[str, FunctionInfo] = {}
    for rel_path in files:
        source = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        tree = ast.parse(source, filename=rel_path)
        module = _module_name(rel_path)
        functions = _collect_functions(tree, rel_path, module)
        info = ModuleInfo(
            module=module,
            file=rel_path,
            functions=functions,
            imports=_resolve_imports(tree),
        )
        modules[module] = info
        all_nodes.update({f.node_id: f for f in functions.values()})

    edges: set[tuple[str, str]] = set()
    for rel_path in files:
        source = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        tree = ast.parse(source, filename=rel_path)
        module = _module_name(rel_path)
        info = modules[module]
        for top in tree.body:
            entries: list[tuple[ast.FunctionDef | ast.AsyncFunctionDef, str | None]] = []
            if isinstance(top, (ast.FunctionDef, ast.AsyncFunctionDef)):
                entries.append((top, None))
            elif isinstance(top, ast.ClassDef):
                entries.extend(
                    (child, top.name)
                    for child in top.body
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
                )
            for func, owner in entries:
                qualname = f"{owner}.{func.name}" if owner else func.name
                caller = f"{module}.{qualname}"
                if caller not in all_nodes:
                    continue
                bound = _bound_names(func) - {func.name}
                for node in ast.walk(func):
                    if not isinstance(node, ast.Call):
                        continue
                    target_expr = node.func
                    if isinstance(target_expr, ast.Name) and target_expr.id in bound:
                        continue
                    target = _resolve_call(target_expr, info, all_nodes, owner)
                    if target is not None and target != caller:
                        edges.add((caller, target))

    edge_list = [{"from": a, "to": b} for a, b in sorted(edges)]
    return all_nodes, edge_list, modules


class TourPlugin:
    """Pytest plug-in that records which slice functions each test executes."""

    def __init__(self, targets: dict[tuple[str, str], str], root: Path) -> None:
        self.targets = targets
        self.root = str(root).replace("\\", "/")
        self.current: str | None = None
        self.tours: dict[str, set[str]] = {}
        self.all_tests: list[str] = []
        self._lock = threading.Lock()
        # Install once, before any test fixture creates its TestClient portal
        # thread: threads created later inherit this profiler. Per-test hooks
        # only toggle `self.current`, so async handlers on a pre-existing
        # event-loop thread are traced too.
        threading.setprofile(self._profile)

    def _profile(self, frame: Any, event: str, arg: Any) -> None:
        if event != "call" or self.current is None:
            return
        code = frame.f_code
        filename = code.co_filename.replace("\\", "/")
        if not filename.startswith(self.root + "/"):
            return
        rel_path = filename[len(self.root) + 1 :]
        node = self.targets.get((rel_path, code.co_qualname))
        if node is not None:
            with self._lock:
                self.tours.setdefault(self.current, set()).add(node)

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_call(self, item: Any) -> Iterator[None]:
        self.all_tests.append(item.nodeid)
        self.tours.setdefault(item.nodeid, set())
        if item.nodeid in TIMING_SENSITIVE_TESTS:
            # Suspend recording (the thread profiler stays installed but
            # records nothing while self.current is None) so the profiler's
            # per-call overhead cannot change a wall-clock assertion.
            self.current = None
        else:
            self.current = item.nodeid
        old = sys.getprofile()
        sys.setprofile(self._profile)
        try:
            yield
        finally:
            sys.setprofile(old)
            self.current = None

    def stop(self) -> None:
        """Remove the thread profiler installed for this plugin."""
        threading.setprofile(None)


def _impact(
    changed: str,
    nodes: dict[str, FunctionInfo],
    edges: list[dict[str, str]],
    tours: dict[str, set[str]],
) -> dict[str, Any]:
    matches = [n for n in nodes if n == changed or n.endswith(f".{changed}")]
    if not matches:
        raise SystemExit(f"execution_map: no node matches --changed {changed!r}")
    if len(matches) > 1:
        raise SystemExit(
            f"execution_map: --changed {changed!r} is ambiguous: {', '.join(sorted(matches))}"
        )
    changed_node = matches[0]

    callers: dict[str, set[str]] = defaultdict(set)
    for edge in edges:
        callers[edge["to"]].add(edge["from"])

    reach: set[str] = {changed_node}
    queue = deque([changed_node])
    while queue:
        current = queue.popleft()
        for caller in callers.get(current, set()):
            if caller not in reach:
                reach.add(caller)
                queue.append(caller)

    names = sorted({nodes[n].name for n in reach})
    patterns = [re.compile(rf"\b{re.escape(name)}\b") for name in names]
    text_selected: list[str] = []
    for test, visited in sorted(tours.items()):
        test_file = test.split("::", 1)[0]
        path = REPO_ROOT / test_file
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if any(pattern.search(text) for pattern in patterns):
            text_selected.append(test)

    tour_selected = sorted(test for test, visited in tours.items() if visited & reach)
    return {
        "changed": changed_node,
        "reach": sorted(reach),
        "names": names,
        "selected_by_test_text": text_selected,
        "selected_by_tour": tour_selected,
    }


def _render_mermaid(
    nodes: dict[str, FunctionInfo],
    edges: list[dict[str, str]],
    visited: set[str],
    focus: str | None = None,
) -> str:
    selected = set(nodes)
    if focus is not None:
        matches = [n for n in nodes if n == focus or n.endswith(f".{focus}")]
        if not matches:
            raise SystemExit(f"execution_map: no node matches --focus {focus!r}")
        if len(matches) > 1:
            raise SystemExit(
                f"execution_map: --focus {focus!r} is ambiguous: {', '.join(sorted(matches))}"
            )
        root = matches[0]
        forward: dict[str, set[str]] = defaultdict(set)
        backward: dict[str, set[str]] = defaultdict(set)
        for edge in edges:
            forward[edge["from"]].add(edge["to"])
            backward[edge["to"]].add(edge["from"])
        selected = {root}
        for graph in (forward, backward):
            queue = deque([root])
            while queue:
                current = queue.popleft()
                for neighbour in graph.get(current, set()):
                    if neighbour not in selected:
                        selected.add(neighbour)
                        queue.append(neighbour)

    selected_edges = [e for e in edges if e["from"] in selected and e["to"] in selected]
    ids = {node_id: f"n{index}" for index, node_id in enumerate(sorted(selected))}
    by_module: dict[str, list[str]] = defaultdict(list)
    for node_id in sorted(selected):
        by_module[nodes[node_id].module].append(node_id)

    lines = ["flowchart LR"]
    for module, module_nodes in sorted(by_module.items()):
        lines.append(f'  subgraph {module.replace(".", "_")}["{module}"]')
        for node_id in module_nodes:
            label = nodes[node_id].qualname.replace('"', "'")
            lines.append(f'    {ids[node_id]}["{label}"]')
        lines.append("  end")
    for edge in selected_edges:
        lines.append(f"  {ids[edge['from']]} --> {ids[edge['to']]}")
    lines.append("  classDef visited fill:#d1fae5,stroke:#047857;")
    lines.append("  classDef unvisited fill:#ffffff,stroke:#9ca3af,stroke-dasharray:5 5;")
    for node_id in sorted(selected):
        style = "visited" if node_id in visited else "unvisited"
        lines.append(f"  class {ids[node_id]} {style};")
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", default=list(DEFAULT_FILES))
    parser.add_argument("--tests", nargs="+", default=list(DEFAULT_TESTS))
    parser.add_argument("--changed", default="domain.services.order_service.create_order")
    parser.add_argument("--focus", default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--mermaid", type=Path, default=None)
    args = parser.parse_args(argv)

    os.chdir(REPO_ROOT)
    missing_tests = [t for t in args.tests if not (REPO_ROOT / t).exists()]
    if missing_tests:
        raise SystemExit(f"execution_map: missing test files: {', '.join(missing_tests)}")

    nodes, edges, _modules = build_graph(args.files)
    targets = {(info.file, info.qualname): info.node_id for info in nodes.values()}
    plugin = TourPlugin(targets, REPO_ROOT)
    exit_code = pytest.main(
        [*args.tests, "-q", "--disable-warnings", "-p", "no:cacheprovider"],
        plugins=[plugin],
    )
    plugin.stop()
    if exit_code != 0:
        raise SystemExit(f"execution_map: pytest exited with {exit_code}")

    tours = {test: sorted(visited) for test, visited in plugin.tours.items() if visited}
    visited_union = {node for visited in tours.values() for node in visited}
    unvisited = sorted(set(nodes) - visited_union)
    impact = _impact(args.changed, nodes, edges, plugin.tours)

    record: dict[str, Any] = {
        "slice": "order-lifecycle",
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "generator": "scripts/execution_map.py (stdlib fallback for Testoor's Python flow)",
        "source_files": list(args.files),
        "test_files": list(args.tests),
        "nodes": [
            {
                "id": info.node_id,
                "module": info.module,
                "qualname": info.qualname,
                "name": info.name,
                "file": info.file,
                "line": info.line,
            }
            for info in sorted(nodes.values(), key=lambda n: n.node_id)
        ],
        "edges": edges,
        "tours": [{"test": test, "visited": visited} for test, visited in sorted(tours.items())],
        "summary": {
            "tests_run": len(plugin.all_tests),
            "tests_touching_slice": len(tours),
            "nodes": len(nodes),
            "edges": len(edges),
            "visited_nodes": len(visited_union),
            "unvisited_nodes": unvisited,
        },
        "impact": impact,
    }

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    if args.mermaid is not None:
        args.mermaid.parent.mkdir(parents=True, exist_ok=True)
        args.mermaid.write_text(
            _render_mermaid(nodes, edges, visited_union, args.focus), encoding="utf-8"
        )

    summary = record["summary"]
    print(
        f"execution_map: {summary['tests_run']} tests run, "
        f"{summary['tests_touching_slice']} touch the slice; "
        f"{summary['nodes']} nodes, {summary['edges']} edges, "
        f"{summary['visited_nodes']} visited, {len(unvisited)} unvisited"
    )
    print(
        f"execution_map: change to {impact['changed']!r} reaches {len(impact['reach'])} "
        f"function(s); {len(impact['selected_by_test_text'])} test(s) selected by text, "
        f"{len(impact['selected_by_tour'])} by tour"
    )
    if args.out is None and args.mermaid is None:
        print("execution_map: unvisited:", ", ".join(unvisited) or "(none)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
