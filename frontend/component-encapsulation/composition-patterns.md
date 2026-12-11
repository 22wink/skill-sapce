# 组合模式（composition-patterns.md）

> 来源：`wshobson/agents` → `plugins/ui-design/skills/web-component-design` 与
> `design-system-patterns/references/component-architecture.md`，按本仓库口径重写。
>
> 这一层回答「**组件对外 API 用哪种形态**」。props 堆到爆炸时，答案通常在这里，而不是再加 prop。
> 代码是骨架；皮肤走项目组件库与 token（见 [tokens-and-theming.md](tokens-and-theming.md)）。

## 选型表（从便宜到贵）

| 模式 | 什么时候用 | 成本 | 反信号 |
| ------ | ----------- | ------ | -------- |
| **Slot / children** | 只是「塞一块 UI 进去」 | 最低 | 用 `icon` / `footer` / `extra` / `header` 这类 prop 传节点 |
| **Compound Components** | 多部件共享隐式状态（Tabs、Accordion、Menu、Table+Toolbar） | 中 | 用 `tabs: {label, content}[]` 数据驱动，配置项越滚越多 |
| **Polymorphic (`as` / `asChild`)** | 同一套样式要挂到不同元素/路由链接上 | 中 | 复制一份 `<AppButton>` 和 `<AppLinkButton>` |
| **Headless Hook** | 只要逻辑与状态，视觉完全不同（下拉、切换、键盘导航） | 中高 | 同一份交互在两个组件里各写一遍，行为开始漂移 |
| **Controlled / Uncontrolled** | 组件状态可能被外部接管（弹窗、输入、分页） | 低 | 只能用 `v-model`，外部想托管就得 fork |
| **Render Props / 作用域插槽** | 消费者要拿到内部状态自己决定渲染 | 中 | 用 `renderItem` 之外还传一堆 `itemClass`、`itemStyle` |

规矩：**能用上一档就别用下一档**。加了 Compound 却只有一个使用点 → 过度设计。

## 1. Compound Components

多部件通过 context 共享隐式状态，调用方自由组合顺序与外层容器。

React：

```tsx
const TabsContext = createContext<{ active: string; setActive: (v: string) => void } | null>(null);

function useTabs() {
  const ctx = useContext(TabsContext);
  if (!ctx) throw new Error('Tabs.* must be used inside <Tabs>');
  return ctx;
}

export function Tabs({ defaultValue, children, onChange }: TabsProps) {
  const [active, setActive] = useState(defaultValue);
  const setActiveSafe = useCallback(
    (v: string) => {
      setActive(v);
      onChange?.(v);
    },
    [onChange],
  );
  return (
    <TabsContext.Provider value={{ active, setActive: setActiveSafe }}>
      <div className="tabs">{children}</div>
    </TabsContext.Provider>
  );
}

Tabs.List = function TabList({ children }: { children: ReactNode }) {
  return <div role="tablist">{children}</div>;
};

Tabs.Tab = function Tab({ value, children, disabled }: TabProps) {
  const { active, setActive } = useTabs();
  const selected = active === value;
  return (
    <button
      type="button"
      role="tab"
      aria-selected={selected}
      aria-controls={`panel-${value}`}
      tabIndex={selected ? 0 : -1}
      disabled={disabled}
      onClick={() => setActive(value)}
    >
      {children}
    </button>
  );
};

Tabs.Panel = function TabPanel({ value, children }: PanelProps) {
  const { active } = useTabs();
  return (
    <div role="tabpanel" id={`panel-${value}`} hidden={active !== value}>
      {children}
    </div>
  );
};
```

用法：

```tsx
<Tabs defaultValue="overview">
  <Tabs.List>
    <Tabs.Tab value="overview">概览</Tabs.Tab>
    <Tabs.Tab value="pricing" disabled>价格</Tabs.Tab>
  </Tabs.List>
  <Tabs.Panel value="overview">…</Tabs.Panel>
</Tabs>
```

Vue 3 等价（`provide` / `inject` + 具名组件）：

```vue
<!-- app-tabs.vue -->
<script setup lang="ts">
const props = defineProps<{ modelValue: string }>();
const emit = defineEmits<{ 'update:modelValue': [v: string] }>();
const active = computed({ get: () => props.modelValue, set: (v) => emit('update:modelValue', v) });
provide(TabsKey, { active });
</script>

<template>
  <div class="tabs"><slot /></div>
</template>
```

