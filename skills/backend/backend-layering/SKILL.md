---
name: backend-layering
description: >-
  后端分层与依赖方向规范：Handler/Controller → Logic/Service → Repo → Model 四层职责与
  依赖矩阵、新功能落点判断表、DTO 与 Model 隔离、依赖注入装配、错误码分层、
  用内存适配器做单测、controller 变胖等常见越界症状的修法。
  在新增接口/功能、纠结代码放哪层、controller 逻辑变多、repo 里写业务、
  model 里加装饰器、依赖循环、单测要连数据库、或用户提到 分层 / 分层架构 /
  Handler Logic Repo / service 层 / 依赖方向 / 依赖注入 / 这个逻辑放哪 /
  controller 太胖 / 整洁架构 / clean architecture / hexagonal 时必须调用。
---

# 后端分层与依赖方向（Backend Layering）

> 一句话：**依赖只向内；内层不知道外层存在。**
> Handler 只认 HTTP，Logic 只认业务，Repo 只认存储，Model 只认数据形状。

与前端同构：`skills/frontend/frontend-layering` 管「view / composable / api」，
本 skill 管「handler / logic / repo」。两侧共用同一条真理：**外层编排，内层算账**。

上游参考：`wshobson/agents` → `backend-development/skills/architecture-patterns`（MIT，Clean / Hexagonal / DDD）；
落地约定取自本项目仓库既有 `.cursor/rules` 与 `CLAUDE.md`（**项目约定优先于通用最佳实践**）。

## When to use

- 新增接口 / 功能，不知道从哪层开写
- `handler` 里出现 `if` 业务分支、事务、多次 repo 调用
- `repo` 里出现业务判断（"只有未支付才能取消"）
- `model` 上挂了 ORM/框架装饰器，被各处直接复用
- 出现 `import cycle` / 依赖图成环
- Logic 单测要连数据库、要起容器
- 想让 LLM 生成的代码"一次放对位置"
- 提到 分层、Handler/Logic/Repo、service 层、依赖方向、依赖注入、controller 太胖

## 四层职责

| 层 | 只做 | 明确不做 |
| ---- | ------ | ---------- |
| **Handler** | 解析请求（bind/校验）、调用一个 Logic、映射响应、错误转 HTTP | 业务规则、事务、多次 repo 调用、数据拼接 |
| **Logic** | 业务规则、编排多个 repo、事务边界、DTO 转换、领域校验 | HTTP 概念（状态码、header）、SQL、直接操作 ORM 会话 |
| **Repo** | 数据存取、查询构造、行到 Model 映射 | 业务判断、跨聚合编排、HTTP/日志之外的副作用 |
| **Model** | 数据结构、表结构映射、DTO 声明 | 业务方法（含校验）、框架路由、依赖注入标记 |

**判据**：一层只回答一个问题 —— Handler「请求长什么样」，Logic「业务允不允许」，
Repo「数据怎么取」，Model「数据长什么样」。

## 依赖方向矩阵

```text
   HTTP / RPC
      │
      ▼
 ┌─────────┐
 │ Handler │
 └────┬────┘
      ▼
 ┌─────────┐      ┌──────────────┐
 │  Logic  │─────►│ DTO / Types  │
 └────┬────┘      └──────────────┘
      ▼
 ┌─────────┐
 │  Repo   │
 └────┬────┘
      ▼
 ┌─────────┐
 │  Model  │  ← 最内层，谁都能用，它不认识任何人
 └─────────┘
```

| 从 ↓ / import → | Handler | Logic | Repo | Model | DTO |
| --- | --- | --- | --- | --- | --- |
| **Handler** | — | ✅ | ❌ | ✅ | ✅ |
| **Logic** | ❌ | ✅（同层） | ✅ | ✅ | ✅ |
| **Repo** | ❌ | ❌ | ✅ | ✅ | ⚠️ 仅出参装配 |
| **Model** | ❌ | ❌ | ❌ | ✅ | ❌ |

