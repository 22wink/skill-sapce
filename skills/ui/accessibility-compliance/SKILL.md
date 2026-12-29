---
name: accessibility-compliance
description: >-
  无障碍（a11y）落地规范：WCAG 2.2 A/AA 关键条目、语义优先于 ARIA、键盘可达与焦点管理
  （陷阱/恢复/跳过导航）、常见组件 ARIA 模式（Dialog / Tabs / Menu / Combobox / Tooltip）、
  表单标签与错误播报、live region 播报、对比度与触控尺寸、reduced-motion 与缩放支持、
  移动端 VoiceOver / TalkBack、审计与验证清单。
  在实现或审查无障碍、加 ARIA、焦点陷阱、键盘导航、读屏播报、表单校验提示、
  对比度/触控尺寸、移动端读屏、或用户提到 a11y / accessibility / WCAG / ARIA /
  screen reader / VoiceOver / TalkBack / 焦点管理 / 可访问性 时必须调用。
---

# 无障碍（Accessibility Compliance）

> 核心主张：**能用原生元素解决，就不要写 ARIA**。ARIA 只补语义缺口，不补行为缺口。
> 键盘能做完的事，鼠标才算「也能做」；两套走同一条逻辑。

上游：[`wshobson/agents`](https://github.com/wshobson/agents) → `plugins/ui-design/skills/accessibility-compliance`
（MIT），按 Vue / Element Plus 与 React / antd 双栈重写，并补审计流程。

## When to use

- 新做交互组件（弹窗、下拉、树、表格行操作、自定义输入）需要键盘与读屏可用
- 给已有组件「补 ARIA」／审查 `role` 是否被误用
- 焦点陷阱、恢复焦点、路由切换后焦点位置、跳过导航
- 表单：label 关联、必填与错误提示的播报
- 对比度、触控目标尺寸、缩放与 reduced-motion
- 移动端 H5 / 小程序读屏（VoiceOver / TalkBack）
- 提到 a11y、WCAG、ARIA、读屏、焦点管理、可访问性

## 文件导航

| 文件 | 管什么 |
| ------ | -------- |
| 本文件 | 决策顺序、硬性红线、落地检查清单 |
| [wcag-2.2-checklist.md](wcag-2.2-checklist.md) | 逐条自检：Perceivable / Operable / Understandable / Robust |
| [aria-patterns.md](aria-patterns.md) | Dialog / Tabs / Menu / Combobox / Toolbar / Disclosure 的 role、键位、焦点规则 |
| [mobile-a11y.md](mobile-a11y.md) | 触控尺寸、手势替代、动态字体、iOS/Android 读屏 |

## 决策顺序（照这个来，不要跳步）

``` text
1. 原生元素够用吗？        → <button> <a> <input> <select> <details> <dialog>
2. 原生 + 少量属性够用吗？  → type / aria-label / aria-expanded / autocomplete
3. 库组件能用吗？          → ElDialog / ElSelect / antd Modal / Select（自带 ARIA 与键位）
4. 必须自研？              → 抄 aria-patterns.md 的 role + 键位 + 焦点规则，逐条实现
```

跳步后果：第 1、2 步能解决的，硬写 `div role="button" tabindex="0"`，
键盘、焦点环、`disabled`、表单提交全要手工补，**漏一个就是线上事故**。

## 硬性红线（违反即打回）

| # | 红线 | 检查方式 |
| --- | ------ | ---------- |
| 1 | 可点击元素必须是 `<button>` / `<a>`，不用 `div @click` | 搜索 `@click` 在 `div`/`span` 上 |
| 2 | 不允许 `outline: none` 且不提供替代焦点样式 | 全局搜 `outline: none` / `outline: 0` |
| 3 | 所有表单控件有可见关联 label（`for`/`id` 或 `aria-label`） | 控件的 `id` 与 label 的 `for` 一一对应 |
| 4 | 图标按钮必须有可读名称（`aria-label` 或 `sr-only` 文本） | 仅含 `<svg>`/`<i>` 的按钮 |
| 5 | 弹窗打开时焦点移入、`Esc` 可关、关闭后焦点回到触发点 | 手动按 Tab / Esc 验证 |
| 6 | 状态变化（加载、错误、成功）有 `aria-busy` / `role="alert"` / live region | 提交表单后不移动视觉焦点即可听到提示 |
| 7 | 正文对比度 ≥ 4.5:1，大字 ≥ 3:1，非文本边界 ≥ 3:1 | 取色器 / axe |
| 8 | 触控目标 ≥ 24×24（AA 2.5.8），移动端建议 ≥ 44×44 | 真机点按 |

## 落地要点（按场景）

### 语义优先

```html
<!-- ✅ -->
<button type="button" @click="save">保存</button>

<!-- ❌ 需要手工补 tabindex / role / Enter+Space / disabled / 焦点环 -->
<div class="btn" @click="save">保存</div>
```

`role` 只改「读屏怎么念」，**不改行为**：加了 `role="button"` 的 `div` 依然不响应键盘，
除非你补 `tabindex="0"` 与 Enter/Space 处理 —— 与其补，不如换元素。

### 图标与图片

- 纯装饰图标：`<i aria-hidden="true" />`（连同内部 svg）。
- 有意义的图标按钮：`<button aria-label="关闭"><i aria-hidden="true" /></button>`。
- 图片：内容图给 `alt` 描述目的；装饰图 `alt=""`；不写 `alt` 是最常见缺陷。

### 焦点管理三条铁律

1. **不移除焦点环**：要美化就 `:focus-visible` 自定义，不要 `outline: none`。
2. **弹窗即陷阱**：打开后 `Tab` 只在弹窗内循环，`Esc` 关闭，关闭后焦点还原到触发元素。
3. **路由/视图切换后归位**：SPA 换页把焦点移到主标题或 `<main tabindex="-1">`，
   否则读屏用户不知道页面已变。

Element Plus 的 `ElDialog` 已内置陷阱与还原焦点；**自研弹窗必须自己实现**，
方案见 [aria-patterns.md](aria-patterns.md)（`inert` / 焦点环方案二选一）。

### 播报（live region）

异步结果不一定有焦点，需要主动播报：

```vue
<div class="sr-only" aria-live="polite" aria-atomic="true">{{ announcement }}</div>
```

- `polite`：普通成功提示（不打断用户）
- `assertive` / `role="alert"`：错误、必须注意
- 同一文案重复播报时**先清空再赋值**，否则读屏不重复念。

### 键盘可达

| 场景 | 必须支持 |
| ------ | ---------- |
| 列表/表格行操作 | 行内操作按钮可 Tab 到；或提供行选中 + 快捷键 |
| 下拉/菜单 | ↑↓ 移动、Enter 选择、Esc 关闭、Home/End 跳首尾 |
| 弹窗 | Tab 循环、Esc 关闭 |
| 分页 | 首/末页、上一页/下一页可聚焦且有可读名称 |
| 拖拽排序 | 必须有键盘替代（上移/下移按钮） |

### 对比度与尺寸

```css
/* 用 token 保证对比度，而不是临时调亮一点 */
:root {
  --text-primary: #1f2937;      /* on #ffffff ≈ 13:1 */
  --text-secondary: #4b5563;    /* on #ffffff ≈ 7.5:1 */
  --border-strong: #6b7280;     /* 非文本边界 3:1 起 */
}
```

- 灰字常见翻车：`#999` on `#fff` 只有 ≈ 2.8:1，正文不合格。
- 禁用态也应能辨认（不必满足 4.5:1，但不能「看不见」）。
- 移动端按钮 ≥ 44×44px，桌面 ≥ 24×24px 且周边留 4px 间隔。

### 用户偏好

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

- 尊重 `prefers-reduced-motion`（与 `skills/ui/micro-interactions` 等动效 skill 配套）。
- 支持 200% 缩放不丢内容、不出现双滚动条。
- 高对比模式（`prefers-contrast: more`）时加强边界而非改色板。

## 检查清单

### 动手前

- [ ] 能换原生元素吗？能用库组件吗？
- [ ] 这个交互的键盘路径写下来了吗（Tab 到哪、怎么操作、怎么退出）

### 提交前

- [ ] 只用键盘能完成该组件的全部功能
- [ ] 焦点可见、焦点不丢、弹窗焦点循环且能还原
- [ ] 图标按钮有名称；图片有 `alt` 或 `aria-hidden`
- [ ] 表单 label 关联、错误通过 `role="alert"` 或 `aria-describedby` 关联到控件
- [ ] 正文对比度 4.5:1；触控目标达标
- [ ] 动态结果有播报；加载态有 `aria-busy`
- [ ] `prefers-reduced-motion` 生效；200% 缩放可用
- [ ] 移动端真机过一遍 VoiceOver / TalkBack 关键路径

**审计方式**：自动化（axe / Lighthouse）只能抓约 30%，**键盘走查 + 读屏走查必做**。
详见 [wcag-2.2-checklist.md](wcag-2.2-checklist.md#验证方法)。

## 与其他 skill 的分工

| 关心什么 | 用哪个 skill |
| ---------- | -------------- |
| 无障碍语义、键盘、焦点、播报 | 本 skill |
| 组件 API 形态、ARIA 是否被包装层弄丢 | `skills/frontend/component-encapsulation`（`composition-patterns.md` §7） |
| 触控手感、动效阈值、偏好降级 | `skills/ui/micro-interactions`、`skills/ui/feedback-states` |
| 断点与响应式（不涉及 a11y 语义） | `skills/ui/responsive-design` |
