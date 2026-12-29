---
name: db-migrations
description: >-
  数据库迁移与表结构变更规范：迁移文件命名与时间戳约定、goose/同类工具的上/下脚本格式、
  幂等 SQL 写法、可回滚设计、大表与在线变更策略（加列/改类型/加索引/回填）、
  测试数据与生产数据分离、发版合包、迁移评审清单与回滚预案。
  在新增/修改迁移 SQL、建表改表、加索引、字段回填、发版合包、
  或用户提到 migration / 迁移 / 建表 / 改表 / 加字段 / 加索引 /
  回填 / 数据修复 / goose / DDL / 版本升级 / 回滚 时必须调用。
---

# 数据库迁移（DB Migrations）

> 一句话：**迁移是代码的一部分，必须可评审、可重放、可回滚。**
> 上线前先问：这条 SQL 在 1000 万行表上跑多久？失败回滚成什么样？

上游参考：`wshobson/agents` 的 `database-migrations` 只有 agent/command **没有 skill**，
`database-design/skills/postgresql-table-design` 提供了类型与索引选择依据（MIT）。
本 skill 的主体来自仓库既有约定与通用实践。

## When to use

- 新增表、加字段、改类型、加索引、改约束
- 数据回填 / 数据修复脚本
- 大表在线变更，担心锁表
- 发版合包（多迁移合并成一次执行）
- 需要写回滚脚本 / 回滚预案
- 提到 migration、迁移、建表、改表、DDL、加索引、回填、回滚

## 文件与命名

| 约定 | 说明 |
| ------ | ------ |
| 位置 | 统一目录（如 `sql/v2/`、`db/migrations/`），**不按日期/模块建子目录** |
| 命名 | `<时间戳>_<snake_case_描述>.sql`，如 `20260629100000_add_order_cancel_reason.sql` |
| 顺序 | 时间戳单调递增；同一发版内按文件名排序执行 |
| 一个迁移一个目的 | 不要「顺手」在同文件里改无关表 |
| 与代码同分支 | 同一功能的结构变更和代码一起提 PR |

## 脚本格式（goose 风格）

```sql
-- +goose Up
-- +goose StatementBegin
ALTER TABLE orders ADD COLUMN cancel_reason TEXT;
-- +goose StatementEnd

-- +goose Down
-- -- +goose StatementBegin
-- ALTER TABLE orders DROP COLUMN cancel_reason;
-- -- +goose StatementEnd
```

本仓库约定：**`+goose Down` 整段默认注释**（每行前加 `--`），需要回滚时手工取消注释。
理由：避免误执行 down 丢数据；但**必须真写过并考虑过**，不能空着。

## 可回滚设计

| 变更 | 回滚难度 | 要点 |
| ------ | ---------- | ------ |
| 加列（可空） | 低 | down 删列即可；但删列会丢已写入数据 |
| 加列（NOT NULL + 默认） | 中 | 大表加默认值需注意锁与重写 |
| 加索引 | 低 | 删索引即可；大表用并发建索引 |
| 改列类型 | **高** | 反向转换可能丢精度，需预案 |
| 删列 / 删表 | **不可逆** | 先改名 / 下线观察，再删 |
| 数据回填 | 中 | 需要反向脚本或备份 |

**不可逆变更必须写清**：在 PR 描述里写明「此迁移不可回滚，回滚方式为恢复备份」，
并确认有备份。

## 幂等与可重放

迁移应当能安全地**重放**（本地环境重建、失败重跑）：

```sql
-- +goose Up
-- ✅ 幂等
CREATE TABLE IF NOT EXISTS order_notes (...);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders (status);

-- 数据变更优先幂等写法
INSERT INTO dict (code, label)
SELECT 'ORDER_CANCELED', '已取消'
WHERE NOT EXISTS (SELECT 1 FROM dict WHERE code = 'ORDER_CANCELED');

UPDATE orders SET cancel_reason = 'unspecified'
WHERE cancel_reason IS NULL;
```

注意：MySQL 没有 `CREATE INDEX IF NOT EXISTS`，用 `information_schema` 判断或依赖版本约束。

## 大表变更策略

| 操作 | 风险 | 做法 |
| ------ | ------ | ------ |
| 加列 | 低–中 | MySQL 8 多数场景 instant；避免同时给大表加 `NOT NULL` 无默认 |
| 加索引 | 锁写 | PostgreSQL `CREATE INDEX CONCURRENTLY`；MySQL `ALGORITHM=INPLACE, LOCK=NONE` |
| 改类型 | 重建表 | 新增列 + 双写 + 回填 + 切读 + 删旧列（四步） |
| 加约束 | 全表校验 | 先加 `NOT VALID`（PG）再 `VALIDATE`；MySQL 分步 |
| 回填 | 长时间锁/写放大 | 分批 `LIMIT` 循环 + 断点续跑，避免单事务百万行 |
| 删列 | 不可逆 | 先停止读写（代码层），观察一个版本再删 |

