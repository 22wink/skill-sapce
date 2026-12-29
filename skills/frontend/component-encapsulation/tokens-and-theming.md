# Token 与主题边界（tokens-and-theming.md）

> 来源：`wshobson/agents` → `plugins/ui-design/skills/design-system-patterns`
> （`design-tokens.md`、`theming-architecture.md`、`details.md` Pattern 1–3）。
>
> 这里**不定义色板与字号**（那属于 `skills/ui/*` 与设计稿）。这里只回答封装层面的一件事：
> **组件库的样式从哪来、wrapper 该不该写死值、主题切换该由谁负责。**

## 一条边界原则

```text
设计稿 / ui skill  →  token（唯一视觉真源）  →  组件（只消费 token）  →  业务页面
```

- 组件（尤其组件库层）**只消费 token**，不产生视觉常量。
- 业务页面**只用组件 + token**，不直接写颜色字号。
- 出现硬编码 `#2563eb`、`12px`、`border-radius: 8px` 就是这一层被击穿了。

## 三层 token（组件库依赖第 2、3 层）

| 层 | 例 | 谁写 | 组件里能不能直接引用 |
| ---- | ---- | ------ | ------------------ |
| Primitive | `--color-blue-500`、`--space-4`、`--radius-md` | 设计系统 | **不建议**（绕过语义，换主题就漏改） |
| Semantic | `--text-primary`、`--surface-elevated`、`--interactive-primary` | 设计系统 | ✅ 组件首选 |
| Component | `--button-bg`、`--dialog-radius` | 组件作者 | ✅ 组件内部专用 |

组件需要新语义时：**往 semantic 加一个**，不要在组件里就地写死；
仅当该值只服务这一个组件、且不会跨组件复用，才建 component token。

## 组件消费 token 的写法

```css
/* app-button.css —— 只引用语义/组件 token，不出现字面量 */
.app-button {
  background: var(--button-bg);
  color: var(--button-text);
  border-radius: var(--button-radius);
  padding: var(--button-padding-y) var(--button-padding-x);
}
.app-button:hover { background: var(--button-bg-hover); }
```

规矩：

1. **禁用字面量**：色值、间距、圆角、字号一律走变量。
2. **不引 primitive**：`color: var(--color-blue-500)` 是反例，`--interactive-primary` 才对。
3. **主题差异放在 token 层**，不写在组件里 `if (dark) 'bg-gray-800'`。
4. **Vue scoped / CSS Modules**：样式默认不全局泄漏；组件库需要全局 token 时用 `:root`，组件样式仍 scoped。

## 主题切换归属

主题是**应用级能力**，不是组件能力：

| 谁 | 负责什么 |
| ---- | ---------- |
| 应用壳 / Provider | 读取偏好（`localStorage` + `prefers-color-scheme`）、切 `<html class>`、持久化 |
| token 层 | `:root` 与 `.dark` 两套语义值 |
| 组件 | 只消费 `--*`，对主题**零感知** |

React 侧典型实现（节选，状态收敛在一个 Provider 里）：

```tsx
type Theme = 'light' | 'dark' | 'system';

function applyTheme(isDark: boolean) {
  const root = document.documentElement;
  root.classList.toggle('dark', isDark);
  root.classList.toggle('light', !isDark);
}

// system 模式监听 prefers-color-scheme，卸载时移除监听
const mq = window.matchMedia('(prefers-color-scheme: dark)');
```

Vue 侧：同样在 `App.vue` / layout 顶层做一次注入，暴露 `useTheme()`；
组件不 import 主题代码。

红线：

- 组件里出现 `localStorage.getItem('theme')` → 越权。
- 组件用 props 接 `isDark` 再自己算颜色 → 主题被拖进 API，换主题要改所有 props。
- 一个页面出现两种主题（局部 wrapper 自己加 `.dark`）→ 视觉割裂。

## 组件库层与业务层的样式分工

| 层 | 可以做什么 | 不能做什么 |
| ---- | ----------- | ----------- |
| 组件库 `packages/ui` | 定义 component token 默认值、结构样式、状态样式 | 写业务品牌色、写页面布局、写死宽度 |
| 业务组件 / 页面 | 覆盖 component token、传 `class` 微调 | 复制一份组件样式重写、`!important` 硬改 |

## 样式方案选择（与封装的耦合点）

| 方案 | 封装影响 |
| ------ | ---------- |
| CSS Modules / `<style scoped>` | 天然隔离，组件内部怎么改都不外泄 —— **默认推荐** |
| Tailwind 等原子类 | 变体走 `cva` / class map 表，**禁止**在调用处拼一长串原子类改组件外观 |
| CSS-in-JS | 动态主题友好；注意 SSR 与运行时成本，组件库层慎用 |
| 全局 CSS | 只放 reset 与 `:root` token，**不写组件样式** |

判据：**组件的样式改动不应该需要调用方知道实现细节**。调用方只能通过变体 props、component token 或追加 `class` 影响外观。

## 校验清单

- [ ] 组件源码中无颜色/间距/圆角字面量（`grep -E '#[0-9a-f]{3,8}|[0-9]+px'` 应只命中 token 文件）
- [ ] 组件内无主题判断代码；主题只在壳层处理
- [ ] 新视觉值先进 token 层，再被组件引用
- [ ] 业务/测试不覆盖组件内部类名（只认公开 `class` 入口）
- [ ] 暗色/高对比主题下组件无需改代码即可正确显示

样式方案与设计语言的展开见 `skills/ui/` 下各 skill；本文件只锁定**组件 ↔ token 的边界**。
