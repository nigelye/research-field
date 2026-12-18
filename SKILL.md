---
name: keywords
description: 深度领域研究与杠杆词图谱系统（keywords v2）——先通过内置迷雾导航与多 Agent 并行一手调研建立领域认知模型（第一性原理、流派演进、Trade-off 权衡矩阵、常见误区与权威溯源），再提炼可落地的决策规则与 AI 杠杆词手柄。当用户输入 /keywords、说"领域研究"、"深度调研某个领域"、"系统吃透某陌生领域"、"构建某领域知识图谱/杠杆词图谱"、或对已有图谱要求"继续下钻/深挖某分支"时调用。支持快速建图（Quick）、深度研究（Deep）与增量下钻（Drill-down）三种模式，输出可检索 Markdown 报告 + 单文件交互式 HTML 看板。
---

# Keywords v2：深度领域研究与杠杆词系统

> 来源与演进：基于阿祖不看 TVC（https://demyth.info）开源的 `keywords` v1 升级演进为 v2 深度领域研究系统。保留「问题驱动 + 边界辨析 + 双视图交付」精华，内置完整的迷雾导航、多 Agent 并行一手调研、全领域认知模型与硬门禁校验。

将任意陌生或复杂领域（技术/AI/架构、商业/行业/策略、设计/视觉/创作、学术/跨学科），系统沉淀为一份**有第一性原理、有流派权衡、有一手溯源、且能直接指导决策与指挥 AI 的领域研究包与交互图谱**。

---

## 一、核心理念：先建认知模型，再提炼行动手柄

真正吃透一个陌生领域，不能只背几个表面术语，也不能陷入无边际的百科堆砌，而是要建立 **4 层递进结构**：

1. **领域第一性原理（First Principles）**：这个领域要解决的根本矛盾是什么？决定一切流派分叉的底层约束是什么？
2. **流派权衡与争议（Trade-offs & Debates）**：主流方案各自得到什么、牺牲什么？业界尚未定论的分歧在哪里？
3. **可观察证据与误区（Cues, Distinctions & Anti-patterns）**：真实世界里它长什么样？和相邻概念的决定性区别是什么？外行最常踩的坑是什么？
4. **行动与调度手柄（Decision Rule & Leverage Prompt）**：
   - **给人用**：`decision_rule`（什么时候用 / 什么时候绝对别用）
   - **给 AI 用**：$\text{专业调度指令} = \text{核心杠杆词 (Anchor)} + \text{2~3 个不可妥协的约束槽位 (Canonical Constraints)}$

---

## 二、路由判断与三种运行模式

收到请求后，先做**边界过滤**与**模式选择**：

- **不启动本流程的情况**：
  - 用户只问单一术语定义（如「什么是视觉层级？」）→ 直接回答，不建图谱。
  - 用户直接要求执行生产任务（如「帮我把这个页面改成 Bento 风格」）且未表达知识缺口 → 交给执行能力，或先简短确认是否需要补概念。
- **启动本流程时，自动匹配 3 种模式**（若用户未明说且需求偏重，可简短说明将采用哪种模式）：

| 模式 | 适用场景 | 耗时与深度 | 核心流程 |
|---|---|---|---|
| **Quick（快速建图）** | 快速扫盲、摸清陌生领域全貌与分支骨架 | ~2~3 分钟，轻量检索 | 内置 Wayfinder 定界 → 1~3 轮快速联网校验 → 产出骨架图谱（未深挖节点标 `shallow`）→ 校验编译 |
| **Deep（深度研究）** | 系统吃透领域、技术选型、行业/商业/学术深研 | 深度多轮，多 Agent 并行 | **Phase 1** 内置 Wayfinder 定界（与用户确认 1 次骨架）→ **Phase 2** 按分支并行派发 `web-search-agent` 一手深挖 → **Phase 3** 交叉核验、证据分级与提炼 Trade-off → **Phase 4** 硬门禁校验 + 编译双视图 |
| **Drill-down（增量下钻）** | 对已有 `atlas.json` 的某个分支或 `shallow` 节点继续深挖 | 定向深挖单分支 | 读取原 `atlas.json` → 定向派发深挖 Agent → `merge_atlas.py` 无损合并 → 校验重编译 |

> **关键规则**：执行前必须按需阅读本 Skill 内置协议：
> - 建图定界必读：`references/wayfinder-protocol.md`
> - 并行深挖与核验必读：`references/research-protocol.md`
> - 图谱设计、杠杆词测试与可视化规范：`references/knowledge-graph.md`、`references/leverage-words.md`、`references/presentation.md`

---

## 三、全领域自适应可视化与呈现原则

打破单一领域限制，根据 `domain_type` 选择**信息密度最高、最贴合概念物理形态**的表达方式：

| 领域类型 | 优先可视化 / 结构组件 | 画幅与呈现要求 |
|---|---|---|
| **design**（设计/视觉/创作） | 360px 基准微视口 SVG 单体卡片、HTML/CSS 动效沙盒、真实成品裁剪对照 | 严禁跨概念拼多合一海报；保留 `viewBox="0 0 360 [H]"` 清晰字阶规范 |
| **tech**（技术/AI/架构） | 架构/数据流 SVG 图、状态机、代码/配置微卡片（高亮关键参数）、Trade-off 对比矩阵 | 优先把机制、边界与瓶颈画清楚，允许自适应宽度展示 |
| **business**（商业/策略/投资） | **Trade-off 权衡矩阵**、价值链/飞轮因果图、真实案例数据对照卡 | 重点呈现「核心指标、成败反例、适用边界」，不为画图而画图 |
| **academic**（学术/跨学科） | 理论演进脉络、学派争议对照表、公式与核心假设卡片 | 必须标注奠基文献与争议边界 |

