#!/usr/bin/env python3
"""Build a Keywords Viewer HTML AND synchronized Markdown report from atlas.json."""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path
from typing import Any


def render_markdown(data: dict[str, Any], *, obsidian: bool = False) -> str:
    """Render a complete, human- & AI-readable Markdown research report from atlas.json."""
    title = str(data.get("title") or "领域研究图谱")
    question = str(data.get("question") or "")
    domain_type = str(data.get("domain_type") or "general")
    mode = str(data.get("mode") or "quick")
    today = datetime.date.today().isoformat()

    sources_by_id: dict[str, dict[str, Any]] = {}
    for s in data.get("sources") or []:
        if isinstance(s, dict) and s.get("id"):
            sources_by_id[str(s["id"])] = s

    lines: list[str] = []

    if obsidian:
        lines.extend([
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
        ])

    lines.append(f"# {title}")
    lines.append("")

    if not obsidian:
        meta_parts = [f"生成日期：{today}", f"研究模式：`{mode}`", f"领域类型：`{domain_type}`"]
        nodes_count = len(data.get("nodes") or [])
        sources_count = len(data.get("sources") or [])
        meta_parts.append(f"节点数：{nodes_count}")
        meta_parts.append(f"一手信源：{sources_count}")
        lines.append("> " + " ｜ ".join(meta_parts))
        lines.append("")

    if question:
        if obsidian:
            lines.extend(["> [!question] 核心研究问题", f"> {question}", ""])
        else:
            lines.extend(["## 核心研究问题", "", question, ""])

    first_principles = data.get("first_principles") or []
    if first_principles:
        lines.extend(["## 一、领域第一性原理与核心矛盾", ""])
        for idx, fp in enumerate(first_principles, 1):
            lines.append(f"{idx}. {fp}")
        lines.append("")

    tradeoffs = data.get("tradeoffs") or []
    if tradeoffs:
        lines.extend(["## 二、流派与方案权衡矩阵（Trade-offs）", ""])
        for to in tradeoffs:
            dim = to.get("dimension") or "权衡维度"
            lines.extend([
                f"### {dim}",
                "",
                "| 流派 / 方案 | 核心收益 (Pros) | 必然代价 (Cons) | 最佳适用边界 (Best For) |",
                "|---|---|---|---|",
            ])
            for opt in to.get("options") or []:
                lines.append(
                    f"| **{opt.get('name', '')}** | {opt.get('pros', '')} | {opt.get('cons', '')} | {opt.get('best_for', '')} |"
                )
            lines.append("")

    debates = data.get("debates") or []
    if debates:
        lines.extend(["## 三、业界核心争议（Debates）", ""])
        for d in debates:
            lines.append(f"- **{d.get('topic', '')}**")
            for pos in d.get("positions") or []:
                lines.append(f"  - {pos}")
        lines.append("")

    branches = data.get("branches") or []
    branch_map = {
        str(b["id"]): str(b.get("label") or b["id"])
        for b in branches
        if isinstance(b, dict) and b.get("id")
    }
    nodes = data.get("nodes") or []
    nodes_by_branch: dict[str, list[dict[str, Any]]] = {}
    for n in nodes:
        if not isinstance(n, dict):
            continue
        bid = str(n.get("branch") or "other")
        nodes_by_branch.setdefault(bid, []).append(n)

    lines.extend(["## 四、知识分支与杠杆词详解", ""])
    ordered_bids = list(branch_map.keys()) + [b for b in nodes_by_branch if b not in branch_map]
    conf_map = {"verified": "已验证", "disputed": "有争议", "unverified": "待核验", "coined": "自造框定"}
    for bid in ordered_bids:
        bnodes = nodes_by_branch.get(bid, [])
        if not bnodes:
            continue
        lines.extend([f"### {branch_map.get(bid, bid)}", ""])
        for n in bnodes:
            label = n.get("label") or n.get("id")
            kind = n.get("kind") or "concept"
            badges = [f"`{kind}`"]
            if n.get("confidence"):
                c = str(n["confidence"])
                badges.append(f"`{conf_map.get(c, c)}`")
            if n.get("depth_status"):
                badges.append(f"`{n['depth_status']}`")
            lines.extend([f"#### {label} {' '.join(badges)}", ""])

            if n.get("summary"):
                lines.append(f"- **核心本质**：{n['summary']}")
            if n.get("why"):
                lines.append(f"- **为什么成立**：{n['why']}")
            if n.get("cues"):
                lines.append("- **可观察特征（Cues）**：")
                for c in n["cues"]:
                    lines.append(f"  - {c}")
            if n.get("distinctions"):
                lines.append("- **边界辨析（Distinctions）**：")
                for dist in n["distinctions"]:
                    lines.append(f"  - **{dist.get('label', '区别')}**：{dist.get('text', '')}")
            if n.get("anti_patterns"):
                lines.append("- **常见误区（Anti-patterns）**：")
                for ap in n["anti_patterns"]:
                    lines.append(f"  - {ap}")
            if n.get("decision_rule"):
                lines.append(f"- **决策规则**：{n['decision_rule']}")
            if n.get("prompt"):
                lines.append(f"- **AI 调度指令**：\n  ```text\n  {n['prompt']}\n  ```")
            examples = n.get("examples") or []
            if examples:
                lines.append("- **案例与图示**：")
                for ex in examples:
                    ex_title = ex.get("title") or "示例"
                    ex_cap = ex.get("caption") or ""
                    ex_src = ex.get("src") or ""
                    detail = f"{ex_title}：{ex_cap}" if ex_cap else ex_title
                    if ex_src:
                        detail += f"（`{ex_src}`）"
                    lines.append(f"  - {detail}")
            sids = n.get("source_ids") or []
            if sids:
                refs = []
                for sid in sids:
                    src = sources_by_id.get(str(sid))
                    if src and src.get("url"):
                        refs.append(f"[{src.get('label', sid)}]({src['url']})")
                    else:
                        refs.append(f"`{sid}`")
                lines.append(f"- **一手出处**：{', '.join(refs)}")
            lines.append("")

    edges = data.get("edges") or []
    if edges:
        node_label = {str(n["id"]): str(n.get("label") or n["id"]) for n in nodes if isinstance(n, dict) and n.get("id")}
        lines.extend(["## 五、跨分支概念关系", ""])
        for e in edges:
            frm = node_label.get(str(e.get("from")), str(e.get("from", "")))
            to = node_label.get(str(e.get("to")), str(e.get("to", "")))
            rel = e.get("relation") or "relates to"
            lines.append(f"- **{frm}** — `{rel}` → **{to}**")
        lines.append("")

    sources = data.get("sources") or []
    if sources:
        lines.extend(["## 六、权威一手信源清单", ""])
        for s in sources:
            sid = f"`{s['id']}` " if s.get("id") else ""
            stype = f" ({s['type']})" if s.get("type") else ""
            label = s.get("label") or s.get("url") or ""
            url = s.get("url") or ""
            if url:
                lines.append(f"- {sid}[{label}]({url}){stype}")
            else:
                lines.append(f"- {sid}{label}{stype}")
        lines.append("")

    unresolved = data.get("unresolved") or []
    if unresolved:
        lines.extend(["## 七、待后续下钻缺口", ""])
        for u in unresolved:
            lines.append(f"- [ ] {u}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Keywords Viewer HTML and synchronized Markdown report.")
    parser.add_argument("atlas", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="Output viewer.html path")
    parser.add_argument(
        "--markdown",
        type=Path,
        default=None,
        help="Output Markdown report path (defaults to <output_dir>/index.md)",
    )
    parser.add_argument(
        "--obsidian",
        action="store_true",
        help="Add Obsidian YAML frontmatter and callout syntax to the generated Markdown",
    )
    parser.add_argument(
        "--no-markdown",
        action="store_true",
        help="Skip automatic Markdown report generation",
    )
    parser.add_argument(
        "--template",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "keywords-viewer.html",
    )
    args = parser.parse_args()

    data = json.loads(args.atlas.read_text(encoding="utf-8"))
    template = args.template.read_text(encoding="utf-8")

    # The host, not this builder, injects the bridge. Keep the contract visible
    # in generated HTML so DSH and the local review host can use the same page.
    bridge_marker = "{{REVIEW_BRIDGE}}"
    occurrences = template.count(bridge_marker)
    if occurrences != 1 or not any(line.strip() == bridge_marker for line in template.splitlines()):
        raise SystemExit(
            "template must contain one bare {{REVIEW_BRIDGE}} marker on its own line"
        )

    # DSH can inject the bridge when it owns the host page. Standalone output
    # must not render the unresolved marker as visible text.
    template = template.replace(bridge_marker, "")

    # Inline DSH design tokens.
    token_placeholder = "/*__DSH_TOKENS__*/"
    if token_placeholder in template:
        mirror = Path(__file__).resolve().parents[1] / "assets" / "dsh-tokens.css"
        canonical_paths = [
            Path(__file__).resolve().parents[3] / "00-system" / "planners-review-core" / "assets" / "dsh-tokens.css",
            Path(__file__).resolve().parents[2] / "planners-review-core" / "assets" / "dsh-tokens.css",
            Path.home() / ".claude" / "skills" / "planners-review-core" / "assets" / "dsh-tokens.css",
            Path.home() / ".codex" / "skills" / "planners-review-core" / "assets" / "dsh-tokens.css",
            Path.home() / ".gemini" / "config" / "skills" / "planners-review-core" / "assets" / "dsh-tokens.css",
            Path("02-skills-library/00-system/planners-review-core/assets/dsh-tokens.css").resolve(),
        ]
        canonical = next((p for p in canonical_paths if p.is_file()), None)
        if mirror.is_file():
            sheet_path = mirror
            if canonical is not None and canonical.read_bytes() != mirror.read_bytes():
                print(
                    "warning: assets/dsh-tokens.css has drifted from "
                    f"{canonical} — re-sync the mirror from planners-review-core",
                    file=sys.stderr,
                )
        elif canonical is not None:
            sheet_path = canonical
        else:
            raise SystemExit(
                "Error: dsh-tokens.css not found. Expected the bundled mirror at "
                f"{mirror}, or a copy under planners-review-core in the skills "
                "library or agent runtimes."
            )
        print(f"tokens: {sheet_path}")
        sheet_text = sheet_path.read_text(encoding="utf-8")
        template = template.replace(
            token_placeholder,
            f"/*===DSH_TOKENS_BEGIN===*/\n{sheet_text.rstrip()}\n/*===DSH_TOKENS_END===*/",
        )

    # Keep user-provided concept text from terminating the script tag.
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    marker = "/*__ATLAS_DATA__*/"
    if marker not in template:
        raise SystemExit(f"template missing marker: {marker}")
    output = template.replace(marker, f"window.ATLAS = {payload};")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8")
    print(f"wrote {args.output}")

    if not args.no_markdown:
        md_path = args.markdown if args.markdown is not None else args.output.parent / "index.md"
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text(render_markdown(data, obsidian=args.obsidian), encoding="utf-8")
        print(f"wrote {md_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
