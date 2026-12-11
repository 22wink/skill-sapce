# 封装模式与骨架（patterns.md）

> 代码是**骨架示意**，不是可直接粘贴的业务实现。
> React 例取自 bulletproof-react 示例；Vue 例为等价改写，按项目组件库（Element Plus / antd-vue / 内部 DS）替换。
>
> 本文件是**日常高频骨架**（拆函数、变体、slot、包装库、弹窗、表单、导出、Storybook）。
> 更复杂的 API 形态（Compound / Polymorphic / Headless / 受控统一）在
> [composition-patterns.md](composition-patterns.md)；样式与 token 边界在
> [tokens-and-theming.md](tokens-and-theming.md)。

## 1. 别在组件里写渲染函数

### 反例（父组件退化成函数集合）

```tsx
function Component() {
  function renderItems() {
    return <ul>...</ul>;
  }
  return <div>{renderItems()}</div>;
}
```

### 改法：一块可当作单位的 UI → 独立组件

```tsx
function Items() {
  return <ul>...</ul>;
}

function Component() {
  return (
    <div>
      <Items />
    </div>
  );
}
```

Vue 同理：`<template>` 里不要靠多个 `v-if` 分支 + 计算属性拼整块结构，直接拆子组件。

## 2. props 收敛：变体表代替布尔堆叠

### 反例

```vue
<AppBadge :is-danger="x" :is-warning="y" :is-success="z" :show-dot="d" />
```

### 改法

```vue
<!-- app-badge.vue -->
<script setup lang="ts">
type Variant = 'default' | 'success' | 'warning' | 'danger';

const props = withDefaults(
  defineProps<{
    variant?: Variant;
    dot?: boolean;
  }>(),
  { variant: 'default', dot: false },
);

const variantClass: Record<Variant, string> = {
  default: 'badge--default',
  success: 'badge--success',
  warning: 'badge--warning',
  danger: 'badge--danger',
};
</script>

<template>
  <span :class="['badge', variantClass[props.variant]]">
    <i v-if="dot" class="badge__dot" aria-hidden="true" />
    <slot />
  </span>
</template>
```

要点：**枚举 + 一张映射表**，新增变体只加一行，不新增 prop。

## 3. 组合点优先：用 slot / children 消掉装饰 props

React（render prop，来自覆盖层组件写法）：

```tsx
<Form onSubmit={onSubmit} schema={schema}>
  {(form) => (
    <>
      <FormField control={form.control} name="email" render={({ field }) => <Input {...field} />} />
      <Button isLoading={form.formState.isSubmitting}>提交</Button>
    </>
  )}
</Form>
```

Vue 等价（具名 slot + 默认 slot 传 context）：

```vue
<AppForm :schema="schema" @submit="onSubmit">
  <template #default="{ errors, submitting }">
    <AppField name="email" :error="errors.email">
      <AppInput v-model="form.email" />
    </AppField>
    <AppButton type="primary" :loading="submitting">提交</AppButton>
  </template>
</AppForm>
```

判定：**如果某个 prop 的唯一作用是「塞一块 UI 进去」，它就该是 slot / children。**

## 4. 隔离第三方组件（wrapper 只换接口）

上游 Button 的例子（React + cva + Radix Slot）：

```tsx
export type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean;
    isLoading?: boolean;
    icon?: React.ReactNode;
  };

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, isLoading, icon, children, ...props }, ref) => {
    const Comp = asChild ? Slot : 'button';
    return (
      <Comp className={cn(buttonVariants({ variant, size, className }))} ref={ref} {...props}>
        {isLoading && <Spinner size="sm" className="text-current" />}
        {!isLoading && icon && <span className="mr-2">{icon}</span>}
        <span className="mx-2">{children}</span>
      </Comp>
    );
  },
);
```

Vue / Element Plus 等价（`inheritAttrs: false` + `v-bind="$attrs"` 透传）：

```vue
<!-- packages/ui/src/app-button.vue -->
<script setup lang="ts">
defineOptions({ inheritAttrs: false });

type Variant = 'primary' | 'default' | 'danger' | 'text';

const props = withDefaults(
  defineProps<{
    variant?: Variant;
    size?: 'small' | 'default' | 'large';
    loading?: boolean;
    icon?: string;
  }>(),
  { variant: 'default', size: 'default', loading: false },
);

const elType = computed(() =>
  props.variant === 'primary' ? 'primary' : props.variant === 'danger' ? 'danger' : '',
);
</script>

<template>
  <el-button
    :type="elType"
    :size="props.size"
    :loading="props.loading"
    :icon="props.icon"
    v-bind="$attrs"
  >
    <slot />
  </el-button>
</template>
```

