# ARIA 模式与键位（aria-patterns.md）

> 自研控件的实现清单。**库组件能覆盖就别自研**（Element Plus `ElDialog`/`ElSelect`/`ElTabs`、
> antd `Modal`/`Select`/`Tabs` 已内置 ARIA 与键位）。
> 自研时逐条对照：role、必需属性、键位、焦点规则、关闭行为。

## 通用前提

| 前提 | 说明 |
| ------ | ------ |
| 触发元素是原生 | `button` / `a` / `input`，不是 `div` |
| 有可读名称 | 文本内容，或 `aria-label` / `aria-labelledby` |
| 有可见焦点 | `:focus-visible` 自定义，不用 `outline: none` |
| 状态用 ARIA 表达 | `aria-expanded` / `aria-selected` / `aria-checked` / `aria-disabled` |
| 关系用 idref 表达 | `aria-controls` / `aria-describedby` / `aria-labelledby` / `aria-activedescendant` |

## 1. Disclosure（展开/折叠、手风琴）

| 项 | 要求 |
| ---- | ------ |
| role | 触发元素是 `<button>`，**不加 role**；内容用普通容器 |
| 属性 | 触发：`aria-expanded="true/false"`、`aria-controls="<内容 id>"` |
| 键位 | `Enter` / `Space` 切换（原生 button 自带） |
| 焦点 | 不移动 |
| 内容 | `hidden` 或条件渲染（**不要** `display:none` 之外再叠 `aria-hidden`） |

```vue
<button type="button" :aria-expanded="open" aria-controls="panel-1" @click="open = !open">详情</button>
<div v-show="open" id="panel-1">…</div>
```

手风琴容器可用 `role="group"`（可选）；**不要**给每个 item 加 `role="tab"`——那是 Tabs 的语义。

## 2. Tabs

| 项 | 要求 |
| ---- | ------ |
| role | 容器 `role="tablist"`；每个标签 `role="tab"`；面板 `role="tabpanel"` |
| 属性 | `aria-selected`；tab 的 `aria-controls` → 面板 id；面板 `aria-labelledby` → tab id；`aria-orientation`（竖向时） |
| 键位 | ←/→（竖向 ↑/↓）切换聚焦；`Home`/`End` 首尾；`Enter`/`Space` 或**自动激活**选择 |
| 焦点 | **roving tabindex**：只有选中项 `tabindex="0"`，其余 `-1` |
| 面板 | 未选中面板 `hidden`（保留 DOM）或条件渲染；焦点进入面板后按 Tab 走到内容 |

```js
// roving tabindex + 方向键
function onKeydown(e, index) {
  const last = tabs.length - 1;
  const next = { ArrowRight: index + 1, ArrowLeft: index - 1, Home: 0, End: last }[e.key];
  if (next === undefined) return;
  e.preventDefault();
  const i = (next + tabs.length) % tabs.length;   // 循环
  select(i);
  tabRefs[i]?.focus();
}
```

Element Plus `ElTabs` 已实现；自研时不要只切 `active` 而不动 `tabindex`，否则 Tab 键会逐个走过所有标签。

## 3. Menu / Dropdown

| 项 | 要求 |
| ---- | ------ |
| role | 触发：`aria-haspopup="menu"` + `aria-expanded`；菜单 `role="menu"`；每项 `role="menuitem"` |
| 键位 | `↓`/`↑` 移动、`Enter`/`Space` 激活、`Esc` 关闭、`Home`/`End`、字母键首字母定位（可选） |
| 焦点 | 打开后焦点进第一项；关闭后**回到触发按钮**；`Tab` 关闭菜单（不只 Tab 出去） |
| 关闭 | 点击外部、`Esc`、选择项后关闭 |
| 注意 | `role="menu"` 是**应用菜单**语义，普通导航链接列表**不要**用（那是 `nav` + `ul`） |

误用代价：`role="menu"` 会让读屏进入「应用模式」，用户期望 ↑↓ 逐项；普通链接列表用了它，
链接反而读不出来。

## 4. Dialog / Modal

| 项 | 要求 |
| ---- | ------ |
| role | `role="dialog"`（`alertdialog` 仅用于必须立即确认的危险操作）+ `aria-modal="true"` |
| 命名 | `aria-labelledby` → 标题 id；`aria-describedby` → 正文 id（可选） |
| 焦点 | 打开时移入弹窗（首个可聚焦元素或标题）；`Tab`/`Shift+Tab` 在弹窗内循环 |
| 关闭 | `Esc`；关闭后焦点**还原到触发元素** |
| 背景 | `inert`（现代浏览器）或 `aria-hidden="true"` + 阻断焦点；**不要**只加遮罩 |
| 滚动 | 打开时锁定 body 滚动，关闭还原（注意保留滚动位置） |

