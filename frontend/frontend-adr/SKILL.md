---
name: frontend-adr
description: >-
  撰写并落地人机双读的 Architecture Decision Record（ADR）：YAML frontmatter + Decision-first
  正文 + Agent Contract（MUST/MUST NOT）+ 篇幅预算，写入 docs/adr/。在解决架构问题、开发新功能、
  改造老功能/老逻辑、技术选型、引入或替换核心依赖、明确「不做某方案」、或用户提到 ADR /
  架构决策 / 技术评审时必须调用本 skill。
---

# 前端架构决策记录（ADR）· 人机双读版

> ADR =「为什么选 A 不选 B」的决策快照，不是 Design Doc / PRD。  
> **目标**：人 30 秒扫完结论；Agent 能直接把约束当编码护栏。

## 双读原则（写每一份都要满足）

| 读者 | 要什么 | 本模板怎么给 |
| --- | --- | --- |
| 人 | 先看结论、代价、禁区 | Decision 置顶；表格扫读；无大段散文 |
| Agent | 可检索元数据 + 可执行约束 | YAML frontmatter；`## Agent Contract` 的 MUST / MUST NOT |

不合格信号：没有 frontmatter、没有 Agent Contract、无代价、Decision 埋在文末、超过篇幅预算。

## 何时必须启用

完成下列任一工作前/中，先判断是否写 ADR：

- 架构/工程问题（选型、边界、协议、不可逆变更）
- 新功能涉及新依赖、新模块边界、新状态/数据流范式
- 改造老逻辑且改变技术路径或长期约束
- 反向决策（明确不做 X）
- 用户要求写 ADR / 技术评审

## 工作流

```
Task Progress:
- [ ] 1. 判断：该不该写 ADR
- [ ] 2. 收敛选项 +（多候选时）四维打分
- [ ] 3. 按双读模板起草（frontmatter + Contract + 代价）
- [ ] 4. 自检篇幅与双读清单
- [ ] 5. 落盘 docs/adr/ + 更新 README 索引
- [ ] 6. 实现时遵守 Agent Contract；PR 关联 ADR-NNNN
```

### 1. 该写 / 不该写

**该写**：核心依赖引入/替换；跨团队协议；不可逆变更；反向决策；影响 ≥ 半年、后人易「好心重构」踩坑的约束。

**不该写**：命名/挪文件；纯 UI 微调；小 bug；「将来可能」猜想。

**颗粒度**：一个 ADR = 一个是/否选择。整系统「如何重构」→ RFC/Design Doc。

跳过时：回复一句「无需 ADR，原因：…」，继续实现。

### 2. 四维加权（多候选必做）

| 维度 | 权重 |
| --- | --- |
| 能力匹配 | 35% |
| 生态成熟度 | 25% |
| 团队心智成本 | 20% |
| 迁移成本 | 20% |

1–5 分 → 加权总分；结论进 Decision，表进附录或 References。

### 3. 双读输出结构（强制顺序）

完整模板：[template.md](template.md)。示例：[examples.md](examples.md)。

```text
1. YAML frontmatter     ← Agent 检索 / 过滤
2. # 标题（含结论词）
3. ## Decision          ← 人第一眼
4. ## Agent Contract    ← Agent 编码护栏（最高利用率）
5. ## Context           ← 短子弹，证明「为何现在」
6. ## Consequences      ← 表：好处 / 代价 / 治理
7. ## Alternatives      ← 表：方案 | 否决理由
8. ## References        ← 可选；含打分表
```

**篇幅预算（硬限制）**

| 区块 | 上限 |
| --- | --- |
| `decision`（frontmatter） | ≤ 120 字 |
| Decision 正文 | ≤ 2 句 + ≤ 3 条理由 |
| Agent Contract | MUST ≤ 5；MUST NOT ≤ 5；默认合计 ≤ 8 条 |
| Context | ≤ 5 条子弹 |
| Consequences 每列 | ≤ 4 条 |
| Alternatives | ≤ 4 行 |
| 全文（不含附录） | 目标 ≤ 80 行 |

超限 → 删散文，把细节链到 References / RFC，勿灌进 ADR。

**Agent Contract 写法**

- 用可执行祈使句，避免「尽量」「适当」。
- MUST = 实现时必须遵守；MUST NOT = 禁止再引入/回退的行为。
- 只写本决策带来的约束，不写通用编码规范。
- 反向 ADR 的 Contract 以 MUST NOT 为主（例：禁止上 RSC）。

**Frontmatter 必填字段**

```yaml
id: ADR-NNNN
title: ...
status: Proposed | Accepted | Rejected | Deprecated | Superseded
date: YYYY-MM-DD
deciders: [name]
tags: [build, state, ...]      # 小写 kebab，便于 grep
decision: "一句话结论"
supersedes: []                 # 或 ["ADR-00xx"]
related: []
retroactive: false             # 事后补记则为 true
```

### 4. 落盘与索引

```text
docs/adr/
  README.md
  0007-migrate-to-rspack.md
```

- 文件名：`NNNN-short-kebab-title.md`
- 读现有索引取下一编号；无则从 `0001` 建目录
- 索引表（人扫 + Agent 扫）列：

| 编号 | 状态 | 标签 | 一句话决策 | 日期 |
| --- | --- | --- | --- | --- |

仓库若已有 ADR 约定，**跟仓库**；本模板作缺省。

### 5. 与实现的关系

痛点 → 选项 → **ADR Accepted** →（复杂再）RFC → PR 挂 `ADR-NNNN` → 编码遵守 Contract。

同一次任务：先写/判定 ADR，再改代码。事后补记必须 `retroactive: true`。

## 双读自检清单（落盘前）

- [ ] 打开文件 10 秒内能读出：状态 + 选了什么 + 禁做什么
- [ ] frontmatter 字段齐全，`tags` / `decision` 可被检索
- [ ] 存在 `## Agent Contract`，且条目可当 lint 规则用
- [ ] Consequences 有**代价**（无代价 = 不合格）
- [ ] Alternatives 用表，每行有否决理由
- [ ] 未超篇幅预算；无销售文风；Proposed 有结案预期

## 反模式（出现即重写）

1. 无 Contract / 无 frontmatter  
2. Context 小说、Decision 藏尾巴  
3. 只写好处不写代价  
4. Contract 写「注意性能」等空话  
5. 颗粒度 = commit message；或一整本设计文档  
6. 永久 Proposed；事后补记不标 retroactive  

## 对用户的对话输出

需要 ADR 时，聊天里**先贴摘要块**（降低人的阅读成本），再给路径：

```markdown
**ADR-NNNN** · Accepted · tags: …
**决策**：…
**Agent 须遵守**：MUST … / MUST NOT …
**代价**：…
📄 `docs/adr/NNNN-….md`
```

然后继续实现。不需要 ADR：一句理由 + 继续。正文用中文；标识符/库名/API 保持英文。

## 附加资源

- [template.md](template.md) — 复制用空白模板  
- [examples.md](examples.md) — 迁移 / 并存 / 反向（双读版）  
- [reference.md](reference.md) — 评审、ADR↔RFC、为何双读  
