---
name: responsive-design
description: >-
  响应式布局落地规范：移动优先、内容驱动断点（非设备断点）、容器查询（组件级自适应）、
  clamp() 流式字号与间距、CSS Grid auto-fit / named areas 布局、100dvh 与移动视口单位、
  响应式图片、表格（桌面表格 + 移动端卡片）、断点占位与页面滚动治理。
  在做自适应布局、断点设计、容器查询、流式排版、多端适配、表格/表单双轨、
  或用户提到 响应式 / 自适应 / 断点 / media query / container query / clamp /
  流式布局 / 移动端适配 / 双滚动条 时必须调用。
---

# 响应式布局（Responsive Design）

> 核心主张：**断点由内容决定，不由设备型号决定**；能流式（`clamp` / `auto-fit`）就别加断点；
> 组件的自适应交给**容器查询**，页面的自适应才交给媒体查询。

上游：[`wshobson/agents`](https://github.com/wshobson/agents) → `plugins/ui-design/skills/responsive-design`（MIT），
按 Vue / Element Plus、React / antd 双栈重写，并与本仓库管理端「桌面表格 + 移动端列表」约定对齐。

## When to use

- 新页面/新组件的多端适配，需要定断点与布局切换策略
- 组件在不同容器宽度下要变形态（卡片横排 ↔ 竖排）
- 字号/间距在大小屏之间跳变太生硬
- 表格在窄屏横向溢出、出现双滚动条
- 移动端 `100vh` 被浏览器工具栏吃掉
- 提到 响应式、自适应、断点、容器查询、流式、移动端适配

## 文件导航

| 文件 | 管什么 |
| ------ | -------- |
| 本文件 | 优先级顺序、断点策略、双轨布局、校验清单 |
| [container-queries.md](container-queries.md) | 容器查询语法、可用场景、fallback |
| [fluid-and-grid.md](fluid-and-grid.md) | `clamp()` 流式计算、auto-fit 网格、命名区域、视口单位 |
| [responsive-tables-and-images.md](responsive-tables-and-images.md) | 表格双轨、图片 `srcset`、`aspect-ratio`、常见溢出治理 |

## 优先级顺序（从上到下试）

``` text
1. 天然流式？        flex-wrap / grid auto-fit / min() max() clamp()  ——0 断点
2. 容器查询？        组件在自己容器里变形态（不关心页面宽度）
3. 少量断点？        2–3 个内容驱动断点，覆盖布局骨架切换
4. JS 媒体查询？     只有「结构不同的两套 DOM」才用（如表格 ↔ 卡片列表）
```

第 4 步能用 CSS 完成就别用 JS：JS 断点会带来首屏闪烁（SSR/水合）、多实例重复监听、
和「窗口拖动时疯狂重渲染」。

## 断点策略

### 用哪套数值

| 场景 | 建议 |
| ------ | ------ |
| 项目已有设计系统 | **跟随已有 token**，不另立一套 |
| 新建 | 2–3 档够用：`600px` / `1024px`（移动 / 平板 / 桌面） |
| 用 Tailwind 或 antd 体系 | 沿用其默认（sm 640 / md 768 / lg 1024 / xl 1280 / 2xl 1536） |
| 纯内容驱动 | 以 `rem` 表达：`40rem` / `64rem`，随根字号缩放 |

**禁止**按设备命名（`--bp-ipad`）。设备会变，内容不会。

### 内容驱动怎么找断点

1. 把容器拉到 320px，逐步加宽，每次 +10px；
2. 出现「文字挤成两行不美观」「卡片过窄」「表格溢出」的宽度就是断点候选；
3. 取整到设计系统里最近的档位。

```js
// 快速找溢出点
for (let w = 320; w <= 1920; w += 10) {
  el.style.width = `${w}px`;
  if (el.scrollWidth > el.clientWidth) console.log('overflow at', w);
}
```

### 移动优先写法

```css
/* 基准 = 移动端 */
.card-list { display: flex; flex-direction: column; gap: 12px; }

/* 逐级增强 */
@media (min-width: 768px) {
  .card-list { flex-direction: row; gap: 16px; }
}
@media (min-width: 1024px) {
  .card-list { gap: 24px; }
}
```

好处：默认样式就是最小屏能用的；小屏不需要下载/覆盖大屏规则。
反例：用 `max-width` 向下覆盖 —— 断点越加越多、优先级打架。

## 双轨布局（本仓库强约定）

宽屏与窄屏**结构不同**时，不要硬用 CSS 变形，而是两套结构 + 一个断点开关：

| 端 | 结构 |
|----|------|
| 桌面 | 表格（多列、排序、批量操作、固定列） |
| 移动 | 卡片列表（`*MobileList`：主信息两行 + 关键操作） |

```vue
<!-- 用 CSS 控制显隐，两套 DOM 都渲染，避免 JS 断点闪烁 -->
<template>
  <ElTable v-if="!isMobile" ... />
  <OrderMobileList v-else :rows="rows" />
</template>
```

核心规则：

1. **同一份数据、同一份筛选/分页状态**，两套视图共享 composable（`useOrderList`）。
2. **只允许一层滚动**：外层容器 `overflow: hidden`，内容区自己滚；不要外层 + 表格双层滚动。
3. **不要给移动端也塞表格 + `overflow-x: auto`** —— 横向滚动条在小屏极难用。
4. 断点判定统一走项目 composable（如 `useIsMobile` / `useResponsiveLayout`），不在组件里各写 `matchMedia`。

## 布局骨架

### 三栏自适应（侧栏可收）

```css
.layout {
  display: grid;
  grid-template-columns: 1fr;
  grid-template-areas: "main";
}
@media (min-width: 1024px) {
  .layout {
    grid-template-columns: 240px 1fr;
    grid-template-areas: "side main";
  }
}
```

侧栏在窄屏改为抽屉（`ElDrawer` / antd `Drawer`），**不要**把侧栏压成 60px 图标条还留字。

### 卡片网格（零断点）

```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr));
  gap: clamp(12px, 1.5vw, 24px);
}
```

`min(280px, 100%)` 保证在 320px 屏不会溢出（关键细节，容易漏）。

### 表单栅格

- 窄屏：单列，label 在输入框上方（不用 `label-width` 左对齐）。
- 宽屏：两列或三列，同一行的字段语义相关才并排（不要为了填满把不相关字段塞一行）。
- 弹窗宽：移动端接近全屏（`90vw`），桌面按内容定宽；用 `max-width` 而非固定 `width`。

## 视口单位

| 单位 | 用途 |
| ------ | ------ |
| `100dvh` | 移动端整屏高度（随工具栏显隐变化），**首选** |
| `100svh` | 最小视口（工具栏展开时）——保证不遮挡内容 |
| `100lvh` | 最大视口 |
| `100vh` | 仅桌面可用；移动端会导致底部被裁 |

```css
.full-screen { min-height: 100dvh; }
/* 老浏览器兜底 */
@supports not (height: 100dvh) {
  .full-screen { min-height: 100vh; }
}
```

## 校验清单

### 布局

- [ ] 320px 宽无横向溢出、无内容被裁
- [ ] 断点切到半个像素（如 1023/1024）不出现错乱
- [ ] 首个断点以上才出现多列；小屏单列
- [ ] 只用一层滚动容器；无外层 + 内层双滚动条
- [ ] 吸顶栏高度变化时 `scroll-margin-top` 对得上（锚点不被遮挡）

### 文字与尺寸

- [ ] 字号用 `rem` / `clamp`；无固定 `height` 装文本
- [ ] 系统字号 200% 或浏览器缩放 200% 时不重叠、不截断
- [ ] 长词/长 URL 有 `overflow-wrap: anywhere` 或 `min-width: 0`

### 多端

- [ ] 移动端触控目标 ≥ 44×44（与 `skills/ui/accessibility-compliance` 对齐）
- [ ] 表格窄屏走 MobileList，不用横向滚动
- [ ] 弹窗/抽屉窄屏全宽、宽屏限宽
- [ ] 真机验证，不只靠 DevTools 模拟

### 性能

- [ ] 图片有 `srcset` / `sizes` 或按断点换源；首图 `loading="eager"`，其余 `lazy`
- [ ] 图片容器有 `aspect-ratio`，避免 CLS
- [ ] 断点切换不引发 JS 全量重渲染（用 CSS 或单例 `matchMedia`）

## 反模式

1. 设备命名断点（`ipad`、`iphone-14`）
2. 用 JS 判断宽度来切换纯样式变化（应交给 CSS）
3. 表格窄屏加 `overflow-x: auto` 交差（移动端体验差）
4. 固定 `width: 1200px` + 居中，不做流式
5. 每层容器都自己加断点，导致组件在不同页面形态不一
6. `100vh` 做移动端整屏
7. 用 `@media (max-width)` 到处向下覆盖，优先级层层叠加
8. 缩放到 200% 后出现文字截断（因为写了固定高度或 `nowrap`）

## 与其他 skill 的分工

| 关心什么 | 用哪个 skill |
| ---------- | -------------- |
| 断点、流式、容器查询、双轨布局 | 本 skill |
| 触控尺寸、读屏、键盘、对比度 | `skills/ui/accessibility-compliance` |
| 列表加载编排、骨架、空态 | `skills/ui/feed-loading`、`skills/ui/feedback-states` |
| 表格操作交互（选中、批量、列宽） | `skills/ui/data-table-interactions` |
| 组件 API 封装与响应式 props 设计 | `skills/frontend/component-encapsulation` |
