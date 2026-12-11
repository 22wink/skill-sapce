# 流式布局与栅格（fluid-and-grid.md）

> 目标：**减少断点数量**，让字号、间距、列宽随可用空间连续变化，而不是在断点处跳变。

## 1. `clamp()` 流式字号

```css
/* clamp(最小, 首选, 最大) */
.h1 { font-size: clamp(1.5rem, 1.1rem + 2vw, 2.5rem); }
```

### 手工算法（不靠工具）

给定：最小屏 `320px` 时字号 `16px`，最大屏 `1200px` 时 `24px`

``` text
斜率  = (24 - 16) / (1200 - 320) = 8 / 880 = 0.00909
截距  = 16 - 0.00909 × 320 = 13.09px  → 0.818rem
结果  = clamp(1rem, 0.818rem + 0.909vw, 1.5rem)
```

```js
// 通用生成器
function fluid(minPx, maxPx, minVw = 320, maxVw = 1200) {
  const [a, b, c, d] = [minPx / 16, maxPx / 16, minVw / 16, maxVw / 16];
  const slope = (b - a) / (d - c);
  const y = a - slope * c;
  return `clamp(${a}rem, ${y.toFixed(4)}rem + ${(slope * 100).toFixed(4)}vw, ${b}rem)`;
}
fluid(16, 24); // clamp(1rem, 0.8182rem + 0.9091vw, 1.5rem)
```

### 字号阶梯（语义 token）

```css
:root {
  --text-xs:   clamp(0.75rem, 0.72rem + 0.15vw, 0.875rem);
  --text-sm:   clamp(0.875rem, 0.85rem + 0.15vw, 1rem);
  --text-base: clamp(1rem, 0.95rem + 0.25vw, 1.125rem);
  --text-lg:   clamp(1.125rem, 1.05rem + 0.35vw, 1.25rem);
  --text-xl:   clamp(1.25rem, 1.1rem + 0.6vw, 1.5rem);
  --text-2xl:  clamp(1.5rem, 1.25rem + 1vw, 2rem);
  --text-3xl:  clamp(1.875rem, 1.5rem + 1.6vw, 2.5rem);
}
```

注意：**正文最小不要低于 14px**；`clamp` 的最小值就是可读性底线。

## 2. `clamp()` 流式间距

```css
:root {
  --gap-sm: clamp(8px, 0.8vw, 12px);
  --gap-md: clamp(12px, 1.5vw, 20px);
  --gap-lg: clamp(16px, 2.5vw, 32px);
  --section-gap: clamp(24px, 4vw, 64px);
}
```

好处：卡片网格的间距不再需要 `md:`/`lg:` 三个断点。

## 3. CSS Grid 零断点栅格

### auto-fit（列数自适应，推荐）

```css
.card-grid {
  display: grid;
  /* min(280px, 100%) 保证 320px 屏不溢出 */
  grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr));
  gap: var(--gap-md);
}
```

- `auto-fit`：空列被折叠，卡片铺满。
- `auto-fill`：保留空列（想固定栅格骨架时用）。
- **必须** 用 `min(280px, 100%)`，否则窄屏溢出（本项目常见缺陷）。

### 命名区域（页面骨架切换）

```css
.page {
  display: grid;
  gap: var(--gap-md);
  grid-template-areas:
    "header"
    "main"
    "side"
    "footer";
}
@media (min-width: 1024px) {
  .page {
    grid-template-columns: 260px 1fr;
    grid-template-areas:
      "header header"
      "side   main"
      "footer footer";
  }
}
```

命名区域的好处：视觉顺序变了，但 **DOM 顺序仍是「主内容在侧栏之前」**（a11y 与 SEO 正确）。
不要用 `order` 去实现视觉重排。

### 弹性侧栏（sidebar + 主区）

```css
.split {
  display: flex;
  flex-wrap: wrap;
  gap: var(--gap-md);
}
.split__main { flex: 999 1 320px; min-width: 0; }  /* min-width:0 防溢出 */
.split__side { flex: 1 1 260px; }
```

`min-width: 0` 是 flex 子项内部出现长文本/表格时最常见的溢出解药。

## 4. 容器宽度与页面内边距

```css
.container {
  width: 100%;
  max-width: 1280px;
  margin-inline: auto;
  padding-inline: clamp(12px, 4vw, 32px);   /* 小屏窄内边距，大屏宽 */
}
```

## 5. 逻辑属性（国际化）

```css
/* 用 inline/block 代替 left/right，天然支持 RTL */
.card { margin-inline-start: 8px; padding-block: 12px; }
```

## 6. 长内容防溢出（高频清单）

| 内容类型 | 处理 |
| ---------- | ------ |
| 长 URL / 无空格长串 | `overflow-wrap: anywhere; word-break: break-word;` |
| 表格 | 外层 `overflow-x: auto` + 内部 `min-width`（桌面），移动端换卡片 |
| 数字/金额 | `font-variant-numeric: tabular-nums;` 防跳动 |
| 单行省略 | `min-width: 0` + `text-overflow: ellipsis; white-space: nowrap; overflow: hidden;` |
| flex 子项内的块 | 子项加 `min-width: 0` |
| Grid 子项 | `min-width: 0`（同上） |
| 图片 | `max-width: 100%; height: auto;` 或 `aspect-ratio` |

## 7. 视口单位

```css
.hero { min-height: 100svh; }          /* 移动端最稳：不被工具栏遮挡 */
.modal-body { max-height: calc(100dvh - 160px); }
@supports not (height: 100dvh) {
  .modal-body { max-height: calc(100vh - 160px); }
}
```

| 单位 | 含义 | 场景 |
| ------ | ------ | ------ |
| `vh` | 大视口（工具栏收起） | 桌面 |
| `dvh` | 动态视口 | 整屏容器首选 |
| `svh` | 小视口（工具栏展开） | 保证内容不被挡 |
| `lvh` | 最大视口 | 极少用 |

## 8. 校验

- [ ] 320px 宽无横向滚动（`document.documentElement.scrollWidth <= clientWidth`）
- [ ] 长文本/长 URL 不撑破容器
- [ ] 卡片网格在 320 / 768 / 1440 三个宽度都自然
- [ ] 字号在 200% 缩放时不重叠
- [ ] `100vh` 已替换为 `dvh`/`svh`（如涉及整屏）
- [ ] 页面只有一层纵向滚动