```ts
// 子组件里
const tabs = inject(TabsKey)!;
const selected = computed(() => tabs.active.value === props.value);
```

要点：

- 子部件 **必须** 在缺 context 时报错（`throw new Error('must be used inside <Tabs>')`），
  而不是静默渲染 —— 静默失败是 Compound 最常见的线上事故。
- context 只放**共享状态 + 变更函数**，不放样式。
- `Object.assign(Tabs, { List, Tab, Panel })` 这类挂载方式便于 `Tabs.Tab` 语法；
  Vue 用 `<AppTabs>` + `<AppTabList>` 等前缀一致的独立组件。

## 2. Polymorphic（`as` / `asChild`）

**`as` 形态**：组件自己决定根元素，TypeScript 需继承目标元素的 props。

```tsx
type AsProp<C extends React.ElementType> = { as?: C };
type PropsToOmit<C extends React.ElementType, P> = keyof (AsProp<C> & P);
type PolymorphicProps<C extends React.ElementType, Props = {}> = React.PropsWithChildren<
  Props & AsProp<C>
> &
  Omit<React.ComponentPropsWithoutRef<C>, PropsToOmit<C, Props>>;

type TextProps<C extends React.ElementType> = PolymorphicProps<
  C,
  { variant?: 'body' | 'heading'; size?: 'sm' | 'md' | 'lg' }
>;

function Text<C extends React.ElementType = 'span'>({ as, variant = 'body', size = 'md', ...rest }: TextProps<C>) {
  const Comp = as || 'span';
  return <Comp {...rest} />;
}

// <Text as="h1">…</Text>  <Text as="label" htmlFor="x">…</Text>
```

**`asChild` 形态**（Radix 式）：不新增元素，把样式与行为**合并到子元素**上。

```tsx
import { Slot } from '@radix-ui/react-slot';

const Comp = asChild ? Slot : 'button';
return <Comp className={cn(variants({ variant, size }), className)} {...props} />;

// <Button asChild variant="outline"><RouterLink to="/x">去</RouterLink></Button>
```

**Vue**：没有 `asChild` 的一等等价物。

- 首选 `<component :is="as">`（等价 `as`，类型靠 `PropType<Component>` 收敛）。
- 需要「不额外包一层」时，用 renderless 组件 `h()` 或直接让调用方透传 `class`（`$attrs`）。
- 不要为了模仿 `asChild` 在 Vue 里搞 slot 克隆 —— 复杂度远高于收益。

## 3. Headless Hook（逻辑与视觉分离）

同一个交互要在两种视觉下复用（下拉、开关、键盘列表）→ 抽 hook，不抽组件。

```tsx
function useToggle({
  pressed: controlled,
  defaultPressed = false,
  onPressedChange,
}: UseToggleProps = {}) {
  const [uncontrolled, setUncontrolled] = useState(defaultPressed);
  const isControlled = controlled !== undefined;
  const pressed = isControlled ? controlled : uncontrolled;

  const toggle = useCallback(() => {
    if (!isControlled) setUncontrolled((v) => !v);
    onPressedChange?.(!pressed);
  }, [isControlled, pressed, onPressedChange]);

  return { pressed, toggle, buttonProps: { role: 'switch', 'aria-checked': pressed, onClick: toggle } };
}
```

键盘列表的同款（`useListbox`）：**只返回状态 + `listboxProps` / `getOptionProps`**，
让调用方决定用 `ul/li` 还是 `div`，也保证 ARIA 与键盘一致。

约定：

- hook 返回 `{ state, handlers, a11yProps }`，不返回 JSX / class。
- `a11yProps` 名字里带语义（`buttonProps`、`listboxProps`），调用方必须展开。
- 纯视觉差异不进 hook。

## 4. Controlled / Uncontrolled 统一实现

```tsx
function useControllableState<T>({ value, defaultValue, onChange }: ControllableProps<T>) {
  const [inner, setInner] = useState<T | undefined>(defaultValue);
  const isControlled = value !== undefined;
  const current = isControlled ? value : (inner as T);
  const set = useCallback(
    (next: T) => {
      if (!isControlled) setInner(next);
      onChange?.(next);
    },
    [isControlled, onChange],
  );
  return [current, set] as const;
}
```

Vue 3 等价：

```ts
export function useControllable<T>(props: { modelValue?: T }, emit: (v: T) => void, fallback: T) {
  const inner = ref<T>(fallback);
  const isControlled = computed(() => props.modelValue !== undefined);
  const current = computed(() => (isControlled.value ? (props.modelValue as T) : inner.value));
  const set = (v: T) => {
    if (!isControlled.value) inner.value = v;
    emit(v);
  };
  return { current, set };
}
```

