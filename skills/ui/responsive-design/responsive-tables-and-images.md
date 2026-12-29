# 响应式表格与图片（responsive-tables-and-images.md）

> 窄屏最常出问题的两块：**表格**和**图片**。
> 表格的问题不是「能不能横向滚」，而是「小屏该不该看表格」。

## 1. 表格三种策略（按优先级）

| 策略 | 适用 | 代价 |
| ------ | ------ | ------ |
| **A. 少列 + 主从** | 列数 ≤ 4，信息可压缩 | 需要产品判断哪些是「关键列」 |
| **B. 桌面表格 + 移动卡片**（推荐） | 通用列表页 | 需维护两套视图（共享数据/状态层） |
| **C. 横向滚动** | 极少数必须对照多列（如财务对账） | 移动端体验差，仅兜底 |

**不要默认 C**。管理端列表页的标准做法是 B。

### B 的实现要点

```vue
<template>
  <ElTable v-if="!isMobile" :data="rows" v-loading="loading" />
  <OrderMobileList v-else :rows="rows" :loading="loading" />
</template>
```

```vue
<!-- OrderMobileList.vue：主信息两行 + 关键操作一行 -->
<template>
  <ul class="m-list">
    <li v-for="row in rows" :key="row.id" class="m-list__item">
      <div class="m-list__title">{{ row.orderNo }}</div>
      <div class="m-list__meta">{{ row.customer }} · {{ row.amount }}</div>
      <div class="m-list__actions">
        <ElButton link type="primary" @click="edit(row)">编辑</ElButton>
        <ElButton link type="danger" @click="remove(row)">删除</ElButton>
      </div>
    </li>
  </ul>
</template>
```

规则：

1. **共享状态**：筛选、分页、排序、选中都放 composable，两套视图只负责渲染。
2. **只保留一个滚动容器**：列表容器滚，页面不滚。
3. **移动端不做批量勾选表格**：改成「长按进多选」或「点卡片右侧勾选」，配底部批量条。
4. 分页在移动端用「加载更多」或简化分页（上一页/下一页 + 页码输入），不要塞 10 个页码按钮。

### A 的实现要点（少列 + 主从）

```vue
<!-- 桌面：表格；移动：只显示 2 个关键字段，点击进详情 -->
<ElTableColumn prop="orderNo" label="订单号" />
<ElTableColumn prop="status" label="状态" />
<!-- 其余字段只在详情页展示 -->
```

### C 的实现要点（兜底）

```vue
<div class="table-scroll">
  <ElTable :data="rows" style="min-width: 900px" />
</div>
```

```css
.table-scroll { width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
```

必须配合：

- 左侧**冻结关键列**（订单号/名称），否则滚过去不知道在看谁。
- 滚动区有轻微阴影或提示「可横向滑动」。
- 表头 `sticky` 保持可见。

## 2. 表格常见问题

| 问题 | 原因 | 修法 |
| ------ | ------ | ------ |
| 双滚动条 | 外层容器 + 表格各自滚动 | 外层 `overflow: hidden`，只让表格内容区滚 |
| 表头与内容错位 | 固定列 + 自定义高度 | 用组件库的 `height`/`max-height`，别手改内层 |
| 移动端整表被压扁 | 没用双轨，或列宽写死 | 走 B 策略 |
| 表宽溢出但页面也滚 | `min-width` 加在错层 | `min-width` 加在表格上，滚动加在外层容器 |
| 分页粘在底部遮挡 | 固定定位 + 无 padding | 内容区加 `padding-bottom` 等于分页高度 |

## 3. 弹窗/抽屉宽度

```vue
<!-- 移动端接近全屏，桌面按需限宽 -->
<ElDialog v-model="visible" :width="isMobile ? '92vw' : '640px'" />
```

规则：

- 用 `max-width` 而非固定 `width`；`width: min(640px, 92vw)` 也行。
- 桌面弹窗宽度按内容定：表单窄（480–640）、表格宽（≥ 900）。
- 移动端优先用抽屉（`ElDrawer` 从底部或右侧），避免小屏弹窗内容被压缩。

## 4. 响应式图片

### 分辨率切换（同一构图，多尺寸）

```html
<img
  src="/img/product-800.jpg"
  srcset="/img/product-400.jpg 400w, /img/product-800.jpg 800w, /img/product-1200.jpg 1200w"
  sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
  alt="商品主图"
  loading="lazy"
  width="800"
  height="600"
/>
```

- `sizes` 告诉浏览器「这张图在页面上大概占多宽」，它据此选 `srcset` 里的候选。
- **必须写 `width`/`height`**（或 CSS `aspect-ratio`），否则加载后布局跳动（CLS）。

### 艺术指导（不同构图换图）

```html
<picture>
  <source media="(min-width: 768px)" srcset="/img/hero-wide.webp" type="image/webp" />
  <source srcset="/img/hero-tall.webp" type="image/webp" />
  <img src="/img/hero-tall.jpg" alt="产品展示" width="800" height="1200" />
</picture>
```

用于「宽屏横构图、窄屏竖构图」的真实差异；只为省流量用 `srcset` 就够了。

### 加载策略

| 位置 | 属性 |
| ------ | ------ |
| 首屏主图 | `loading="eager"` + `fetchpriority="high"` |
| 首屏以下 | `loading="lazy"` + `decoding="async"` |
| 头像/缩略图 | 固定 `width`/`height`，避免抖动 |

## 5. 图片容器与 `aspect-ratio`

```css
.thumb {
  aspect-ratio: 4 / 3;
  width: 100%;
  overflow: hidden;
}
.thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;      /* 裁剪填满；contain 则留白不裁 */
  display: block;
}
```

`aspect-ratio` 是消除 CLS 最省事的办法，比 `padding-top: 75%` hack 清晰。

## 6. 校验清单

### 表格

- [ ] 320px / 768px / 1440px 三个宽度下列表都可用
- [ ] 移动端不是横向滚动的表格（除非明确接受）
- [ ] 桌面表格与移动列表共享同一份筛选/分页状态
- [ ] 只有一层纵向滚动

### 图片

- [ ] 图片有 `width`/`height` 或 `aspect-ratio`，加载中不跳版
- [ ] 首屏外图片 `loading="lazy"`
- [ ] `alt` 有意义（与 `skills/ui/accessibility-compliance` 对齐）
- [ ] 大图有 `srcset`，移动端不加载 1200px 原图
- [ ] `object-fit` 语义正确（`cover` 裁切 / `contain` 留白）
