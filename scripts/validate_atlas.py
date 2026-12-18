#!/usr/bin/env python3
"""Validate atlas.json (Schema v1 & v2) with mode-aware quality gates."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VALID_KINDS = {"keyword", "decision", "dimension", "concept"}
VALID_CONFIDENCE = {"verified", "disputed", "unverified", "coined"}
VALID_DEPTH = {"shallow", "deep"}
VALID_DOMAINS = {"tech", "business", "design", "academic", "general"}


def _detect_cycle(parent_map: dict[str, str]) -> list[str]:
    """Return any node IDs participating in a parent cycle."""
    cycled: list[str] = []
    for start in parent_map:
        seen: set[str] = set()
        curr: str | None = start
        while curr is not None and curr in parent_map:
            if curr in seen:
                cycled.append(start)
                break
            seen.add(curr)
            curr = parent_map.get(curr)
    return cycled


def validate(data: object, base_dir: Path, mode_override: str | None = None) -> tuple[list[str], list[str], str, int]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return ["atlas root must be a JSON object"], [], "quick", 0

    mode = mode_override or str(data.get("mode") or "quick").strip().lower()
    if mode not in ("quick", "deep"):
        warnings.append(f"unknown mode '{mode}', falling back to 'quick'")
        mode = "quick"
    is_deep = mode == "deep"

    def gate(msg: str) -> None:
        if is_deep:
            errors.append(msg)
        else:
            warnings.append(msg)

    # 1. Required top-level fields
    for key in ("title", "nodes"):
        if not data.get(key):
            errors.append(f"missing required field: {key}")

    if not data.get("question"):
        gate("missing field: question (atlas should be rooted in a concrete question)")

    domain_type = data.get("domain_type")
    if domain_type is not None and domain_type not in VALID_DOMAINS:
        warnings.append(f"unrecognized domain_type '{domain_type}' (expected one of {sorted(VALID_DOMAINS)})")

    if is_deep:
        fp = data.get("first_principles")
        if not isinstance(fp, list) or not any(isinstance(x, str) and x.strip() for x in fp):
            errors.append("deep mode requires non-empty first_principles array")

    # 2. Branches
    branch_ids: set[str] = set()
    branches = data.get("branches")
    if isinstance(branches, list):
        for idx, b in enumerate(branches):
            if not isinstance(b, dict) or not b.get("id"):
                errors.append(f"branches[{idx}] must be an object with non-empty 'id'")
                continue
            bid = str(b["id"])
            if bid in branch_ids:
                errors.append(f"duplicate branch id: {bid}")
            branch_ids.add(bid)

    # 3. Sources
    sources = data.get("sources")
    source_ids: set[str] = set()
    if not isinstance(sources, list) or not sources:
        gate("sources is empty; add authoritative primary sources")
    else:
        for idx, s in enumerate(sources):
            if not isinstance(s, dict):
                errors.append(f"sources[{idx}] must be an object")
                continue
            if not s.get("label"):
                warnings.append(f"sources[{idx}] missing label")
            if not s.get("url"):
                warnings.append(f"sources[{idx}] missing url")
            sid = s.get("id")
            if sid:
                sid_str = str(sid)
                if sid_str in source_ids:
                    errors.append(f"duplicate source id: {sid_str}")
                source_ids.add(sid_str)
            elif is_deep:
                errors.append(f"sources[{idx}] missing 'id' (required in deep mode for node-level attribution)")

    # 4. Nodes
    nodes = data.get("nodes", [])
    if not isinstance(nodes, list) or not nodes:
        errors.append("nodes must be a non-empty array")
        nodes = []

    node_ids: set[str] = set()
    parent_map: dict[str, str] = {}

    for index, node in enumerate(nodes):
        if not isinstance(node, dict):
            errors.append(f"nodes[{index}] must be an object")
            continue
        node_id = node.get("id")
        if not node_id or not isinstance(node_id, str):
            errors.append(f"nodes[{index}] missing string id")
            continue
        if node_id in node_ids:
            errors.append(f"duplicate node id: {node_id}")
        node_ids.add(node_id)

        if not node.get("label"):
            warnings.append(f"{node_id}: missing label (viewer will fallback to id)")

        kind = node.get("kind")
        if kind and kind not in VALID_KINDS:
            warnings.append(f"{node_id}: unrecognized kind '{kind}'")

        branch = node.get("branch")
        if branch_ids and branch and branch not in branch_ids:
            errors.append(f"{node_id}: branch '{branch}' not declared in branches")

        parent = node.get("parent")
        if parent:
            parent_map[node_id] = str(parent)

        depth_status = node.get("depth_status")
        if depth_status is not None and depth_status not in VALID_DEPTH:
            errors.append(f"{node_id}: invalid depth_status '{depth_status}' (expected shallow|deep)")

        confidence = node.get("confidence")
        if confidence is not None and confidence not in VALID_CONFIDENCE:
            errors.append(f"{node_id}: invalid confidence '{confidence}' (expected {sorted(VALID_CONFIDENCE)})")

        # Source attribution check
        node_sids = node.get("source_ids")
        if node_sids is not None:
            if not isinstance(node_sids, list):
                errors.append(f"{node_id}: source_ids must be an array")
            else:
                for sid in node_sids:
                    if source_ids and sid not in source_ids:
                        errors.append(f"{node_id}: source_id '{sid}' not found in top-level sources")

        if kind in ("keyword", "concept"):
            has_src = isinstance(node_sids, list) and len(node_sids) > 0
            explicitly_unverified = confidence in ("unverified", "coined")
            if not has_src and not explicitly_unverified:
                gate(f"{node_id}: {kind} has no source_ids and is not marked confidence='unverified'|'coined'")

        if kind == "keyword":
            distinctions = node.get("distinctions")
            if not isinstance(distinctions, list) or not distinctions:
                gate(f"{node_id}: keyword missing distinctions ('not X' boundary)")
            if not node.get("prompt") and not node.get("decision_rule"):
                gate(f"{node_id}: keyword missing both prompt and decision_rule")

        # Media path check
        examples = node.get("examples")
        if isinstance(examples, list):
            for ex_idx, ex in enumerate(examples):
                if not isinstance(ex, dict):
                    continue
                src = ex.get("src")
                if isinstance(src, str) and src.strip():
                    s_clean = src.strip()
                    if not (s_clean.startswith("http://") or s_clean.startswith("https://") or s_clean.startswith("data:")):
                        media_path = (base_dir / s_clean).resolve()
                        if not media_path.is_file():
                            errors.append(f"{node_id}.examples[{ex_idx}]: missing local media file '{s_clean}'")

    # 5. Parent referential integrity & cycle detection
    for child, parent in parent_map.items():
        if parent not in node_ids:
            errors.append(f"{child}: dangling parent reference '{parent}'")
    cycled = _detect_cycle(parent_map)
    if cycled:
        errors.append(f"parent cycle detected involving nodes: {', '.join(sorted(set(cycled)))}")

    # 6. Edges referential integrity
    edges = data.get("edges")
    if isinstance(edges, list):
        for idx, e in enumerate(edges):
            if not isinstance(e, dict):
                continue
            frm, to = e.get("from"), e.get("to")
            if frm and frm not in node_ids:
                warnings.append(f"edges[{idx}]: 'from' node '{frm}' not found")
            if to and to not in node_ids:
                warnings.append(f"edges[{idx}]: 'to' node '{to}' not found")

    return errors, warnings, mode, len(node_ids)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate atlas.json (Schema v1 & v2).")
    parser.add_argument("atlas", type=Path, help="Path to atlas.json")
    parser.add_argument("--mode", choices=("quick", "deep"), default=None, help="Override validation strictness")
    args = parser.parse_args()

    try:
        data = json.loads(args.atlas.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: cannot parse JSON: {exc}")
        return 1

    errors, warnings, effective_mode, node_count = validate(data, args.atlas.parent, args.mode)

    if errors:
        print(f"ERRORS ({effective_mode} mode):")
        for item in errors:
            print(f"- {item}")
        if warnings:
            print("WARNINGS:")
            for item in warnings:
                print(f"- {item}")
        return 1

    if warnings:
        print(f"WARNINGS ({effective_mode} mode):")
        for item in warnings:
            print(f"- {item}")

    print(f"OK: {args.atlas} ({node_count} nodes, mode={effective_mode})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
