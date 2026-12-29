# skills/backend/ — 使用约定

本目录放**后端工程**规范：分层、接口契约、数据库迁移、可靠性。

## 与前端 skill 的对称关系

```text
skills/frontend/frontend-layering   ←→   skills/backend/backend-layering
   views / composable / api          handler / logic / repo
   依赖只向内、外层编排内层算账
```

两侧共用同一条原则：**外层编排，内层算账；依赖单向，内层不认识外层。**
改一个功能时，前后端各自读对应的 layering skill。

## 铁律（跨所有后端 skill）

1. **项目既有约定优先于通用最佳实践**：仓库已有 `.cursor/rules` / `CLAUDE.md` / `AGENTS.md` 时以仓库为准，本目录只补判断方法。
2. **先 Grep 再写**：禁止复制仓库里已存在的错误码、常量、工具函数。
3. **先想落点再写代码**：不知道放哪层，先读 `backend-layering` 的落点判断表。
4. **契约先于实现**：新接口先定资源、字段、错误码，再写 handler/logic。
5. **不可逆操作必须留回滚预案**：删表删列、破坏性接口变更。
6. **「不该做什么」写下来**：如「v15 不同步 v16」「禁止自启 demo 服务」这类项目规则，比正例更能防事故。

## Skill 清单

| Skill | 管什么 | 何时触发 |
| ------- | -------- | ---------- |
| [`backend-layering`](./backend-layering/) | Handler→Logic→Repo→Model 分层、依赖矩阵、落点判断、内存适配器测试 | 新增接口/功能、代码放哪层、controller 变胖、依赖循环、单测要连库 |
| [`api-design`](./api-design/) | 资源命名、HTTP 语义、统一响应体、错误码、分页、幂等、版本兼容 | 加/改接口、定响应结构、加错误码、设计分页、处理幂等 |
| [`db-migrations`](./db-migrations/) | 迁移文件命名、goose 格式、幂等 SQL、大表变更、回滚、评审清单 | 写 SQL、建表改表、加索引、回填、发版合包 |
| [`reliability`](./reliability/) | 结构化日志、trace、指标/SLO、超时、重试、熔断降级、优雅关闭 | 加日志/监控、接下游、写重试、排查偶发超时与雪崩 |

## 尚未建立（后置，避免过早分裂）

| 候选 skill | 为什么先不建 |
| ------------ | -------------- |
| `testing` | 测试策略散落在各层 skill 里（内存适配器、契约测试）；等触发明显重叠再抽 |
| `schema-design` | 类型与索引选择暂放 `db-migrations` 的「类型选择速查」；PG 专有细节按需再拆 |
| `go-*` / `python-*` / `node-*` 语言专项 | 语言差异写成各 skill 的「按栈叠加」小节，避免同一件事出现多份权威版本 |
| `security` | 目前只有认证/越权/脱敏零散需要，先并入 `api-design` 与 `reliability`；需求明确后再单立 |

**判据**：同一件事要出现在 2 个以上 skill 时，才值得拆新 skill；否则会互相覆盖。

## 上游参考（均为 MIT，可重写不可照抄）

| 来源 | 借什么 | 注意 |
| ------ | -------- | ------ |
| `wshobson/agents` → `backend-development/skills/architecture-patterns` | Clean/Hexagonal/DDD、依赖方向、内存适配器测试、越界症状清单 | 最有价值的是 troubleshooting 段 |
| 同上 → `backend-development/skills/api-design-principles` | REST 命名、HTTP 语义、版本策略、分页、错误格式 | 跳过 GraphQL 部分 |
| 同上 → `database-design/skills/postgresql-table-design` | 类型选择、FK 手动建索引、唯一约束与 NULL、分区 | PG 专有，MySQL 需改写 |
| 同上 → `observability-monitoring/skills/*` | tracing、prometheus、SLO | 合成到 `reliability` |
| 同上 → `python-development/skills/*` | 项目结构、类型、错误处理、resilience | 只作参考，不整包搬 |
| 外部权威 | 12-Factor App、Google API Design Guide、Microsoft REST API Guidelines、OWASP API Security Top 10、use-the-index-luke | 作为引用锚点，不抄正文 |

**不要参考**：`wshobson/agents` 的 `database-migrations`（只有 agent/command，没有 skill）、
`unit-testing` 与 `code-refactoring`（同样只有 agent）。

## 本工作区里可直接取用的真实规范

| 仓库 | 文件 | 可抽什么 |
| ------ | ------ | ---------- |
| `bid-engine` | `.cursor/rules/rule.mdc`、`CLAUDE.md` | 四层分层、fx 注入、`errorx` + 错误码注册、consts 环境变量、goose 迁移（down 全注释）、V2 优先、变更验证流程 |
| `process-service` | `.cursor/rules/*.mdc` | 环境隔离（v15 不同步 v16）、禁止自启 demo 服务、「不该做」类禁令 |
| `docx-server` | `.cursor/rules/no-reinvent.mdc` | 先 Grep 再写、禁止复制既有工具 |
| `db-migrations` | 迁移目录 | 文件命名与时间戳约定、发版合包 |

这些是**踩过坑的规则**，比任何开源 skill 都准；新增 skill 时应优先抄它们，再补通用方法。
