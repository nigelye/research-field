#!/usr/bin/env python3
"""Export an atlas.json into an Obsidian-ready Markdown note with frontmatter & wikilinks."""
from __future__ import annotations

import argparse
import datetime
import json
from pathlib import Path
from typing import Any


def render_obsidian_md(data: dict[str, Any]) -> str:
    title = data.get("title", "Domain Research Atlas")
    question = data.get("question", "")
    domain_type = data.get("domain_type", "general")
    mode = data.get("mode", "quick")
    today = datetime.date.today().isoformat()

    sources_by_id: dict[str, dict[str, Any]] = {}
    for s in data.get("sources", []) or []:
        if isinstance(s, dict) and s.get("id"):
            sources_by_id[str(s["id"])] = s

    lines: list[str] = [
        "---",
        f'title: "{title}"',
        f"date: {today}",
        f"domain: {domain_type}",
        f"research_mode: {mode}",
        "tags:",
        "  - domain-research",
        f"  - domain/{domain_type}",
        "  - keywords-atlas",
        "---",
        "",
        f"# {title}",
        "",
    ]

    if question:
        lines.extend([f"> [!question] 核心研究问题", f"> {question}", ""])

    first_principles = data.get("first_principles") or []
    if first_principles:
        lines.append("## 一、领域第一性原理与核心矛盾")
        lines.append("")
        for idx, fp in enumerate(first_principles, 1):
            lines.append(f"{idx}. {fp}")
        lines.append("")

    tradeoffs = data.get("tradeoffs") or []
    if tradeoffs:
        lines.append("## 二、流派与方案权衡矩阵（Trade-offs）")
        lines.append("")
        for to in tradeoffs:
            dim = to.get("dimension", "权衡维度")
            lines.append(f"### {dim}")
            lines.append("")
            lines.append("| 流派 / 方案 | 核心收益 (Pros) | 必然代价 (Cons) | 最佳适用边界 (Best For) |")
            lines.append("|---|---|---|---|")
            for opt in to.get("options", []) or []:
                lines.append(
                    f"| **{opt.get('name', '')}** | {opt.get('pros', '')} | {opt.get('cons', '')} | {opt.get('best_for', '')} |"
                )
            lines.append("")

    debates = data.get("debates") or []
    if debates:
        lines.append("## 三、核心流派争议（Debates）")
        lines.append("")
        for d in debates:
            lines.append(f"- **{d.get('topic', '')}**")
            for pos in d.get("positions", []) or []:
                lines.append(f"  - {pos}")
        lines.append("")

    # Group nodes by branch
    branches = data.get("branches") or []
    branch_map = {b["id"]: b.get("label", b["id"]) for b in branches if isinstance(b, dict) and b.get("id")}
    nodes = data.get("nodes") or []
    nodes_by_branch: dict[str, list[dict[str, Any]]] = {}
    for n in nodes:
        if not isinstance(n, dict):
            continue
        bid = str(n.get("branch") or "other")
        nodes_by_branch.setdefault(bid, []).append(n)

    lines.append("## 四、知识分支与杠杆词详解")
    lines.append("")
    ordered_bids = list(branch_map.keys()) + [b for b in nodes_by_branch if b not in branch_map]
    for bid in ordered_bids:
        bnodes = nodes_by_branch.get(bid, [])
        if not bnodes:
            continue
        lines.append(f"### {branch_map.get(bid, bid)}")
        lines.append("")
        for n in bnodes:
            label = n.get("label") or n.get("id")
            kind = n.get("kind", "concept")
            conf = n.get("confidence")
            depth = n.get("depth_status")
            badges = [f"`{kind}`"]
            if conf:
                badges.append(f"`{conf}`")
            if depth:
                badges.append(f"`{depth}`")
            lines.append(f"#### {label} {' '.join(badges)}")
            lines.append("")
            if n.get("summary"):
                lines.append(f"- **核心本质**：{n['summary']}")
            if n.get("why"):
                lines.append(f"- **为什么成立**：{n['why']}")
            if n.get("cues"):
                lines.append("- **可观察特征**：")
                for c in n["cues"]:
                    lines.append(f"  - {c}")
            if n.get("distinctions"):
                lines.append("- **边界辨析**：")
                for dist in n["distinctions"]:
                    lines.append(f"  - **{dist.get('label', '')}**：{dist.get('text', '')}")
            if n.get("anti_patterns"):
                lines.append("- **常见误区 (Anti-patterns)**：")
                for ap in n["anti_patterns"]:
                    lines.append(f"  - {ap}")
            if n.get("decision_rule"):
                lines.append(f"- **决策规则**：{n['decision_rule']}")
            if n.get("prompt"):
                lines.append(f"- **AI 调度指令**：\n  ```text\n  {n['prompt']}\n  ```")
            sids = n.get("source_ids") or []
            if sids:
                refs = []
                for sid in sids:
                    src = sources_by_id.get(sid)
                    if src and src.get("url"):
                        refs.append(f"[{src.get('label', sid)}]({src['url']})")
                    else:
                        refs.append(f"`{sid}`")
                lines.append(f"- **一手出处**：{', '.join(refs)}")
            lines.append("")

    sources = data.get("sources") or []
    if sources:
        lines.append("## 五、权威信源清单")
        lines.append("")
        for s in sources:
            sid = f"`{s['id']}` " if s.get("id") else ""
            stype = f" ({s['type']})" if s.get("type") else ""
            label = s.get("label", s.get("url", ""))
            url = s.get("url", "")
            if url:
                lines.append(f"- {sid}[{label}]({url}){stype}")
            else:
                lines.append(f"- {sid}{label}{stype}")
        lines.append("")

    unresolved = data.get("unresolved") or []
    if unresolved:
        lines.append("## 六、待后续下钻缺口")
        lines.append("")
        for u in unresolved:
            lines.append(f"- [ ] {u}")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Export atlas.json to an Obsidian Markdown note.")
    parser.add_argument("atlas", type=Path, help="Path to atlas.json")
    parser.add_argument("--output", type=Path, required=True, help="Output Markdown path")
    args = parser.parse_args()

    data = json.loads(args.atlas.read_text(encoding="utf-8"))
    md = render_obsidian_md(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(md, encoding="utf-8")
    print(f"exported Obsidian note -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
