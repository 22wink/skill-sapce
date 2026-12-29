---
name: component-encapsulation
description: >-
  组件封装与分层规范（融合 bulletproof-react 与 wshobson/agents 的 ui-design）：
  就近放置、禁止组件内嵌套 render 函数、控制 props 数量并优先组合、Compound / Polymorphic /
  Headless Hook 选型、受控与非受控统一、重复出现后再抽共享组件库、包装第三方组件以隔离变更、
  组件只消费 design token 不写死视觉、wrapper 不得破坏 ARIA、导出边界与 Storybook 契约。
  在新建/重构组件、抽公共组件、封装 Element Plus / Ant Design 等库、组件 props 爆炸、
  设计组件 API、Tabs/Accordion/Dialog 自研、组件库 token 与主题、或提到 组件封装 / 组件抽象 /
  共享组件库 / wrapper / 组合优于继承 / compound component / headless / props 太多 /
  component library / Storybook 时必须调用。
---

# 组件封装（Component Encapsulation）

> 组件封装解决的是「**这坨 UI 该不该单独成组件、放在哪、对外 API 长什么样**」。
> 结论优先：**能就近就就近，能组合就别加 props，重复出现三次再抽象。**

上游（均为 MIT）：

| 来源 | 抽了什么 |
|------|----------|
| [`bulletproof-react`](https://github.com/alan2207/bulletproof-react) | 就近放置、props 收敛、共享组件库、第三方包装、分层与单向依赖 |
| [`wshobson/agents`](https://github.com/wshobson/agents) → `plugins/ui-design` | 组合模式（Compound / Polymorphic / Headless / Controlled）、token 与主题边界、ARIA 契约 |

本 skill 只保留「**结构与契约**」部分，并做了 Vue 3 / Element Plus 与 React / antd 双向适配，便于跨仓库复用。

## When to use

- 新建组件，纠结**放哪、叫什么、要不要抽、API 用哪种形态**
- 一个组件 props 越来越多（> 7 个 / 布尔开关互斥），或内部塞了多个 `renderXxx()`
- 要封装第三方组件（Element Plus、Ant Design、ECharts、自定义编辑器等）
- 要建立/维护共享组件库（`packages/ui`、`src/components/ui`）
- 自研 Tabs / Accordion / Dialog / Combobox 这类多部件组件
- 组件样式写死颜色/字号，或把主题判断塞进组件
- 表单字段、确认弹窗、空态等**高频重复 UI** 想统一
- 提到 组件封装、组件抽象、props 爆炸、wrapper、compound component、headless、
  组合式 API、Storybook 契约

## 文件导航

| 文件 | 管什么 |
| ------ | -------- |
| 本文件 | 判定 → 落点 → API → 隔离 → 校验（主干决策） |
| [patterns.md](patterns.md) | 日常骨架：拆渲染函数、变体表、slot、包装 Button/Link、确认弹窗、FieldWrapper、useDisclosure、导出、Storybook |
| [composition-patterns.md](composition-patterns.md) | 组合模式选型：Compound / Polymorphic / Headless Hook / Controlled / ref 暴露 / 作用域插槽 + **ARIA 契约** |
| [tokens-and-theming.md](tokens-and-theming.md) | 组件 ↔ design token ↔ 主题的边界（禁止硬编码视觉值） |
| [reference.md](reference.md) | 上游原文要点、props 红线、何时该/不该包装、延伸阅读 |

## 四条硬规矩（先看这个）

| # | 规矩 | 反例信号 |
| --- | ------ | ---------- |
| 1 | **就近放置**：组件/函数/样式/state 贴着使用点放，需要复用时再上移 | 为了「以后可能复用」全塞进全局 `components/` |
| 2 | **组合优先**：props 多 → 拆组件或改 `children` / 具名 slot / Compound，不加布尔开关 | `<Modal hasFooter hasClose showIcon isDanger ...>` |
| 3 | **先见重复再抽象**：同一形态出现 ≥ 3 次、且改动方向一致时才抽 | 一次性「通用组件」，参数比业务还多 |
| 4 | **封装不越界**：视觉值来自 token，主题归应用，ARIA/键盘不因包装而丢失 | 组件里写 `#2563eb`、接 `isDark` 自己算色、自研 Tabs 只有样式没有 `role` |

规矩 2、3 是封装质量的分水岭；规矩 1 决定改动半径与重渲染范围；规矩 4 决定组件库能否长期演进。

## 封装决策流程

``` text
Task Progress:
- [ ] 1. 判断要不要单独成组件（见「抽取判定」）
- [ ] 2. 选落点：局部 / feature / 共享层 / 组件库（见「落点阶梯」）
- [ ] 3. 选 API 形态：slot → compound → polymorphic → headless（见「API 形态选型」）
- [ ] 4. 设计契约：组合点 + 必需 props + 透传 rest + 受控/非受控
- [ ] 5. 隔离第三方：只在本层 import 库，业务只见自有 API
- [ ] 6. 校验：props 数、无嵌套 render、无写死视觉值、ARIA 未断链、可单独渲染
```

### 1. 抽取判定

**该抽成组件**（任一条命中）：

- 是一块**可作为单位的 UI**（列表、卡片、工具栏、字段、弹窗内容）
- 内部有独立 state 或副作用（显隐、加载、校验）
- 同一形态重复出现 ≥ 3 次，或已有 2 处几乎相同且都要改
- 体量已经让父组件读不懂主流程

**不该抽**：

- 只是 3~5 行结构、无独立状态 —— 留在原地更清楚
- 只有一处使用且无复用时序 —— 抽出去反而增加跳转成本
- 差异点多于共性 —— 说明还没找到共同契约，先别硬合

### 2. 落点阶梯（从下往上晋升）

| 层级 | 放哪 | 例子 |
| ------ | ------ | ------ |
| 页面内 | 同文件 / `page/components/` | 只此页面用的筛选条 |
| feature 内 | `features/<f>/components/` | 订单详情里的金额卡片 |
| 应用共享 | `src/components/` · `apps/*/shared/` | `AppPageContainer`、`StatusTag` |
| 跨应用/跨端 | `packages/ui`（monorepo） | 薄封装 Button / Dialog / Table 壳 |

**只往上晋升，不往下依赖**：共享层禁止 import feature 或页面代码。
优先级：项目已有组件库 > 本地共享层 > 自建。**不要另起一套平行组件皮**。

### 3. API 形态选型（props 爆炸的根治）

props 越加越多时，先换**形态**，别再换 prop：

| 形态 | 适用 | 详见 |
| ------ | ------ | ------ |
| Slot / children | 只是塞一块 UI 进去（`icon`、`footer`、`extra` → slot） | [patterns.md](patterns.md) §3 |
| Compound Components | 多部件共享隐式状态：Tabs、Accordion、Menu、Table+Toolbar | [composition-patterns.md](composition-patterns.md) §1 |
| Polymorphic（`as` / `asChild`） | 同一套样式落到不同元素或路由链接 | §2 |
| Headless Hook | 只需逻辑与键盘/ARIA，视觉各写各的 | §3 |
| Controlled / Uncontrolled | 状态可能被外部接管（弹窗、输入、分页） | §4 |

规则：**能用上一档就不往下走**；Compound 只有一个使用点 = 过度设计。

### 4. API 契约（对外承诺）

- **props 上限**：> 7 个就重新审视；布尔开关多 → 换 `variant` / `type` 枚举或拆组件。
- **组合点优先**：一个 `children` / `default` slot 往往能消掉 3 个装饰性 props（`icon`、`footer`、`extra`）。
- **变体集中声明**：样式差异走 `variant` / `size` 表（React `cva`、Vue class map），不要散落 `if`。
- **透传 rest**：`...attrs` / `...props` 透给根节点，业务可临时补 class、`aria-*`、`data-*`。
- **受控 + 非受控**：需要被外部控制时提供 `modelValue`/`open` + `update:*` 事件；否则内部自管。
- **默认值有立场**：`size`、`variant`、`type` 都给默认，调用方尽量零配置可用。
- **视觉值只来自 token**：组件不写死色值/间距，也不接收 `isDark` 这类主题 props（见 [tokens-and-theming.md](tokens-and-theming.md)）。
- **JSX / 结构不进状态层**：hook 只返回状态与 `a11yProps`，不返回 class 或节点。

### 5. 隔离第三方组件

包装库组件的目的**不是加样式，而是换接口**：

1. 业务只 import 自有组件，不直接 import `element-plus` / `antd` 的业务型组件。
2. 把库的复杂参数收敛成少量自有 props（例如 `isLoading` 自动禁用 + 显示 spinner）。
3. 未来换库 / 升级大版本，只改这一层。
4. **不要**为了封装而把库能力全量镜像一遍（等于多写一层同名 props）。
5. **不要**在包装层重写库已提供的 ARIA 与键盘行为；`aria-*` / `disabled` / `tabindex` 必须透传。

> 只包装**需要统一口径**的部分；纯展示组件直接透传即可，避免空壳 wrapper。

### 6. 校验清单（提交前）

- [ ] 组件内没有 `renderXxx()` 这类嵌套渲染函数
- [ ] props ≤ 7，且没有互斥布尔开关；能从 children/slot 表达的已表达
- [ ] 已评估形态：该用 Compound / Headless 的没用「加 prop」硬顶
- [ ] 能被单独渲染（无隐式依赖页面 store / 路由）
- [ ] 第三方库只在本层出现；业务代码不 import 库原件
- [ ] 无写死视觉值；无组件内主题判断
- [ ] 自研多部件组件保留了该控件应有的 role / 键盘 / `aria-*`
- [ ] 命名一致（PascalCase 文件与组件名、`use` 前缀 hook、事件/emit 命名统一）
- [ ] 有 Storybook story 或最小 demo（尤其组件库层）

## 反模式（出现即改）

1. 组件内写多个 `renderXxx()`，父组件变成「渲染函数集合」
2. 用一堆布尔 props 表达互斥状态（`isDanger` + `isInfo` + `isWarning`）
3. 为「复用」把仅一处的 UI 提到全局，导致共享层混入业务语义
4. 抽象早于重复：先造「通用万能组件」，参数比场景还多
5. 空壳 wrapper：只改 className 却包了一整层，调试链路变长
6. 组件库层反向依赖业务（`@bcy/ui` import 了某个 feature 的接口）
7. barrel 全量 re-export 导致 tree-shaking 失效、入口循环依赖
8. 自研 Tabs / Accordion / Dialog 只做视觉，role、键盘、`aria-*` 全丢
9. 组件里写死 `#2563eb` / `12px`，或接收 `isDark` 自己算颜色
10. headless hook 返回 class 名或 JSX —— 换皮肤要改逻辑层

## 框架适配速查

| 意图 | React | Vue 3 |
| ------ | ------- | ------- |
| 组合点 | `children` / render prop | `default` / 具名 `<slot>` / 作用域插槽 |
| 多部件共享状态 | Context + `Object.assign(Root, { Item })` | `provide` / `inject` |
| 多态根元素 | `asChild` + `Slot` / `as` 泛型 | `<component :is="as">` |
| 透传属性 | `...props` | `v-bind="$attrs"`（`inheritAttrs: false` 时手动绑） |
| 引用实例 | `forwardRef` + `useImperativeHandle` | `defineExpose` |
| 变体 | `cva({ variants })` | props + class map 表 |
| 显隐 | `useDisclosure()` | `const visible = ref(false)` + `open/close` |
| 受控 | `value` + `onChange` / `useControllableState` | `modelValue` + `update:modelValue` |
| 视觉值 | Tailwind token / CSS 变量 | CSS 变量 / `:style` token |
| 字段包装 | `FieldWrapper` + `registration` | 自定义 `FormItem` 包 `ElFormItem` |

具体骨架见 [patterns.md](patterns.md)；组合模式与 ARIA 见 [composition-patterns.md](composition-patterns.md)；
上游原文要点见 [reference.md](reference.md)。

## 与其他 skill 的分工

| 关心什么 | 用哪个 skill |
| ---------- | -------------- |
| 组件**封装/落点/API/组合形态** | 本 skill |
| **文件之间**的依赖方向、业务逻辑放哪、状态归属、请求在哪发 | `frontend-layering`（本 skill 只管单个组件内部，不管跨文件数据流） |
| 视觉语言、色板、字号阶梯、动效规范 | `skills/ui/*`（本 skill 只在 [tokens-and-theming.md](tokens-and-theming.md) 锁边界） |
| 交互手感、状态机、动效阈值 | `skills/ui/feedback-states`、`skills/ui/micro-interactions` |
| 表格/表单的具体交互模式 | `skills/ui/data-table-interactions`、`skills/ui/feedback-states` |
| 共享包晋级阈值、跨端适配层 | monorepo 的 `harness-packages` 类规范 |
| 技术选型是否该拍板留痕 | `frontend-adr` |

本 skill 只管**结构与契约**；皮肤与动效不在这里定义（`skills/ui/` 的 demo ≠ 业务皮肤）。

> **与 `frontend-layering` 的分界**：落点阶梯（"组件放哪一层目录"）在本 skill；
> 但「这段**逻辑**该放 views / composable / api / store」属于 `frontend-layering`。
> 遇到「组件里能不能写请求」「loading 归谁管」这类问题，切到 `frontend-layering`。
