#!/usr/bin/env python3
"""Losslessly merge a drill-down patch JSON into an existing atlas.json."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any


def _dedupe_str_list(base: list[str], extra: list[str]) -> list[str]:
    seen = set(base)
    out = list(base)
    for item in extra:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def _dedupe_dict_list(base: list[dict[str, Any]], extra: list[dict[str, Any]], key_fields: tuple[str, ...]) -> list[dict[str, Any]]:
    def make_key(d: dict[str, Any]) -> tuple[Any, ...]:
        return tuple(d.get(k) for k in key_fields)

    index: dict[tuple[Any, ...], int] = {}
    out: list[dict[str, Any]] = []
    for item in base:
        k = make_key(item)
        index[k] = len(out)
        out.append(copy.deepcopy(item))
    for item in extra:
        k = make_key(item)
        if k in index:
            out[index[k]].update(item)
        else:
            index[k] = len(out)
            out.append(copy.deepcopy(item))
    return out


def merge_nodes(base_nodes: list[dict[str, Any]], patch_nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id: dict[str, int] = {}
    out: list[dict[str, Any]] = []
    for node in base_nodes:
        nid = node.get("id")
        if nid:
            by_id[nid] = len(out)
        out.append(copy.deepcopy(node))

    for pnode in patch_nodes:
        nid = pnode.get("id")
        if not nid or nid not in by_id:
            out.append(copy.deepcopy(pnode))
            if nid:
                by_id[nid] = len(out) - 1
            continue

        target = out[by_id[nid]]
        for key, val in pnode.items():
            if val is None:
                continue
            if key in ("cues", "anti_patterns", "source_ids") and isinstance(val, list):
                existing = target.get(key) if isinstance(target.get(key), list) else []
                target[key] = _dedupe_str_list(existing, val)
            elif key == "distinctions" and isinstance(val, list):
                existing = target.get(key) if isinstance(target.get(key), list) else []
                target[key] = _dedupe_dict_list(existing, val, ("label",))
            elif key == "examples" and isinstance(val, list):
                existing = target.get(key) if isinstance(target.get(key), list) else []
                target[key] = _dedupe_dict_list(existing, val, ("title", "src"))
            else:
                target[key] = copy.deepcopy(val)

        # Upgrade shallow -> deep automatically unless patch explicitly marks shallow
        if pnode.get("depth_status") != "shallow":
            target["depth_status"] = "deep"

    return out


def merge_atlas(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(base)

    # Scalar metadata overrides if provided in patch
    for scalar in ("title", "question", "domain_type"):
        if patch.get(scalar):
            merged[scalar] = patch[scalar]

    # Mode promotion: quick -> deep when deep patch is merged
    if patch.get("mode") == "deep":
        merged["mode"] = "deep"

    # Branches
    if isinstance(patch.get("branches"), list):
        base_branches = merged.get("branches") if isinstance(merged.get("branches"), list) else []
        merged["branches"] = _dedupe_dict_list(base_branches, patch["branches"], ("id",))

    # First principles
    if isinstance(patch.get("first_principles"), list):
        base_fp = merged.get("first_principles") if isinstance(merged.get("first_principles"), list) else []
        merged["first_principles"] = _dedupe_str_list(base_fp, patch["first_principles"])

    # Tradeoffs
    if isinstance(patch.get("tradeoffs"), list):
        base_to = merged.get("tradeoffs") if isinstance(merged.get("tradeoffs"), list) else []
        merged["tradeoffs"] = _dedupe_dict_list(base_to, patch["tradeoffs"], ("dimension",))

    # Debates
    if isinstance(patch.get("debates"), list):
        base_db = merged.get("debates") if isinstance(merged.get("debates"), list) else []
        merged["debates"] = _dedupe_dict_list(base_db, patch["debates"], ("topic",))

    # Nodes
    if isinstance(patch.get("nodes"), list):
        base_nodes = merged.get("nodes") if isinstance(merged.get("nodes"), list) else []
        merged["nodes"] = merge_nodes(base_nodes, patch["nodes"])

    # Edges
    if isinstance(patch.get("edges"), list):
        base_edges = merged.get("edges") if isinstance(merged.get("edges"), list) else []
        merged["edges"] = _dedupe_dict_list(base_edges, patch["edges"], ("from", "to", "relation"))

    # Sources
    if isinstance(patch.get("sources"), list):
        base_src = merged.get("sources") if isinstance(merged.get("sources"), list) else []
        merged["sources"] = _dedupe_dict_list(base_src, patch["sources"], ("id", "url"))

    # Unresolved (support removing resolved items via patch.resolved)
    base_unres = merged.get("unresolved") if isinstance(merged.get("unresolved"), list) else []
    if isinstance(patch.get("resolved"), list):
        resolved_set = set(patch["resolved"])
        base_unres = [u for u in base_unres if u not in resolved_set]
    if isinstance(patch.get("unresolved"), list):
        base_unres = _dedupe_str_list(base_unres, patch["unresolved"])
    if base_unres:
        merged["unresolved"] = base_unres
    elif "unresolved" in merged:
        merged["unresolved"] = []

    return merged


def main() -> int:
    parser = argparse.ArgumentParser(description="Merge a drill-down patch into an existing atlas.json.")
    parser.add_argument("base", type=Path, help="Existing base atlas.json")
    parser.add_argument("patch", type=Path, help="Drill-down patch JSON")
    parser.add_argument("--output", type=Path, required=True, help="Output merged atlas.json path")
    args = parser.parse_args()

    base = json.loads(args.base.read_text(encoding="utf-8"))
    patch = json.loads(args.patch.read_text(encoding="utf-8"))
    merged = merge_atlas(base, patch)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"merged {len(merged.get('nodes', []))} nodes -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
