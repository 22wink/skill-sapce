---
name: frontend-layering
description: >-
  前端分层与数据流规范（框架无关，适用 Vue / React / Svelte / Angular / 小程序）：
  视图层 / 展示层 / 逻辑层 / 请求层 / 全局状态层 / 类型层六层职责、依赖单向矩阵与禁止 import、
  「这段逻辑该放哪」判断表、纯展示组件判定、请求与 loading/error 状态归属、
  业务规则下沉、URL 优先、竞态与重复请求、反模式清单。
  在纠结代码放哪个文件、业务逻辑能不能写在组件文件里、组件里能不能直接发请求、
  状态归谁管、api 层要不要格式化展示文案、跨页面状态怎么存、或者用户提到 分层 /
  分层架构 / UI 与业务分离 / 数据流 / 状态归属 / 依赖方向 / 这个逻辑放哪 /
  组件太胖 / composable 或 hook 边界 / store 滥用 / 容器组件 时必须调用。
---

# 前端分层与数据流（Frontend Layering）

> 一句话：**外层编排、内层算账；依赖只向内，内层不认识外层。**
> 展示层管「怎么显示」，逻辑层管「怎么算」，请求层管「怎么取」，视图层只做组装。

**本 skill 与框架无关。** 判断规则（依赖方向、状态归属、纯展示判定）对所有前端框架成立；
只是「具体写哪个 API」不同 —— 那部分集中在 [framework-mapping.md](framework-mapping.md)：
Vue 3 / React / Svelte / Angular 的术语、hooks 对应、表单库、提示库、路由、状态库一一对照。

## 术语中立约定

本文统一用**职责名**，具体项目按框架替换：

| 本文用 | Vue 3 | React | Svelte 5 | Angular |
| -------- | ------- | ------- | ---------- | --------- |
| 视图层 | `views/` `.vue` | `pages/` `.tsx` | `routes/` `.svelte` | 路由组件 `.ts` |
| 展示层 | `components/` | `components/` | `components/` | `components/` |
| **逻辑层** | `composables/`（`useXxx`） | `hooks/`（`useXxx`） | `*.svelte.ts` | `services/` |
| 请求层 | `api/` | `api/` | `api/` | `services/http` |
| 全局状态层 | `stores/`（Pinia） | `stores/`（Zustand 等） | `*.svelte.ts` | `services/store` |
| 类型/工具层 | `types/` `utils/` | `types/` `utils/` | `types/` `utils/` | `models/` `utils/` |

> 下文出现「逻辑层」= Vue 的 composable、React 的 custom hook，同一件事。
> 需要看具体代码时，跳到 [framework-mapping.md](framework-mapping.md)。