三条硬规则：

1. **Handler 不许 import Repo**。需要两段数据就在 Logic 里编排。
2. **Repo 不许 import Logic**。业务规则漏进来了，说明规则写错层。
3. **Model 不许 import 任何一层**。它是最内层，只描述形状。

**依赖注入方向**：`Handler` 依赖 `Logic 接口`，`Logic` 依赖 `Repo 接口`（依赖倒置）。
Go 用 `fx`；Python 用 `Depends` / 构造注入；Node 用 NestJS `@Injectable`。

## 新功能落点判断表

按顺序问，命中即停：

| # | 这段代码 | 放哪 |
| --- | --- | --- |
| 1 | 读 body / query / path 参数、类型校验 | Handler |
| 2 | 调用一次 Logic、把结果映射成响应体 | Handler |
| 3 | HTTP 状态码 / WPS 之类协议适配 | Handler |
| 4 | "只有 X 状态才能 Y" / 额度 / 权限的业务判断 | Logic |
| 5 | 编排 2 个以上 repo | Logic |
| 6 | 事务边界（begin/commit/rollback） | Logic |
| 7 | Model ↔ DTO 转换 | Logic（复杂转换落 `types/dto`） |
| 8 | SQL / 查询构造 / 分页参数拼装 | Repo |
| 9 | 一次数据库/外部存储访问 | Repo |
| 10 | 表结构、字段 tag、纯数据结构 | Model |
| 11 | 跨层传递的复合结构 | DTO（`types/dto`） |

最常见四条错位：

- **事务写在 Handler**：应把"多个 repo 写入"收进 Logic，事务边界也在 Logic。
- **拼接响应在 Handler**：Handler 只做映射，字段组装、状态文案由 Logic/DTO 出。
- **业务判断写在 Repo**：`WHERE status = 'UNPAID'` 是查询条件（合理），
  "若非未支付则抛错"是业务规则（应在 Logic）。
- **Model 当 DTO 用**：把 ORM 实体直接返回给前端 → 内部字段泄漏、改动互相牵连。

## 用内存适配器做单测（分层的验收标准）

分层的真正价值：**Logic 测试不需要数据库、容器、网络**。

```go
// 定义接口（在 Logic 侧声明，Repo 实现）
type OrderRepo interface {
    FindByID(ctx context.Context, id string) (*model.Order, error)
    UpdateStatus(ctx context.Context, id string, st string) error
}

// 测试用内存实现
type memOrderRepo struct{ m map[string]*model.Order }

func (r *memOrderRepo) FindByID(_ context.Context, id string) (*model.Order, error) {
    o, ok := r.m[id]
    if !ok { return nil, errorn.NotFound }
    return o, nil
}
func (r *memOrderRepo) UpdateStatus(_ context.Context, id, st string) error {
    r.m[id].Status = st
    return nil
}

func TestCancelOrder(t *testing.T) {
    repo := &memOrderRepo{m: map[string]*model.Order{
        "1": {ID: "1", Status: "PAID"},
    }}
    logic := NewOrderLogic(repo)

    _, err := logic.Cancel(context.Background(), "1")
    if !errors.Is(err, errorn.OrderCannotCancel) {
        t.Fatalf("want cannot-cancel, got %v", err)
    }
}
```

判据：

- Logic 单测里出现 `sql.Open` / `dockertest` / `httptest` → 分层破了（Logic 里混入 HTTP/DB）。
- 需要 mock 具体 struct 而非接口 → 说明 Logic 依赖了实现。

Python 等价：`Protocol` / `ABC` + 内存实现；Node：接口 + `InMemoryOrderRepo`。

## 常见越界症状与修法

