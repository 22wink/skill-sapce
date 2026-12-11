# 移动端无障碍（mobile-a11y.md）

> H5 / 小程序 / 混合容器的重点：**触控尺寸、手势替代、动态字体、读屏（VoiceOver / TalkBack）**。
> 桌面端那套键盘优先策略在移动端降级为「外部键盘可达 + 手势有替代」。

上游：[`wshobson/agents`](https://github.com/wshobson/agents) → `accessibility-compliance/references/mobile-accessibility.md`（MIT）。

## 1. 触控目标尺寸

| 标准 | 尺寸 | 适用 |
| ------ | ------ | ------ |
| WCAG 2.2 AA（2.5.8） | 24×24 CSS px | 底线 |
| Apple HIG | 44×44 pt | iOS |
| Material Design | 48×48 dp | Android |
| 本项目建议 | 移动端 ≥ 44×44 px | 一律 |

**扩大点击区不改视觉尺寸**（图标还是 20px，热区 44px）：

```css
.icon-btn {
  position: relative;
  width: 20px; height: 20px;
}
.icon-btn::after {
  content: '';
  position: absolute;
  inset: -12px;            /* 20 + 24 = 44 */
}
```

相邻目标之间留 ≥ 8px 间隔；列表行内右侧图标按钮常见踩坑 —— 视觉 16px 且紧贴边缘。

## 2. 手势必须有替代

| 手势 | 替代方案 |
| ------ | ---------- |
| 左滑删除 | 行内「删除」按钮，或长按菜单 |
| 拖拽排序 | 上移/下移按钮，或「移动到…」弹窗 |
| 双指缩放 | 提供 +/− 按钮（地图类除外） |
| 长按（唯一入口） | 同时提供常规点击入口 |
| 摇一摇 / 倾斜 | 全部功能另有入口 |

WCAG 2.5.7（2.2 新增）明确要求：**拖拽类操作必须有单指/键盘替代**。

## 3. 动态字体与缩放

```css
/* 用 rem / clamp，尊重系统字号 */
body { font-size: 1rem; }
.title { font-size: clamp(1.125rem, 1rem + 1vw, 1.5rem); }
```

- 禁止固定 `height` 装文本行；用 `min-height` + `padding`。
- 系统字号放大到 200% 时不截断、不重叠、按钮文案不变成「…」。
- H5 内联 WebView 注意：`text-size-adjust: 100%` 保住系统缩放（有的框架默认关掉了）。

## 4. iOS VoiceOver 要点

| 项 | 做法 |
| ---- | ------ |
| 可视图标按钮 | `aria-label="关闭"`（H5）；原生需 `accessibilityLabel` |
| 图片 | `alt` 描述目的；装饰 `alt=""` |
| 分组阅读 | 卡片内多段文本合并为一句读：`aria-label` 覆盖整卡，内部 `aria-hidden` |
| 模态层 | 打开后背景 `inert` / `aria-hidden`，焦点进弹窗 |
| 播报 | `aria-live="polite"`；iOS 对 `assertive` 支持有差异，关键错误可用 `role="alert"` |
| 手势冲突 | VoiceOver 开启后单击是「选中」双击才「激活」—— 不要依赖 `:hover` |

## 5. Android TalkBack 要点

| 项 | 做法 |
| ---- | ------ |
| 元素名称 | `aria-label` 或可见文本；纯图标必须补 |
| 可点击标识 | 原生 `button`/`a`；`div @click` 需 `role="button"` + `tabindex="0"` + 键位（仍不推荐） |
| 状态 | `aria-checked` / `aria-expanded` / `aria-disabled` 要随状态更新 |
| 列表 | 每行是一个可聚焦单元；行内多个按钮会让朗读变长，考虑合并 |
| 滚动容器 | 可滚动区需可聚焦并朗读内容变化 |

## 6. 混合容器（H5 内嵌 App / 小程序）

- **字号**：跟随系统字体缩放；不要写死 `px` 字号。
- **安全区**：只做视觉，别把可点区域压到手机边缘（易误触 / 被手势区吞掉）。
- **返回键**：Android 物理返回要能退出弹窗，而不是直接退页面。
- **滚动嵌套**：内层滚动容器会让 TalkBack 的滚动焦点卡住，尽量单层滚动。
- **长列表**：虚拟滚动时确保读屏能正确朗读「第 N 项 / 共 M 项」。

## 7. 移动端走查清单

- [ ] 所有可点元素 ≥ 44×44 热区，间距 ≥ 8px
- [ ] 页面无仅手势可达的功能
- [ ] 系统字号放大到最大，文案不截断、按钮可用
- [ ] 打开 VoiceOver：每个可操作元素都有名称 + 角色
- [ ] 打开 TalkBack：同上，且状态变化能听到
- [ ] 弹窗打开时背景不可读、可关闭、关闭后回到原位
- [ ] 表单错误：焦点移到首个错误字段，且播报错误文案
- [ ] 横竖屏切换不丢内容
- [ ] 真机（非模拟器）验证关键路径

## 8. 常见缺陷

| 症状 | 根因 | 修法 |
| ------ | ------ | ------ |
| TalkBack 把整页读成一坨 | 缺分组与语义 | 卡片合名、列表用 `ul/li` |
| 图标按钮读「按钮」 | 缺名称 | `aria-label` |
| 手势删除后无替代 | 只做左滑 | 补行内按钮 |
| 字号放大后按钮被顶出 | 固定 `height` | 改 `min-height` + 换行 |
| 双击不响应 | 依赖点击态/hover | 用原生 click 事件 |
| 读屏焦点跳跃 | `tabindex` 乱序 / 正数 `tabindex` | 用 0 / -1，保持 DOM 顺序 |
