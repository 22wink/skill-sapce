# 容器查询（container-queries.md）

> 容器查询让**组件按自己的容器宽度**变形，而不是按视口宽度 —— 这是「真正可复用组件」的前提。
> 同一个卡片，放在侧栏窄列里竖排，放在主区域宽列里横排，**组件代码不用改**。

## 支持情况

Chrome 105+、Firefox 110+、Safari 16+ 均支持。老浏览器降级策略见文末。

## 基础语法

```css
/* 1. 在父容器上声明「我是查询容器」 */
.card-slot {
  container-type: inline-size;   /* 只响应宽度，最常用 */
  container-name: card;          /* 命名，便于精确指定 */
}

/* 2. 子元素按容器宽度写样式 */
@container card (min-width: 400px) {
  .card { display: grid; grid-template-columns: 160px 1fr; gap: 16px; }
}
@container card (min-width: 640px) {
  .card { grid-template-columns: 220px 1fr; }
  .card__title { font-size: 1.25rem; }
}
```

简写：`container: card / inline-size;`

| `container-type` | 响应什么 | 代价 |
| ------------------ | ---------- | ------ |
| `inline-size` | 宽度（推荐） | 元素不能被子内容撑高（一般无影响） |
| `size` | 宽 + 高 | 需要容器有确定高度，否则塌陷 |
| `normal` | 只支持样式查询 | 不做尺寸查询 |

## 什么时候用

| 场景 | 用容器查询？ |
| ------ | -------------- |
| 卡片在列表中（栅格列宽随断点变） | ✅ 典型场景 |
| 组件要同时放进侧栏和主区域 | ✅ |
| 页面整体骨架切换（导航横/竖） | ❌ 用媒体查询 |
| 字号阶梯跟随屏幕 | ❌ 用 `clamp()` |
| 表格 ↔ 卡片双轨 | ❌ 用断点 composable（DOM 结构不同） |

判据：**「组件关心自己占多宽」→ 容器查询；「页面关心屏幕多宽」→ 媒体查询**。

## 与项目组件库配合

Element Plus / antd 的栅格（`ElRow`/`ElCol`、antd `Row`/`Col`)按**视口**断点工作，
不会感知容器宽度。所以：

- 需要真·组件级自适应的局部布局，**自己写 `@container`**，别指望栅格组件。
- 栅格组件仍适合页面级布局（DevTools 里调视口能直接看到效果，沟通成本低）。

## 容器单位

```css
/* cqw / cqh = 容器宽/高百分比；cqi 更语义化（inline） */
.card__title { font-size: clamp(1rem, 4cqi, 1.5rem); }
```

注意：使用 `cqi` 的元素必须在容器内；否则 fallback 到视口单位。

## 样式查询（较新）

```css
@container style(--density: compact) {
  .row { padding-block: 4px; }
}
```

用得少；能用 class/props 表达就别用样式查询（可读性与兼容性都更差）。

## 降级策略

```css
/* 默认：窄容器形态（移动友好） */
.card { display: flex; flex-direction: column; }

/* 支持容器查询时，才有宽容器形态 */
@supports (container-type: inline-size) {
  .card-slot { container-type: inline-size; }
  @container (min-width: 400px) {
    .card { flex-direction: row; }
  }
}
```

要点：**默认写最窄形态**，容器查询只负责「变宽时增强」。不支持查询的老浏览器
自然停留在窄形态，不会炸版。

## 常见坑

| 症状 | 原因 | 修法 |
| ------ | ------ | ------ |
| `@container` 完全不生效 | 祖先没有 `container-type` | 就近容器加 `container-type: inline-size` |
| 容器高度塌成 0 | 用了 `container-type: size` | 改 `inline-size` |
| 同一个组件在两处形态不同但想一致 | 命中了不同命名容器 | 用同一 `container-name`，或改为媒体查询 |
| 容器查询与 Tailwind `@container` 冲突 | 版本/插件未启用 | 确认容器查询插件版本；否则写原生 CSS |
| 嵌套过深查不到预期容器 | 就近祖先才是查询对象 | 用命名容器 `@container <name>` 显式指定 |

## 组件落地示例

```vue
<!-- AppStatCard.vue：不关心页面宽度，只关心自己占多宽 -->
<template>
  <div class="stat-slot">
    <article class="stat-card">
      <div class="stat-card__value">{{ value }}</div>
      <div class="stat-card__meta">
        <span class="stat-card__label">{{ label }}</span>
        <span class="stat-card__trend">{{ trend }}</span>
      </div>
    </article>
  </div>
</template>

<style scoped>
.stat-slot { container: stat / inline-size; }
.stat-card { display: flex; flex-direction: column; gap: 4px; }

@container stat (min-width: 220px) {
  .stat-card { flex-direction: row; align-items: baseline; justify-content: space-between; }
}
</style>
```

这是容器查询最有价值的地方：**卡片被放哪都能自己好看**，页面不用关心它。