上游：`bulletproof-react`（[Project Structure](https://github.com/alan2207/bulletproof-react/blob/master/docs/project-structure.md)、
[State Management](https://github.com/alan2207/bulletproof-react/blob/master/docs/state-management.md)，
其分层与"状态该多内聚"的结论本身跨框架成立）；
分层原则同源参考 `wshobson/agents` → `backend-development/skills/architecture-patterns`（Clean / Hexagonal）。
前后端共用同一条「依赖方向」真理，见 `skills/backend/backend-layering`。

## When to use

- 「这段逻辑到底写在哪」—— 视图 / 展示组件 / 逻辑层 / 请求层 / 全局状态
- 单文件组件越写越胖：模板里混业务分支、挂载时连发三个请求、几十个响应式变量
- 组件直接 `import` 请求库发请求
- 一个 `loading` 状态被三个组件各持一份，各自调用一遍接口
- 想知道哪些 import 是明确禁止的（谁能 import 谁）
- 请求层返回了「已删除」「暂无数据」这类展示文案
- 全局状态里放了只在一处用到的临时状态
- 提到 分层、UI 与业务分离、数据流、状态归属、依赖方向、组件太胖

## 六层职责（先认层，再谈放哪）

| 层 | 只做 | 明确不做 |
| ---- | ------ | ---------- |
| **视图层**（views / pages） | 页面级编排：组合区块、绑定路由参数、串起逻辑层 | 业务规则、请求实现、格式化逻辑 |
| **展示层**（components） | 渲染 + 局部交互（展开、hover、选中态） | 发请求、读全局状态（纯展示型）、业务判断 |
| **逻辑层**（composable / hook） | 可复用交互 + **业务规则**：校验、派生状态、状态机、跨组件协作 | 样式、JSX/模板、直接操作 DOM（除必要焦点管理） |
| **请求层**（api） | 请求定义、参数/响应类型、错误码映射 | 展示文案、判断「要不要弹提示」、存状态 |
| **全局状态层**（store） | 跨页面 / 跨区块的**长期共享状态** | 单页临时状态、服务端缓存（用查询库）、UI 开关 |
| **类型/工具层**（types / utils） | 共享类型、DTO、纯函数 | 运行时代码带副作用、依赖任何上层 |

**边界判据**：一层只回答一个问题 —— 视图「先显示什么」，展示「长什么样」，
逻辑「怎么算」，请求「怎么取」，全局状态「谁还记得」。

## 依赖方向矩阵

```text
            ┌──────────┐
            │  视图层  │  ← 可以 import 下面全部
            └────┬─────┘
                 │
      ┌──────────┼──────────┐
      ▼          ▼          ▼
  展示层      逻辑层     全局状态层
      │          │
      │          ▼
      │       请求层
      ▼          │
   类型/工具 ◄───┘
```

| 从 ↓ / import → | 视图 | 展示 | 逻辑 | 请求 | 全局状态 | 类型/工具 |
| --- | --- | --- | --- | --- | --- | --- |
| **视图层** | — | ✅ | ✅ | ✅ | ✅ | ✅ |
| **展示层** | ❌ | ✅（同级） | ✅（纯逻辑） | ❌ | ⚠️ 仅容器型 | ✅ |
| **逻辑层** | ❌ | ❌ | ✅ | ✅ | ✅ | ✅ |
| **请求层** | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ |
| **全局状态层** | ❌ | ❌ | ⚠️ 仅类型 | ❌ | ✅ | ✅ |
| **类型/工具层** | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |

三条硬规则（**与框架无关**）：

1. **请求层不许 import 全局状态 / 逻辑层 / 展示层** —— 它是最内层，只认类型与请求库。
2. **展示层不许直接 import 请求层** —— 请求走逻辑层或父级，组件只收 props / attributes。
3. **跨 feature 不互相 import**（`features/a` 禁 import `features/b`），在视图层组合。

**唯一例外**：容器型组件（`XxxContainer` / `XxxPage`）可读全局状态、可调逻辑层，
但命名必须显式，且不含视觉结构（见下文）。

强制手段（任选，完整三档配置见 [framework-mapping.md §10](framework-mapping.md#10-依赖矩阵的-lint-落地)）：

```js
// eslint-plugin-boundaries（v7 语法）：ESLint 与 oxlint jsPlugins 通用
'boundaries/dependencies': ['error', {
  default: 'disallow',
  policies: [
    { from: { element: { type: 'views' } },
      allow: { to: { element: { type: ['components', 'logic', 'api', 'store', 'types'] } } } },
    { from: { element: { type: 'components' } },
      allow: { to: { element: { type: ['components', 'logic', 'types'] } } } },
    { from: { element: { type: 'logic' } },
      allow: { to: { element: { type: ['logic', 'api', 'store', 'types'] } } } },
    { from: { element: { type: 'api' } },
      allow: { to: { element: { type: ['api', 'types'] } } } },
    { from: { element: { type: 'store' } },
      allow: { to: { element: { type: ['store', 'types'] } } } },
  ],
}],
```

> ⚠️ oxlint 原生 `import` 插件**不实现** `no-restricted-paths`（实测报
> `Rule 'no-restricted-paths' not found in plugin 'import'`）。用 oxlint 时走
> `eslint-plugin-boundaries` 的 `jsPlugins`，或退一步用原生
> `no-restricted-imports` + `overrides` —— 三档写法见 framework-mapping §10。

## 「这段逻辑该放哪」判断表

按顺序问，命中即停。例子里 Vue / React 都给了，规则一致：

| # | 这段代码是… | 放哪 |
| --- | --- | --- |
| 1 | 只是把数据渲染成标签 | **展示层** |
| 2 | 纯函数，输入输出确定，无副作用 | **utils** |
| 3 | 一次请求的声明（URL、参数、响应类型） | **请求层** |
| 4 | 调请求 + 管理 `loading/error/data` + 派生 | **逻辑层** |
| 5 | 业务规则（状态流转、能否删除、额度校验） | **逻辑层**（或 `domain/` 纯函数） |
| 6 | 多个页面 / 区块都要读写的长期状态 | **全局状态层** |
| 7 | 只在当前页面用的状态 | **视图层内的本地状态** |
| 8 | 服务端数据的缓存与失效 | **查询库**（TanStack Query / SWR / Vue Query / RTK Query） |

最容易搞错的四条：

- **第 4 与第 5 都在逻辑层，但建议分开**：`useOrderList`（数据）与 `useOrderActions`（规则）分开，
  规则才能在详情页复用（例如详情页也要判断能否取消）。
- **第 6 与第 7 常被合并**：为了「省事」把页面临时状态塞进全局 store，结果是切页后状态残留、需要手动 reset。
  **默认放页面内，确认跨页再上全局。**
- **第 3 与第 4 常被合并**：在请求层函数里直接弹提示（Vue `ElMessage.error` / React `message.error`），
  导致这个接口在别处复用时弹两次。**弹提示由调用方决定。**
- **第 8 常被忽略**：用全局 store 存服务端列表，手写「挂载时重新拉取」——缓存失效、并发请求、
  重复渲染全要自己处理。框架无关，反模式一致。

## 纯展示组件的判定

一个展示层组件是「纯展示」的充分条件（全部满足，**与框架无关**）：

- 只接收 props / attributes，只通过 emit / 回调 / 事件向上通知
- **不** import 请求层 / 全局状态层 / 路由
- **不**在内部决定「失败要弹什么提示」
- 删除它所在页面的全局状态后，它仍能单独渲染（Storybook / demo 可验证）

不满足时的处理：

| 不满足项 | 改法 |
| --- | --- |
| 需要请求 | 父级 / 逻辑层取好数据，通过 props 传入 |
| 需要读全局状态 | 父级读并传 props（容器型组件例外，须显式命名 `XxxContainer`） |
| 需要路由 | 向上抛事件（Vue `emit('open', id)` / React `onOpen(id)`），由父级跳转 |
| 需要弹提示 | 向上抛失败事件，由页面统一处理 |

容器型组件（`XxxContainer` / `XxxPage`）是**唯一允许**读全局状态 + 发请求 + 不纯的组件，但必须：

1. 命名带 `Container` / `Page`，一眼能看出不纯；
2. **不含视觉结构**，只负责取数与分发，渲染全交给纯展示子组件。

## 请求与状态的归属

### 谁发起请求

```text
❌ 展示组件 ──request──►  后端
✅ 展示组件 ◄──props────  视图层 / 逻辑层 ──request──►  后端（经请求层）
```

| 场景 | 发起方 |
| --- | --- |
| 列表页数据 | 逻辑层 `useOrderList()` / `useOrderList()`（React 同名 hook） |
| 弹窗内详情 | 打开时由逻辑层 `useOrderDetail(id)` |
| 提交按钮 | 逻辑层 `useOrderActions().submit()` |
| 全局初始化（用户信息） | 应用启动 + 全局状态层 |

### `loading` / `error` 跟谁走

- **数据状态跟着数据走**：逻辑层内部管 `loading`、`error`、`rows`，外部只读。
- **不要**在三个组件里各存一份 `loading`，然后各自调一遍接口 —— 这是同一份服务端状态的三份副本。
- **错误分两类**：
  - 数据级错误（列表拉不到）→ 局部空态 / 重试条，不进全局
  - 操作级错误（提交失败）→ 由触发操作的层决定提示方式（toast / 表单内联）

### 状态归属速查

| 状态 | 放哪 |
| --- | --- |
| 弹窗开关、当前 tab、hover | 组件内 / 视图内本地状态 |
| 列表数据、分页、筛选 | 逻辑层 `useXxxList` + 查询库缓存 |
| 表单值 | 表单库（框架对应见 framework-mapping） |
| 当前用户、租户、权限 | 全局状态层（应用级，启动注入） |
| 跨页保留的筛选条件 | 全局状态 或 URL query（**优先 URL**） |
| 服务端实体缓存 | 查询库（不要手写全局 store） |

**URL 优先原则**：能被分享、刷新、回退的状态（页码、筛选、tab）优先放 URL query；
放全局状态会在刷新后丢失、也无法分享。这在所有框架里成立（React 用 `useSearchParams`
这类 API，Vue 用 `useRoute().query` + `router.replace`）。

## 反模式（出现即改）

1. 组件文件里写业务分支：`if (order.status === 'PAID' && order.amount > limit)`
2. 挂载时连发三个请求，不写并发聚合，各自 `try/catch`
3. 请求层函数内部直接弹提示（`ElMessage.error` / `message.error` / `toast.error`）
4. 请求层返回值里带展示文案：`{ status: 'PAID', statusText: '已支付' }`
5. 逻辑层 import 组件或写样式类名
6. 组件直接 `import { getOrderList } from '@/api/order'`
7. 全局状态层存列表数据并手写 `refresh()`（应交给查询库）
8. 页面临时状态塞全局 store，切换页面后残留（需手动 reset）
9. `utils/` 里出现需要请求或读全局状态的函数（不再是纯函数）
10. 跨 feature 互相 import，形成隐式耦合
11. 一个逻辑单元同时负责三个不相关接口（应拆数据型 / 操作型）
12. 组件 props 传整个 store 或整个实体对象给子组件（子组件被迫认识全量结构）

## 校验清单

### 写代码时

- [ ] 新增文件能一句话说清它属于哪一层（说不清 = 层划分没想明白）
- [ ] 没有跨层反向 import（请求层不 import 全局状态，展示层不 import 请求层）
- [ ] 请求只在逻辑层 / 视图层 / 容器组件发起
- [ ] 业务判断在逻辑层或 `domain` 纯函数里，可单测
- [ ] 展示文案的转换在视图层或 `utils`，不在请求层

### 提交前

- [ ] 纯展示组件删掉全局状态后仍可单独渲染
- [ ] 同一份服务端数据只有一处 `loading/error`
- [ ] 页面临时状态没有上全局 store
- [ ] 可分享的状态（页码/筛选）在 URL 里
- [ ] 没有 `any`（TS 项目；类型在 `types/` 或接口文件）

## 文件导航

| 文件 | 管什么 |
| --- | --- |
| 本文件 | 判断规则：六层职责、依赖矩阵、落点表、状态归属（**框架无关**） |
| [framework-mapping.md](framework-mapping.md) | Vue 3 / React / Svelte / Angular 的术语、hooks、表单库、提示库、路由、状态库对照 + 依赖矩阵 lint 三档落地（ESLint / oxlint / Vite+） |
| [layering-patterns.md](layering-patterns.md) | 三步重构示例（Vue / React 双版本）、增量迁移计划、竞态与重复请求 |

## 与其他 skill 的分工

| 关心什么 | 用哪个 skill |
| --- | --- |
| **文件之间**的依赖方向、逻辑放哪、状态归属 | 本 skill（框架无关主干） |
| **具体框架写法**（hook 名、表单库、提示库） | 本 skill → [framework-mapping.md](framework-mapping.md) |
| **单个组件**的 props / slot / 组合形态 / 落点 | `skills/frontend/component-encapsulation` |
| 后端对应的分层（Handler→Logic→Repo→Model） | `skills/backend/backend-layering` |
| 技术选型是否该留痕 | `skills/frontend/frontend-adr` |
| 接口契约、错误码、分页格式 | `skills/backend/api-design` |

一句话区分：**本 skill 定「谁 import 谁、状态归谁」，`component-encapsulation` 定「组件对外长什么样」。**