| 症状 | 根因 | 修法 |
| ------ | ------ | ------ |
| `ImportError` / `import cycle` 在 logic ↔ repo | Logic 依赖了具体实现 | 抽接口放 Logic 侧（或独立 `ports` 包），Repo 实现它 |
| 实体上出现 ORM 装饰器（`Column()`、`@Entity`） | Model 与持久化耦合 | 另建持久化模型，在 Repo 里 `toEntity()` 映射 |
| Controller/Handler 越写越长 | 业务漏进传输层 | 把分支与编排下沉 Logic，Handler 只留 parse→call→map |
| Logic 方法 300 行、参数 8 个 | 职责过宽 | 按用例拆方法/拆 Logic（`OrderQueryLogic` / `OrderWriteLogic`） |
| Repo 返回 DTO | Repo 越到展示层 | Repo 只返 Model，DTO 装配归 Logic |
| 值对象校验太晚（存库才报错） | 校验缺在构造 | 在构造函数/工厂里校验，非法值无法构造 |
| 跨模块直接 import 实体 | 上下文边界丢失 | 用 ID / DTO 交互；跨模块走接口 |
| 所有错误都返回 500 | 错误码没有分层注册 | 领域错误码 + `errorx`，Handler 统一映射（见 `skills/backend/api-design`） |

## Go 项目落地（本项目约定）

| 事项 | 约定 |
| ------ | ------ |
| 目录 | `app/internal/handler/<v2>/<admin | client>` · `logic/` · `repo/` · `app/model/` |
| 接口声明位置 | Logic 接口定义在 Handler 侧（消费方声明），Logic 实现它 |
| DI | `provider.go` + `fx.Module` + `fx.Annotate(... fx.As(interface))` |
| 错误 | `utils/errorx` + 错误码注册；`handle.HandleError` 统一转响应 |
| 日志 | `utils/logs`；Handler/Logic 记关键操作，Repo 不记业务日志 |
| 上下文 | `dto.Context` 传递 UserID / Token 等，不塞 gin.Context |
| 环境变量 key | 必须在 `app/types/consts/consts.go` 声明 |

> 若仓库已有 `.cursor/rules` / `CLAUDE.md`，以仓库为准；本表只补通用判断。

## 反模式

1. Handler 里 `for` 求和、`if` 判断业务状态
2. Logic 里直接 `db.Raw("SELECT ...")`（SQL 漏层）
3. Repo 里 `if order.Status != "UNPAID" { return err }`
4. Model 上加路由/序列化框架标记，被各处直接对外返回
5. Logic 返回 `*gin.Context` / `http.Request`
6. 三层都各自计算一遍同样的展示文案
7. 为了"少写一个层"把 Repo 内联进 Logic（后续无法替换、无法单测）
8. 依赖注入里 Handler 直接注入具体 Repo struct

## 校验清单

**写代码时**

- [ ] 新增函数能一句话说清属于哪层
- [ ] Handler 只调一次 Logic（编排 2 个 repo 的 → 下沉）
- [ ] 事务边界在 Logic
- [ ] Repo 里没有业务判断，只有查询条件
- [ ] Model 不含业务方法与框架装饰器
- [ ] 对外响应走 DTO，不直接返 ORM 实体

**提交前**

- [ ] 依赖图无环（`go list -deps` / `import-linter`）
- [ ] Logic 单测不连数据库
- [ ] 新增错误码已注册并在 Handler 正确映射
- [ ] 日志与 trace 在 Handler/Logic，不在 Repo 里刷业务日志

## 与其他 skill 的分工

| 关心什么 | 用哪个 skill |
| ---------- | -------------- |
| **后端**分层、落点、依赖方向 | 本 skill |
| 接口契约、响应体、错误码、分页 | `skills/backend/api-design` |
| SQL 文件、迁移、变更策略 | `skills/backend/db-migrations` |
| 日志/trace/指标/超时重试 | `skills/backend/reliability` |
| **前端**的分层与状态归属 | `skills/frontend/frontend-layering` |
