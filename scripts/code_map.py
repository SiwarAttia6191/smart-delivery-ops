"""Layer-by-layer code map — every Python layer in one Testoor-style pass.

Companion to ``scripts/execution_map.py`` (#385). It builds a call graph per
Python layer (API, domain, core, worker, copilot, ML, dashboard), runs the
whole test suite once with the same ``sys.setprofile`` tour watcher, and writes
one Mermaid diagram per layer plus a compact summary record.

Run:
    .venv/Scripts/python.exe scripts/code_map.py
    .venv/Scripts/python.exe scripts/code_map.py --changed order_service.create_order --no-write
    .venv/Scripts/python.exe scripts/code_map.py --from docs/guides/assets/code-map.json --changed execute_tool
    .venv/Scripts/python.exe scripts/code_map.py --assets-dir docs/guides/assets
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.execution_map import (  # noqa: E402
    REPO_ROOT,
    FunctionInfo,
    TourPlugin,
    _impact,
    _render_mermaid,
    build_graph,
)

LAYER_PREFIXES: dict[str, str] = {
    "api": "apps/api",
    "domain": "domain",
    "core": "core",
    "worker": "apps/worker",
    "copilot": "apps/copilot",
    "ml": "ml",
    "dashboard": "dashboard",
}


def _files_under(prefix: str) -> list[str]:
    root = REPO_ROOT / prefix
    return sorted(
        path.relative_to(REPO_ROOT).as_posix()
        for path in root.rglob("*.py")
        if "__pycache__" not in path.parts
    )


def _layer_summary(
    nodes: dict[str, FunctionInfo],
    edges: list[dict[str, str]],
    tours: dict[str, set[str]],
) -> dict[str, Any]:
    visited = {node for tour in tours.values() for node in tour if node in nodes}
    unvisited = sorted(set(nodes) - visited)
    touching = sum(1 for tour in tours.values() if tour & nodes.keys())
    return {
        "files": sorted({info.file for info in nodes.values()}),
        "nodes": len(nodes),
        "edges": len(edges),
        "visited_nodes": len(visited),
        "tests_touching": touching,
        "grades": {
            "exemplified": len(visited),
            "observed": 0,
            "named": len(unvisited),
        },
        "unvisited_nodes": unvisited,
    }


def _offline_impact(changed: str, record: dict[str, Any]) -> int:
    """Answer a --changed query from a saved code-map.json, no test run."""
    tours = {test: set(nodes) for test, nodes in record.get("tours", {}).items()}
    for layer, summary in record["layers"].items():
        names = summary.get("function_names")
        edges = summary.get("edge_list")
        if names is None or edges is None:
            raise SystemExit(
                "code_map: the saved record has no impact_data (regenerate it "
                "with scripts/code_map.py on this commit)"
            )
        nodes = {
            node_id: FunctionInfo(node_id, "", node_id, name, "", 0)
            for node_id, name in names.items()
        }
        hit = any(node_id == changed or node_id.endswith(f".{changed}") for node_id in nodes)
        if not hit:
            continue
        impact = _impact(changed, nodes, edges, tours)
        print(f"code_map: layer {layer}")
        print("reach:", ", ".join(impact["reach"]))
        print(f"selected_by_test_text ({len(impact['selected_by_test_text'])}):")
        for test in impact["selected_by_test_text"]:
            print("  ", test)
        print(f"selected_by_tour ({len(impact['selected_by_tour'])}):")
        for test in impact["selected_by_tour"]:
            print("  ", test)
        return 0
    raise SystemExit(f"code_map: no node matches --changed {changed!r} in the saved record")


def _find_impact_layer(
    changed: str, layer_nodes: dict[str, dict[str, FunctionInfo]]
) -> tuple[str, str]:
    exact = [
        (layer, node) for layer, nodes in layer_nodes.items() for node in nodes if node == changed
    ]
    if len(exact) == 1:
        return exact[0]
    suffix = [
        (layer, node)
        for layer, nodes in layer_nodes.items()
        for node in nodes
        if node.endswith(f".{changed}")
    ]
    if len(suffix) == 1:
        return suffix[0]
    hits = exact or suffix
    if not hits:
        raise SystemExit(f"code_map: no node matches --changed {changed!r}")
    names = ", ".join(sorted(node for _layer, node in hits))
    raise SystemExit(f"code_map: --changed {changed!r} is ambiguous: {names}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tests", nargs="+", default=["tests"])
    parser.add_argument("--assets-dir", type=Path, default=Path("docs/guides/assets"))
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument(
        "--from",
        dest="from_record",
        type=Path,
        default=None,
        help="answer --changed from a saved code-map.json instead of running the suite",
    )
    parser.add_argument(
        "--changed",
        default=None,
        help="function node id or unique suffix; prints its callers and selected tests",
    )
    parser.add_argument(
        "--no-write",
        action="store_true",
        help="do not rewrite the diagrams and code-map.json (impact queries only)",
    )
    args = parser.parse_args(argv)

    if args.from_record is not None:
        if args.changed is None:
            raise SystemExit("code_map: --from requires --changed")
        record_path = (
            args.from_record if args.from_record.is_absolute() else REPO_ROOT / args.from_record
        )
        saved = json.loads(record_path.read_text(encoding="utf-8"))
        return _offline_impact(args.changed, saved)

    os.chdir(REPO_ROOT)
    assets_dir = args.assets_dir if args.assets_dir.is_absolute() else REPO_ROOT / args.assets_dir
    assets_dir.mkdir(parents=True, exist_ok=True)

    layer_nodes: dict[str, dict[str, FunctionInfo]] = {}
    layer_edges: dict[str, list[dict[str, str]]] = {}
    targets: dict[tuple[str, str], str] = {}
    for layer, prefix in LAYER_PREFIXES.items():
        files = _files_under(prefix)
        nodes, edges, _modules = build_graph(files)
        layer_nodes[layer] = nodes
        layer_edges[layer] = edges
        for info in nodes.values():
            targets[(info.file, info.qualname)] = info.node_id

    plugin = TourPlugin(targets, REPO_ROOT)
    exit_code = pytest.main(
        [*args.tests, "-q", "--disable-warnings", "-p", "no:cacheprovider"],
        plugins=[plugin],
    )
    plugin.stop()
    if exit_code != 0:
        raise SystemExit(f"code_map: pytest exited with {exit_code}")

    record: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "generator": "scripts/code_map.py (stdlib fallback for Testoor's Python flow)",
        "tests_run": len(plugin.all_tests),
        "tests_touching_any_layer": sum(1 for tour in plugin.tours.values() if tour),
        "grade_note": (
            "exemplified = a passing test visited the function; observed = visited by a "
            "non-passing test (none on a green suite); named = no test visited it."
        ),
        "layers": {},
        "tours": {
            test: sorted(visited) for test, visited in sorted(plugin.tours.items()) if visited
        },
    }

    for layer in LAYER_PREFIXES:
        nodes = layer_nodes[layer]
        edges = layer_edges[layer]
        summary = _layer_summary(nodes, edges, plugin.tours)
        mermaid_path = assets_dir / f"code-map-{layer}.mmd"
        visited = {node for tour in plugin.tours.values() for node in tour if node in nodes}
        if not args.no_write:
            mermaid_path.write_text(_render_mermaid(nodes, edges, visited), encoding="utf-8")
        try:
            summary["diagram"] = mermaid_path.relative_to(REPO_ROOT).as_posix()
        except ValueError:  # assets-dir outside the repository
            summary["diagram"] = mermaid_path.resolve().as_posix()
        # Impact-query inputs for --from: this layer's edge list and the
        # display name of every node (the tour table rides at top level).
        # Kept beside the summary's "edges" COUNT, not overwriting it.
        summary["edge_list"] = edges
        summary["function_names"] = {node_id: info.name for node_id, info in nodes.items()}
        record["layers"][layer] = summary
        print(
            f"code_map: {layer:9s} {summary['nodes']:3d} nodes, {summary['edges']:3d} edges, "
            f"{summary['visited_nodes']:3d} visited, {len(summary['unvisited_nodes']):3d} unvisited, "
            f"{summary['tests_touching']:3d} tests touching"
        )

    out_path = args.out if args.out is not None else assets_dir / "code-map.json"
    if not out_path.is_absolute():
        out_path = REPO_ROOT / out_path
    if args.changed is not None:
        layer, node_id = _find_impact_layer(args.changed, layer_nodes)
        impact = _impact(node_id, layer_nodes[layer], layer_edges[layer], plugin.tours)
        record["impact"] = impact
        print(
            f"code_map: change to {impact['changed']!r} reaches {len(impact['reach'])} function(s); "
            f"{len(impact['selected_by_test_text'])} test(s) selected by text, "
            f"{len(impact['selected_by_tour'])} by tour"
        )
        print("code_map: ask for the JSON record to read the full selected lists")
    if not args.no_write:
        out_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(
        f"code_map: {record['tests_run']} tests run, "
        f"{record['tests_touching_any_layer']} touched at least one layer; "
        f"{'not writing outputs (--no-write)' if args.no_write else f'wrote {out_path}'}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
