# Knowledge Graph（领域认知图谱规范 v2）

## 一、从核心问题与第一性原理出发

图谱的根节点是用户的**核心研究问题（`question`）**，而不是整个学科的百科目录。在展开分支树之前，必须先明确 2~4 条决定该领域演化的**第一性原理（`first_principles`）**。

```text
question + first_principles
  -> branch (核心决策维度)
    -> concept / decision / dimension / keyword
      -> cues + distinctions + anti_patterns
        -> decision_rule + prompt
          -> verified source_ids & examples
```

## 二、树状主干 + 语义关系边 + 横向权衡

1. **树状主干（`branch` + `parent`）**：表达从一般到具体、从问题到子决策的包含关系。严禁出现循环引用或悬空 `parent`。
2. **有意义的跨分支边（`edges`）**：仅当树状结构无法表达关键关系时才添加，每条边必须回答读者的真实疑问：
   - `includes`（包含）
   - `depends on`（依赖前置条件）
   - `contrasts with`（直接对立或互斥流派）
   - `responds to`（为解决另一概念的缺陷而演进）
3. **横向权衡矩阵（`tradeoffs`）**：当一个决策下存在多个竞争流派或技术方案时，用 `tradeoffs` 明确每个方案的 `pros / cons / best_for`，避免把权衡硬塞进零散节点里。

## 三、节点角色与深化状态

- **Node `kind`**：
  - `decision`：用户必须做出的关键判断或选型。
  - `dimension`：改变该判断的核心变量。
  - `concept`：领域内被命名的核心机制、理论或流派。
  - `keyword`：高密度杠杆词——既命名核心概念，又能直接转化为决策规则或 AI 调度指令。
- **深化状态（`depth_status`）**：
  - `shallow`：Quick 模式或初建骨架中尚未深挖的节点，便于后续通过 Drill-down 模式增量补全。
  - `deep`：已通过一手检索、边界辨析与出处核验的深度节点。
- **证据置信度（`confidence`）**：
  - `verified`（一手权威出处可查）、`disputed`（流派争议，需列明双方立场）、`unverified`（暂缺一手出处）、`coined`（为便于理解归纳的自造框定词）。

## 四、停止扩展的边界

当新增术语不再改变用户的核心判断、权衡认知或可执行指令时，立即停止在该分支继续展开。允许通过 Drill-down 模式在后续按需下钻，绝不追求一次性把全学科画成无法阅读的巨网。
