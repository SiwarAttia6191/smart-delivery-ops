"""Layer-by-layer code map — every Python layer in one Testoor-style pass.

Companion to ``scripts/execution_map.py`` (#385). It builds a call graph per
Python layer (API, domain, core, worker, copilot, ML, dashboard), runs the
whole test suite once with the same ``sys.setprofile`` tour watcher, and writes
one Mermaid diagram per layer plus a compact summary record.

Run:
    .venv/Scripts/python.exe scripts/code_map.py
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


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tests", nargs="+", default=["tests"])
    parser.add_argument("--assets-dir", type=Path, default=Path("docs/guides/assets"))
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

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
    }

    for layer in LAYER_PREFIXES:
        nodes = layer_nodes[layer]
        edges = layer_edges[layer]
        summary = _layer_summary(nodes, edges, plugin.tours)
        mermaid_path = assets_dir / f"code-map-{layer}.mmd"
        visited = {node for tour in plugin.tours.values() for node in tour if node in nodes}
        mermaid_path.write_text(_render_mermaid(nodes, edges, visited), encoding="utf-8")
        summary["diagram"] = mermaid_path.relative_to(REPO_ROOT).as_posix()
        record["layers"][layer] = summary
        print(
            f"code_map: {layer:9s} {summary['nodes']:3d} nodes, {summary['edges']:3d} edges, "
            f"{summary['visited_nodes']:3d} visited, {len(summary['unvisited_nodes']):3d} unvisited, "
            f"{summary['tests_touching']:3d} tests touching"
        )

    out_path = args.out if args.out is not None else assets_dir / "code-map.json"
    if not out_path.is_absolute():
        out_path = REPO_ROOT / out_path
    out_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(
        f"code_map: {record['tests_run']} tests run, "
        f"{record['tests_touching_any_layer']} touched at least one layer; wrote {out_path}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