焦点陷阱两种实现：

```js
// 方案 A：inert（推荐，浏览器原生，语义最干净）
document.querySelector('#app-root')?.setAttribute('inert', '');

// 方案 B：焦点环（兼容旧浏览器）
const focusables = el.querySelectorAll(
  'a[href],button:not([disabled]),input:not([disabled]),select,textarea,[tabindex]:not([tabindex="-1"])',
);
// Tab 到末尾 → 回到首个；Shift+Tab 到首个 → 跳到末尾
```

`alertdialog` 的差异：读屏会立即朗读，**只在删除/覆盖等不可逆操作**使用。

## 5. Combobox / Autocomplete

| 项 | 要求 |
| ---- | ------ |
| role | 输入框 `role="combobox"` + `aria-expanded` + `aria-controls="<listbox id>"`；列表 `role="listbox"`；选项 `role="option"` |
| 焦点 | 焦点**留在输入框**，用 `aria-activedescendant` 指向高亮项 id |
| 键位 | `↓`/`↑` 移动高亮、`Enter` 选中、`Esc` 关闭、`Alt+↓` 展开全部 |
| 状态 | 高亮项 `aria-selected="true"`；无结果播报「无匹配项」 |
| 输入 | `aria-autocomplete="list"`；不要用 `aria-selected` 表达「当前高亮」（它是选中） |

最常见错误：把焦点移进列表项 → 输入框失焦、`Esc` 后回不去、屏幕阅读器丢失上下文。

## 6. Toolbar（工具条、编辑器按钮组）

| 项 | 要求 |
| ---- | ------ |
| role | 容器 `role="toolbar"` + `aria-label`；按钮各自原生 `button` |
| 键位 | ←/→ 在按钮间移动（roving tabindex），`Home`/`End` 首尾 |
| 焦点 | 整条工具条只占一个 Tab 位 |

按钮较少（≤ 3）时**不必**用 toolbar 语义，Tab 逐个走即可。

## 7. 表格行操作

| 场景 | 建议 |
| ------ | ------ |
| 行内按钮（编辑/删除） | 原生 button + `aria-label="编辑 第 3 行 订单 A123"`（读屏能定位到行） |
| 复选框选行 | `input type="checkbox"` + 表头「全选」带 `aria-label` 与不确定态 `indeterminate` |
| 排序表头 | `th aria-sort="ascending | descending | none"`，可点区域用 button |
| 空数据 | 表格外播报「无数据」，不要只在视觉上留白 |

## 8. Live Region（播报）

| 用途 | 设置 |
| ------ | ------ |
| 普通通知 | `aria-live="polite"` + `aria-atomic="true"`（整段朗读） |
| 错误/危险 | `role="alert"`（等价 `aria-live="assertive"`） |
| 加载 | 容器 `aria-busy="true"`，完成后置 `false` |

```js
// 重复文案要先清空，否则读屏不重念
announce('') ;
requestAnimationFrame(() => announce(text));
```

`sr-only`（仅读屏可见）实现：

```css
.sr-only {
  position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
  overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0;
}
```

**不要**用 `display:none` / `visibility:hidden` —— 那会把内容从无障碍树里删掉。

## 速查：role 与必需属性

| role | 必需 | 常见遗漏 |
| ------ | ------ | ---------- |
| `tab` | `aria-selected`, `aria-controls` | roving tabindex |
| `tabpanel` | `aria-labelledby` | `hidden` 未选面板 |
| `dialog` | `aria-modal`, `aria-labelledby` | 焦点陷阱与还原 |
| `menu` | 子项 `menuitem` | `Esc` 与焦点回触发 |
| `combobox` | `aria-expanded`, `aria-controls` | `aria-activedescendant` |
| `option` | `aria-selected` | 高亮与选中混用 |
| `alert` | — | 重复播报未清空 |
| `switch` | `aria-checked` | 用 `aria-pressed` 代替（那属于 toggle button） |

## 测试动作（每个组件都跑一遍）

1. 只按 Tab：能到达、顺序符合视觉、焦点环可见。
2. 组件内按键位表操作：完整可用、能退出。
3. 打开/关闭弹窗：焦点进、焦点循环、Esc 关、焦点回原位。
4. 开读屏（VoiceOver/NVDA）：名称、角色、状态、变化都能听到。
5. 200% 缩放 + 键盘：内容不丢、不重叠。