**分批回填模板**：

```sql
-- 每次处理 N 行，重复执行直到影响行数为 0
UPDATE orders
SET cancel_reason = 'legacy'
WHERE id IN (
  SELECT id FROM orders WHERE cancel_reason IS NULL LIMIT 1000
);
```

配一段脚本循环 + 进度日志；不要在生产上用一条语句扫全表。

## 数据与结构分离

- **结构变更**与**数据变更**尽量拆成两个迁移文件（回滚粒度不同）。
- 测试/种子数据不进生产迁移目录（用单独的 seed 机制）。
- 数据修复脚本必须**可重复执行**且**可审计**（记录影响行数）。

## 发版合包

| 场景 | 做法 |
| ------ | ------ |
| 一次发版含多个迁移 | 按时间戳顺序执行，失败即停（不留半迁移状态） |
| 合包（squash） | 只合**尚未上生产**的迁移；已上线的绝不合并 |
| 重复执行 | 迁移工具记录版本表；不要手工改版本表 |
| 回滚发版 | 先回滚代码还是先回滚库？**通常先回滚代码（向前兼容）**，库变更尽量保留 |

## 评审清单

### SQL 本身

- [ ] 文件命名/时间戳符合约定，位置正确
- [ ] Up / Down 都有；Down 已认真写过（哪怕默认注释）
- [ ] 幂等（可重放）
- [ ] 一条迁移只做一个目的
- [ ] 大表操作有预估耗时与锁影响
- [ ] 加索引的列与查询模式匹配（联合索引最左前缀）
- [ ] `NOT NULL` 新列有默认值或分步回填
- [ ] 不可逆操作已在 PR 说明并确认有备份

### 配套

- [ ] 代码里的读写已适配新结构（字段改名/新增）
- [ ] 回填脚本可分批、可续跑
- [ ] 有回滚预案（先代码后库 / 或明确不可回滚）
- [ ] 监控到位（失败告警、慢查询）
- [ ] 环境已按顺序验证（本地 → 测试 → 预发）

## 常见坑

| 坑 | 后果 | 避免 |
| ---- | ------ | ------ |
| 大表直接 `ALTER ... MODIFY` | 长时间锁表 | 四步走新增列方案 |
| 回填放单事务 | 事务日志膨胀、锁久 | 分批提交 |
| 加 `NOT NULL` 无默认 | 既有行不合法，或全表重写 | 先可空 → 回填 → 加约束 |
| 改了已上线迁移文件 | 版本表与实际不一致，环境漂移 | 已上线只加新迁移 |
| 外键列没建索引 | 删除/更新主表全表扫 | 手动补索引（PG/MySQL 都不自动建） |
| `down` 写错顺序 | 依赖对象未删先删主表 | 逆序执行，先删引用 |
| 索引重复 | 写放大、优化器困惑 | 上线前查 `pg_indexes` / `SHOW INDEX` |
| 时区/精度类型不当 | 时间错乱、金额误差 | `timestamptz`、`NUMERIC`（见下） |

## 类型选择速查

| 数据 | 用 | 避免 |
| ------ | ----- | ------ |
| 主键 | `BIGINT`（identity/自增），分布式用 `UUID` | `INT`（易溢出）、`serial`（PG 旧式） |
| 金额 | `NUMERIC(19,4)` / `DECIMAL` | `FLOAT`/`DOUBLE` |
| 时间点 | `TIMESTAMPTZ`（PG）/ `DATETIME(3)`（MySQL，统一时区） | 无时区的时间戳 |
| 字符串 | `TEXT` / `VARCHAR(n)` 合理上限 | 过长定长 `CHAR(n)` |
| 布尔 | `BOOLEAN` / `TINYINT(1)` | 字符串 `'Y'/'N'` |
| 枚举 | 小且稳定：枚举类型；会演化：`TEXT` + 校验或字典表 | 频繁 `ALTER TYPE` |
| 半结构化 | `JSONB`（PG，可索引）/ `JSON`（MySQL） | 把核心查询字段塞 JSON |

## 与其他 skill 的分工

| 关心什么 | 用哪个 skill |
| ---------- | -------------- |
| 迁移文件、SQL 写法、变更策略 | 本 skill |
| 代码在哪层读写（事务边界、repo） | `skills/backend/backend-layering` |
| 接口字段与错误码 | `skills/backend/api-design` |
| 迁移失败告警、慢查询监控 | `skills/backend/reliability` |