红线：**内部状态只能是缺省回退**，绝不与外部值双写（`watch` 同步两边是典型 bug 源）。

## 5. 引用暴露（命令式能力）

React：`forwardRef` + `useImperativeHandle`，只暴露**必要**方法，不暴露 DOM 本体。

```tsx
export type InputHandle = { focus: () => void; clear: () => void; getValue: () => string };

const FancyInput = forwardRef<InputHandle, Props>((props, ref) => {
  const el = useRef<HTMLInputElement>(null);
  useImperativeHandle(ref, () => ({
    focus: () => el.current?.focus(),
    clear: () => { if (el.current) el.current.value = ''; },
    getValue: () => el.current?.value ?? '',
  }));
  return <input ref={el} {...props} />;
});
```

Vue：`defineExpose({ focus, clear, getValue })`，规则相同 —— 暴露方法不暴露内部 ref。

判据：**能用 props 表达的，就不要用 ref 命令式控制**；ref 只给焦点、滚动、清空、播放这类真命令。

## 6. Slot pattern vs slot props

- **静态分区**（header / media / footer）→ 具名 slot / 多个 ReactNode prop。
  有点位但无内部状态，谁渲染都行。
- **需要内部状态**（当前行、是否选中、是否 loading）→ **作用域插槽 / render prop**，
  把状态交给调用方：

```vue
<AppList :items="rows">
  <template #item="{ item, index, selected }">
    <OrderRow :order="item" :checked="selected" />
  </template>
</AppList>
```

```tsx
<DataList items={users} keyExtractor={(u) => u.id} renderItem={(u) => <UserCard user={u} />} />
```

反信号：既传 `renderItem`，又传 `itemClass`、`itemStyle`、`emptyText` —— 说明分区没设计好。

## 7. 无障碍契约（封装不能把 a11y 弄丢）

包装组件时**必须**保留库或原生元素给出的语义；**不要**自造等价物。

| 组件类型 | 必须保留 | 常见破坏 |
| ---------- | ---------- | ---------- |
| Tabs | `role="tablist/tab/tabpanel"`、`aria-selected`、`aria-controls`、`tabIndex` 只有选中项为 0 | 用 `div` 替代按钮，`tabIndex` 全给 0 |
| Accordion | `aria-expanded`、`aria-controls`、trigger 是 `<button>` | 用 `@click` 挂在 `div` 上 |
| Menu / Dropdown | `role="menu/menuitem"`、`aria-haspopup`、↑↓/Esc 键 | 只做 hover，键盘不可达 |
| Dialog | `role="dialog"` + `aria-modal`、焦点陷阱、Esc 关闭、`aria-labelledby` | 自绘遮罩，焦点留在背后 |
| Listbox/Combobox | `role="listbox/option"`、`aria-selected`、`aria-activedescendant` | 高亮只靠 class，屏幕阅读器无感 |
| 图标按钮 | `aria-label` 或 `sr-only` 文本 | 只放 `<svg>`，读屏读出「按钮」 |

落地规则：

1. **能用库自带的无障碍就透传**（Element Plus `ElTabs` / antd `Tabs` 已含 ARIA），
   wrapper 不要重写角色与键盘处理。
2. wrapper **禁止**吃掉 `aria-*`、`tabindex`、`disabled` —— `$attrs` / `...rest` 必须透传。
3. Compound 组件的 context 只在缺失时报错，**不要**因为「简化」而省略 `role`。
4. 只有图标类节点 `aria-hidden="true"`；表单 label 用 `<label for>` 或 `aria-label`，不靠 placeholder 顶替。

## 8. 反模式

1. Compound 只有一个使用点 → 直接用一次性的组件
2. Polymorphic 类型写不干净（`any` 兜底）→ 收益全无，还丢类型安全
3. Headless hook 里塞视觉（返回 class 名）→ 换个皮肤就得改 hook
4. controlled + uncontrolled 双写：`watch` 外部值再 `emit` 回去，形成回环
5. `forwardRef` 暴露整个 DOM 节点，允许外部随便改
6. 自定义 Tabs/Accordion/Dialog 却只做视觉、不给键盘与 ARIA
7. wrapper 拦了下一页的 `disabled` / `aria-*`，a11y 在封装层断链
