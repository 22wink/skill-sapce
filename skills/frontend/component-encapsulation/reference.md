# 参考与上游要点（reference.md）

## 上游来源（均为 MIT）

| 来源 | 抽取了什么 |
| ------ | ----------- |
| [`bulletproof-react`](https://github.com/alan2207/bulletproof-react) · [Components And Styling](https://github.com/alan2207/bulletproof-react/blob/master/docs/components-and-styling.md) | 组件最佳实践、共享组件库、第三方组件包装、Storybook |
| 同上 · [Project Structure](https://github.com/alan2207/bulletproof-react/blob/master/docs/project-structure.md) | `components / features / hooks / lib / utils` 分层、就近放置、禁止跨 feature import、单向依赖 |
| 同上 · [State Management](https://github.com/alan2207/bulletproof-react/blob/master/docs/state-management.md) | 「组件状态能内聚就不要上提」——封装时状态归属的判据 |
| [`wshobson/agents`](https://github.com/wshobson/agents) · `plugins/ui-design/skills/web-component-design` | 组合模式总览（Compound / Render Props / Slot / Polymorphic / Headless）、CSS 方案对比、组件 API 设计原则 |
| 同上 · `design-system-patterns/references/component-architecture.md` | Compound 实现细节、Polymorphic 泛型、Slot（Radix）、Headless hook、CVA 变体、responsive variant、`Object.assign` 挂载 |
| 同上 · `design-system-patterns`（`design-tokens.md` / `theming-architecture.md` / `details.md`） | 三层 token、主题 Provider、token 管道 → 收敛为 [tokens-and-theming.md](tokens-and-theming.md) |
| 同上 · `accessibility-compliance/references/aria-patterns.md` | Tabs / Accordion / Menu / Dialog / Listbox 的 role 与键盘契约 → 收敛为 ARIA 表 |
| 同上 · `plugins/frontend-mobile-development/skills/react-state-management` | 状态分层（组件 / 应用 / 服务端缓存）——与「状态能内聚就内聚」互相印证 |

示例代码位置：bulletproof-react `apps/react-vite/src/components/ui/**`（Button、Dialog、ConfirmationDialog、Form、Input、Link、Storybook stories）。

## 两份来源的分工

| 关注点 | bulletproof-react | wshobson/agents (ui-design) |
| -------- | ------------------- | ----------------------------- |
| 形态 | 一个可跑的真实工程范本 | 目录化 skill 集合（9 个 ui skill） |
| 强项 | **工程纪律**：落点、分层、禁止跨 feature、props 收敛、包装第三方 | **模式目录与设计系统**：组合模式细节、token/主题、ARIA 契约 |
| 本 skill 取舍 | 主干决策（判定 / 落点 / 契约） | 补充 `composition-patterns.md`、`tokens-and-theming.md`、ARIA 表 |
| 未收录 | API 层、测试、性能、部署 | Next.js / RN / iOS / Android / Svelte 专属章节、Style Dictionary 配置细节、Figma 管道 |

两份来源核心主张一致：**组合优于配置、先见重复再抽象、包装第三方以隔离变更**。
冲突处（例如是否必须用 `cva`）以「框架中立 + 项目现有组件库优先」处理，不强制技术栈。

## 上游原文要点（浓缩）

### bulletproof-react

1. **Colocate**：组件、函数、样式、state 尽量贴近使用点；可读性 + 减少冗余重渲染。
2. **Avoid nested render functions**：一块可视为单位的 UI 就抽成组件。
3. **Stay consistent**：命名/风格统一，靠 linter + formatter 保证。
4. **限制 props 数量**：太多就拆组件，或用 children / slot 组合。
5. **共享组件抽成组件库**：大项目为共享组件建抽象层；**先识别重复再动手**，避免错误抽象。
6. **包装第三方组件**：让库的变更不穿透业务。
7. **layered**：共享 → feature → app 单向流动；feature 之间不互相 import，在 app 层组合。
8. **不用 barrel 全量导出**（Vite tree-shaking 与性能考虑），直接精确 import。

### wshobson/agents · ui-design

1. **组合模式优先于配置**：Compound 共享隐式状态，调用方决定结构；props 只留真正差异。
2. **多态而非复制**：`as` / `asChild` 让样式与行为落到任意元素，避免派生组件爆炸。
3. **Headless 分离**：逻辑 + ARIA 在 hook 里，视觉在组件里；两者独立演进。
4. **受控/非受控统一**：`useControllableState` 一处实现，禁止两边双写。
5. **变体系统**：CVA 的 `variants / compoundVariants / defaultVariants` 三段式；Vue 用 class map 等价。
6. **token 三层**：primitive → semantic → component；组件引 semantic/component，不引 primitive。
7. **主题属于应用**：Provider 管偏好与持久化，组件对主题零感知。
8. **a11y 不可省**：Compound 缺 context 要报错；自研控件保留 role / 键盘 / `aria-*`。
9. **`Object.assign(Root, { Item, Trigger })`** 挂载子部件；Vue 用同前缀独立组件替代。
10. **`forwardRef` + `useImperativeHandle`** 只暴露必要方法（focus / clear / getValue）。

## 落点与依赖方向

```text
shared(components / hooks / lib / utils / types)
        ↑            ↑
     features  ←─ 可依赖 shared
        ↑
       app      ← 可依赖 features + shared
```

反向（shared → feature、featureA → featureB）都属于违例。用 ESLint `import/no-restricted-paths` 强制，
Vue 项目同样可用（`eslint-plugin-import` 或 `eslint-plugin-boundaries`）。

本仓库落地建议：

- 单仓库多包：共享层 = `packages/ui`、`packages/shared`；应用内共享 = `apps/*/src/components`。
- 不要为了「以后可能复用」把页面组件提到共享层；晋升前先确认 ≥ 2 个应用/模块真实使用。

## props 数量红线

| props 数 | 判断 |
| ---------- | ------ |
| ≤ 5 | 正常 |
| 6–7 | 审视：是否有装饰性 props 可用 slot / children 替代 |
| ≥ 8 | 必须拆组件或改 API（变体枚举 / 组合点 / Compound / Headless） |

同时出现 **2 个及以上互斥布尔开关** → 立刻改为枚举 `variant`。

## 何时包装第三方库

### 该包装

- 需要统一口径：loading、disabled、权限、埋点、错误兜底
- 需要统一设计语言：radius、色板、间距（走项目 token）
- 库的 API 复杂且业务只用 20%，需要收敛
- 预期未来可能换库/大版本升级

### 不该包装

- 只为了换一行 className（空壳 wrapper，调试链路变长）
- 展示型组件且无统一口径需求（直接透传更快）
- 包装后需要镜像库的全部 props（说明这层没有新增价值）
- 库已提供完整 ARIA/键盘，而包装层又自己重写了一遍

## 未收录的内容与理由

| 上游内容 | 为什么不收 |
| ---------- | ----------- |
| wshobson/agents 的 Next.js / RN / iOS / Android / Svelte 章节 | 与 Vue/React Web 组件封装不直接相关；需要时按平台单独立 skill |
| Style Dictionary / Figma token 管道细节 | 属于设计系统工程化，落 `skills/devops/` 更合适 |
| `accessibility-compliance` 的 WCAG 全量条文 | 本 skill 只锁「封装不能弄丢 a11y」；完整体检单独立 skill |
| `interaction-design` / `responsive-design` | 属 `skills/ui/` 领域（动效、断点），非封装契约 |

## 与 UI 反馈/交互 skill 的配合

- 组件封装决定 **API 与结构**；`skills/ui/feedback-states` 等决定 **状态反馈与时机**。
- 两者冲突时：结构优先服从业务复用需求，反馈时机服从交互契约。
- 组件库层禁止内置业务语义（如「审批通过按钮」），业务语义留在 feature 层。

## 延伸阅读

- bulletproof-react 仓库（MIT）：`apps/react-vite` 是可直接跑的范本
- wshobson/agents（MIT）：`plugins/ui-design/skills/**` 可作为设计系统模式目录
- Radix UI Primitives / Headless UI / React Aria：`asChild`、headless 与 ARIA 实现参考
- Class Variance Authority（`cva.style`）：变体系统定义方式
- Storybook：组件目录化开发与可发现性
- Vue 侧：`defineExpose`、`inheritAttrs: false` + `$attrs`、`<component :is>`、`provide/inject`
