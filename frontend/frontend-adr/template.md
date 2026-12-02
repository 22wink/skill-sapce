# ADR 双读空白模板

复制为 `docs/adr/NNNN-short-title.md`。尖括号内容替换掉；勿留占位空话。

```markdown
---
id: ADR-NNNN
title: <结论型短标题，如「主项目构建迁 Rspack 1.x」>
status: Proposed
date: YYYY-MM-DD
deciders: [name1, name2]
tags: [build]
decision: "<≤120字：选了什么 + 为何>"
supersedes: []
related: []
retroactive: false
---

# ADR-NNNN：<与 title 一致>

## Decision

**<一句话选择>**。<一句话理由>。

- 理由1
- 理由2
- 理由3（可选）

## Agent Contract

实现本决策及相关代码时：

**MUST**

1. …
2. …

**MUST NOT**

1. …
2. …

## Context

- 业务动机：…
- 现状痛点：…
- 硬约束：…（性能 / 成本 / 时间 / 兼容）
- （≤5 条）

## Consequences

| 类型 | 条目 |
| --- | --- |
| 好处 | … |
| 好处 | … |
| 代价 | …（至少 1 条） |
| 代价 | … |
| 治理 | … |

## Alternatives

| 方案 | 否决理由 |
| --- | --- |
| A | … |
| B | … |

## References

- …
```

### 索引行模板（写入 `docs/adr/README.md`）

```markdown
| NNNN | Accepted | build, ci | 主项目增量迁 Rspack 1.x | YYYY-MM-DD |
```

### 四维打分附录（多候选时附在 References 下）

| 维度 | 权重 | 候选1 | 候选2 | 候选3 |
| --- | --- | --- | --- | --- |
| 能力匹配 | 35% | | | |
| 生态成熟度 | 25% | | | |
| 团队心智成本 | 20% | | | |
| 迁移成本 | 20% | | | |
| **加权总分** | 100% | | | |