---

## 四、交付物结构与 `atlas.json` Schema v2

### 1. 标准交付目录结构

```text
<atlas-folder>/
├── index.md              # 领域深度研究报告 + 检索索引（供人阅读 / AI grep）
├── research_notes.md     # 原始一手调研证据包、检索记录与争议备忘（Deep 模式必产）
├── media/                # 单节点可视化素材库（SVG / 图片 / 图表，按需生成）
├── atlas.json            # 严格遵循 Schema v2 的结构化数据源（完全向后兼容 v1）
└── viewer.html           # build_viewer.py 编译生成的单文件交互式看板
```

### 2. `atlas.json` Schema v2 完整契约

```json
{
  "title": "图谱标题 (string, 必填)",
  "question": "本图谱解决的核心问题 (string, 必填)",
  "mode": "quick | deep (string, 推荐必填)",
  "domain_type": "tech | business | design | academic | general (string, 推荐必填)",
  "first_principles": [
    "该领域的底层第一性原理 / 核心矛盾 1 (string, Deep 模式必填)"
  ],
  "tradeoffs": [
    {
      "dimension": "核心权衡维度，如「一致性 vs 延迟」或「定价模式」",
      "options": [
        {
          "name": "流派 / 方案名",
          "pros": "核心收益",
          "cons": "必然代价",
          "best_for": "最佳适用边界"
        }
      ]
    }
  ],
  "debates": [
    {
      "topic": "业界尚未定论的核心争议",
      "positions": ["立场 A 及依据", "立场 B 及依据"]
    }
  ],
  "branches": [
    {
      "id": "branch-id (kebab-case, 必填)",
      "label": "分支名称 (string, 必填)"
    }
  ],
  "nodes": [
    {
      "id": "node-id (全局唯一 kebab-case, 必填)",
      "label": "中英文名称 (string, 必填)",
      "kind": "keyword | decision | dimension | concept (必填)",
      "branch": "所属 branch-id (必填)",
      "parent": "父级 node-id (选填，构建层级树)",
      "depth_status": "shallow | deep (选填，默认 deep)",
      "confidence": "verified | disputed | unverified | coined (Deep 模式必填)",
      "source_ids": ["src-1"],
      "summary": "一句话核心本质解释 (必填)",
      "why": "为什么成立 / 解决什么核心痛点 (选填)",
      "cues": ["真实世界可观察到的客观特征 (string)"],
      "distinctions": [
        {
          "label": "不是...",
          "text": "与最易混淆相邻概念的决定性区别"
        }
      ],
      "anti_patterns": ["外行常见误区或错误用法 (string)"],
      "decision_rule": "什么时候用 / 什么时候绝对别用 (string)",
      "prompt": "可直接调度 AI 的指令模板，带关键约束槽位 (string)",
      "examples": [
        {
          "title": "案例或图解标题",
          "caption": "一句话解读",
          "src": "media/xxx.svg (选填，若填则文件必须存在)",
          "type": "image",
          "alt": "无障碍说明"
        }
      ]
    }
  ],
  "edges": [
    { "from": "node-a", "to": "node-b", "relation": "depends on | contrasts with | includes | responds to" }
  ],
  "sources": [
    {
      "id": "src-1 (唯一标识，供节点 source_ids 引用)",
      "label": "权威出处名称 / 作者 / 文献 / 专著 (必填)",
      "url": "出处链接或书号/DOI (必填)",
      "type": "paper | doc | book | report | case | standard (选填)"
    }
  ],
  "unresolved": ["当前尚未解决或待后续下钻补充的缺口"]
}
```

---

## 五、内置工程工具命令

所有脚本均位于本 Skill 的 `scripts/` 目录下，使用 `python` 直接运行：

1. **硬门禁数据校验（按模式分级检查）**：
   ```bash
   python scripts/validate_atlas.py <path/to/atlas.json> --mode deep
   ```
   *支持 `--mode quick|deep`（默认自动读取 JSON 中的 `mode`）。检查结构完整、悬空/循环 `parent`、无效 `branch`/`source_ids`、缺失本地媒体文件，以及 Deep 模式下的出处覆盖率与第一性原理门禁。*

2. **增量下钻无损合并**：
   ```bash
   python scripts/merge_atlas.py <base_atlas.json> <patch_atlas.json> --output <merged_atlas.json>
   ```
   *用于 Drill-down 模式，将新深挖的子树、出处与权衡矩阵无损合并进已有 `atlas.json`，自动将升级节点的 `depth_status` 标记为 `deep`。*

3. **一键编译双视图（同步生成交互式看板 + Markdown 报告）**：
   ```bash
   python scripts/build_viewer.py <path/to/atlas.json> --output <path/to/viewer.html>
   ```
   *默认同步生成 `viewer.html` 和同目录下的完整结构化 Markdown 报告 `index.md`（包含第一性原理、Trade-off 权衡表格、争议、各分支杠杆词详解、跨分支关系、一手信源与待下钻缺口），保证 HTML 与 Markdown 100% 同步。可用 `--markdown <custom.md>` 指定路径，或加 `--obsidian` 输出带 YAML frontmatter 的 Obsidian 格式。*

4. **（可选）导出到 Obsidian 笔记**：
   ```bash
   python scripts/export_obsidian.py <path/to/atlas.json> --output <path/to/obsidian-note.md>
   ```
   *一键转为带 YAML frontmatter、层级标签与双向链接格式的标准 Obsidian 笔记，便于长期知识沉淀。*