要点：

- 业务只见 `AppButton`，不直接 import `el-button` / `Button`。
- 只收敛**需要统一口径**的 props（loading、variant、size），其余透传，别镜像整张 API。
- 换库/大版本升级时，改动收敛在这一层。

## 5. 第三方路由跳转包装（避免全站散落样式与行为）

```tsx
export const Link = ({ className, children, ...props }: LinkProps) => (
  <RouterLink className={cn('text-slate-600 hover:text-slate-900', className)} {...props}>
    {children}
  </RouterLink>
);
```

用途：统一外链/内链的 `target`、`rel`、埋点、禁用态。Vue 用 `<RouterLink>` 包一层 `AppLink` 即可。

## 6. 确认弹窗：组合式，而非 20 个开关

上游 `ConfirmationDialog` 的契约很值得抄：**把「触发按钮」和「确认按钮」当 children 传进来**，弹窗只负责显隐、标题、图标语气、关闭时机。

```tsx
export type ConfirmationDialogProps = {
  triggerButton: React.ReactElement;
  confirmButton: React.ReactElement;
  title: string;
  body?: string;
  cancelButtonText?: string;
  icon?: 'danger' | 'info';
  isDone?: boolean;
};
```

Vue 版要点：

```vue
<AppConfirmDialog
  :open="open"
  title="删除该条记录？"
  icon="danger"
  :body="`已选 ${count} 条，删除后不可恢复。`"
  @update:open="open = $event"
  @confirm="onDelete"
>
  <template #trigger>
    <AppButton variant="danger">删除</AppButton>
  </template>
</AppConfirmDialog>
```

- 显隐由 `useDisclosure` / `ref` 管，**不在弹窗内部吞状态**。
- `isDone` 这类「外部完成信号」走 `watch` 关闭，而不是让父组件手动 `close()`——少一个遗忘点。
- 危险语气用 `icon: 'danger' | 'info'` 枚举，而不是 `isDanger isRed hasWarningIcon`。

## 7. 表单字段：FieldWrapper 统一 label / error

```tsx
export const FieldWrapper = ({ label, error, children }: FieldWrapperProps) => (
  <div>
    <Label>
      {label}
      <div className="mt-1">{children}</div>
    </Label>
    <Error errorMessage={error?.message} />
  </div>
);

export type InputProps = React.InputHTMLAttributes<HTMLInputElement> &
  FieldWrapperPassThroughProps & {
    registration: Partial<UseFormRegisterReturn>;
  };
```

Vue / Element Plus 版：包 `ElFormItem`，把 `label`、`prop`、`error`、`required` 一处收敛，业务字段只写自己真正关心的 props。

判定：**label/错误展示重复出现 3 次 → 立刻收敛到 wrapper。**

## 8. 受控 + 非受控双支持（可复用组件标配）

```ts
// useDisclosure：显隐逻辑抽成 hook，避免每个弹窗重写
export const useDisclosure = (initial = false) => {
  const [isOpen, setIsOpen] = React.useState(initial);
  const open = React.useCallback(() => setIsOpen(true), []);
  const close = React.useCallback(() => setIsOpen(false), []);
  const toggle = React.useCallback((s) => setIsOpen((v) => !v), []);
  return { isOpen, open, close, toggle };
};
```

Vue：

```ts
export function useDisclosure(initial = false) {
  const open = ref(initial);
  return {
    open,
    onOpen: () => (open.value = true),
    onClose: () => (open.value = false),
    onToggle: () => (open.value = !open.value),
  };
}
```

组件暴露 `modelValue` / `open` 时，内部状态只是**缺省回退**，不要与外部状态双写。
统一实现（`useControllableState` / `useControllable`）见
[composition-patterns.md §4](composition-patterns.md)。

## 9. 导出边界

- 组件库入口**显式导出**，避免 `export *` 连锁：

  ```ts
  export { AppButton } from './app-button';
  export { AppDialog } from './app-dialog';
  ```

- 业务副作用（store、request）不进组件库包；组件库只依赖 props / emit / slot。
- 图省事全量 re-export 会导致 tree-shaking 失效、循环依赖、冷启动变慢（Vite 尤甚）。

## 10. Storybook / demo：封装的验收方式

- 每个共享组件至少有 **默认 / 变体 / 边界（空、超长、禁用、loading）** 三个 story。
- Story 是「这个组件能否独立渲染」的证据：需要页面 store 才能渲染 → 契约有问题。
- 没有 Storybook 的仓库，用极简 demo 页或组件测试代替，别省略这一步。
