# ADR 参考：双读设计、评审、流程

## 为何改成「人机双读」

传统 5 段式 Context→Decision 对人友好度一般（结论靠后），对 Agent 更差（无稳定元数据、无编码约束）。

| 机制 | 对人 | 对 Agent |
| --- | --- | --- |
| YAML frontmatter | 可忽略 | 过滤 status/tags、引用 id |
| Decision 置顶 | 30 秒抓结论 | `decision` 字段可嵌入上下文 |
| Agent Contract | 人看「禁区」 | 编码前当硬约束 / 自检清单 |
| 表格式 Consequences/Alternatives | 扫读 | 结构稳定，少幻觉散文 |
| 篇幅预算 | 降噪 | 少占 context window |
| 索引含一句话决策 | 目录党 | 批量检索候选 ADR |

**Agent 利用率最高的一段是 Agent Contract**，不是 Context 故事。缺这一段，ADR 只是给人看的考古笔记，Agent 下次改代码仍会重新发明轮子。

## 人查看效率技巧（作者侧）

1. 标题即结论（「迁 Rspack」而非「关于构建工具的一些想法」）
2. 打开即 Decision + Contract；Context 证明题，别写成小说
3. 代价用表，避免喜报体
4. 聊天回复先摘要块再路径（见 SKILL「对用户的对话输出」）

## 评审会议

**会前**：提前 2 工作日发草稿；至少 Decision + Contract + Alternatives。  
**会中**：≤60 分钟；质疑 > 介绍；当场 Accepted / Rejected / 再约。  
**会后 24h**：更新 status/deciders/反对意见入 Alternatives；公告；刷新索引。

## ADR ↔ RFC ↔ PR

| 流程 | 解决 | 详细度 |
| --- | --- | --- |
| ADR | 为什么 | ≤1 页；有 Contract |
| RFC / Design Doc | 怎么做 | 可很长 |
| PR | 落地 diff | 关联 `ADR-NNNN` |

链路：痛点 → ADR Accepted →（可选）RFC → PR 遵守 Contract → 回看代价是否兑现。

## Status

| 状态 | 含义 |
| --- | --- |
| Proposed | ≤30 天必须结案 |
| Accepted | 执行中；Contract 生效 |
| Rejected | 关掉并保留否决理由 |
| Deprecated | 过时未替换 |
| Superseded | 被新 ADR 替换（填 `supersedes` / 正文链接） |

## 前端更需要 ADR（背景）

栈迭代快、决策可逆性差、新人易误重构、选型密度高。无 ADR 则同一问题被问到天荒地老。

## 铁律

1. 人先看 Decision；Agent 先执行 Contract  
2. 必须有代价  
3. 反向决策也要有 MUST NOT  
4. 多候选四维打分  
5. Proposed ≤ 30 天  
6. 影响半年以上才值得写  
7. `docs/adr/` + 编号文件 + 带一句话决策的索引  
