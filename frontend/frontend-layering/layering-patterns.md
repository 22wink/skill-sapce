# 分层骨架与迁移路径（layering-patterns.md）

> 从「所有东西在一个组件文件里」走向分层，步骤化、可增量。
> 每步都能单独上线，不需要一次性重构。
>
> 代码给 **Vue 3 / React 双版本**；其余框架的等价写法见
> [framework-mapping.md](framework-mapping.md)。规则（判断表、依赖矩阵）在 [SKILL.md](SKILL.md)。

## 0. 目录骨架

### Vue 3

```text
src/
├── views/            # 页面编排
├── components/       # 共享展示组件
├── composables/      # 交互 + 业务规则
├── api/              # 请求声明
├── stores/           # 跨页状态（Pinia）
├── utils/            # 纯函数
├── constants/        # 常量、枚举、权限码
└── types/            # 共享类型
```

### React

```text
src/
├── app/              # 路由、Provider 装配
├── pages/            # 页面编排
├── components/       # ui/（通用薄封装）+ 业务展示组件
├── hooks/            # 交互 + 业务规则
├── api/              # 请求声明
├── stores/           # 跨页状态（Zustand / Context）
├── utils/            # 纯函数
├── constants/
└── types/
```

两者只差两个目录名（`views↔pages`、`composables↔hooks`），层数完全一致。

加上 feature 目录时（中大型）：

```text
src/
├── features/order/{api,components,composables|hooks,types}/
├── shared/{components,composables|hooks,utils,types}/
└── views/ 或 pages/
```

规则不变：`features/*` 不互相 import，`shared/*` 不 import `features/*`。

## 1. 从「胖组件」到分层：三步走

下面两个版本**问题完全相同**，只是语法不同 —— 这正是「规则框架无关」的证据。

### 原始形态（Vue 版）

```vue
<script setup lang="ts">
import { ref, onMounted } from 'vue';
import request from '@/utils/http';
import { ElMessage } from 'element-plus';

const rows = ref([]);
const loading = ref(false);
const page = ref(1);
const keyword = ref('');

async function load() {
  loading.value = true;
  try {
    const res = await request.get('/v1/orders', { params: { page: page.value, keyword: keyword.value } });
    rows.value = res.data.list.map((o) => ({
      ...o,
      statusText: o.status === 'PAID' ? '已支付' : '未支付',
      canCancel: o.status === 'UNPAID' && o.amount < 100000,
    }));
  } catch (e) {
    ElMessage.error('加载失败');
  } finally {
    loading.value = false;
  }
}

async function cancel(row) {
  await request.post(`/v1/orders/${row.id}/cancel`);
  ElMessage.success('已取消');
  load();
}

onMounted(load);
</script>
```

### 原始形态（React 版）

```tsx
// pages/order-list.tsx
import { useEffect, useState } from 'react';
import request from '@/utils/http';
import { message } from 'antd';

export function OrderListPage() {
  const [rows, setRows] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [keyword, setKeyword] = useState('');

  async function load() {
    setLoading(true);
    try {
      const res = await request.get('/v1/orders', { params: { page, keyword } });
      setRows(res.data.list.map((o: Order) => ({
        ...o,
        statusText: o.status === 'PAID' ? '已支付' : '未支付',
        canCancel: o.status === 'UNPAID' && o.amount < 100000,
      })));
    } catch (e) {
      message.error('加载失败');
    } finally {
      setLoading(false);
    }
  }

  async function cancel(row: Order) {
    await request.post(`/v1/orders/${row.id}/cancel`);
    message.success('已取消');
    await load();
  }

  useEffect(() => { void load(); }, []);

  return /* … */ null;
}
```

### 问题清单（两份代码逐条对应）

| 症状 | 层错位 | Vue | React |
| ------ | -------- | ----- | ------- |
| URL 与参数拼在组件里 | 请求声明应在请求层 | `request.get` | `request.get` |
| `loading/error/rows` 在组件里 | 数据状态应在逻辑层 | `ref` | `useState` |
| `statusText` 计算在组件里 | 展示转换应在 `utils` 或视图 | 同上 | 同上 |
| `canCancel` 业务规则在组件里 | 规则应在逻辑层 / `domain` | 同上 | 同上 |
| 弹提示写在请求处 | 提示应由调用方决定 | `ElMessage` | `message` |
| 取消后整表重拉 | 应由状态层局部更新 | `load()` | `load()` |
| 依赖数组 / watch 漏项 | 逻辑应内聚到逻辑层 | 无（改 ref 触发） | 空数组 `[]` 永远只跑一次 |

> React 多一条独有陷阱：**逻辑层把 `load` 封成稳定引用后，视图层不再需要写 `useEffect`**。
> 这也是「请求从组件搬到 hook」的最大收益之一。

### 第 1 步：抽请求层（只搬声明，不改行为）

### 两版相同

```ts
// api/order.ts
import request from '@/utils/http';
import type { Order, OrderListParams, PageResult } from '@/types/order';

export function getOrderList(params: OrderListParams): Promise<PageResult<Order>> {
  return request.get('/v1/orders', { params }).then((r) => r.data);
}

export function cancelOrder(id: string): Promise<void> {
  return request.post(`/v1/orders/${id}/cancel`).then(() => undefined);
}
```

此时请求层**没有**提示库、**没有** `statusText`、**没有** 状态。

### 第 2 步：抽逻辑层（数据 + 状态 + 规则）

### Vue（composable）

```ts
// composables/useOrderList.ts
import { ref, watch } from 'vue';
import { getOrderList, cancelOrder } from '@/api/order';
import type { Order } from '@/types/order';

export function useOrderList() {
  const rows = ref<Order[]>([]);
  const total = ref(0);
  const loading = ref(false);
  const error = ref<Error | null>(null);
  const page = ref(1);
  const keyword = ref('');
  let seq = 0;

  async function load() {
    const mine = ++seq;
    loading.value = true;
    error.value = null;
    try {
      const res = await getOrderList({ page: page.value, keyword: keyword.value });
      if (mine !== seq) return;              // 丢弃过期响应
      rows.value = res.list;
      total.value = res.total;
    } catch (e) {
      error.value = e as Error;              // 只记录，不弹提示
    } finally {
      if (mine === seq) loading.value = false;
    }
  }

  // 业务规则：独立小函数，可单测，详情页也能复用
  const canCancel = (o: Order) => o.status === 'UNPAID' && o.amount < 100000;

  async function cancel(id: string) {
    await cancelOrder(id);
    const target = rows.value.find((r) => r.id === id);   // 局部更新，不整表重拉
    if (target) target.status = 'CANCELED';
  }

  watch([page, keyword], load, { immediate: true });

  return { rows, total, loading, error, page, keyword, load, cancel, canCancel };
}
```

### React（custom hook）

```ts
// hooks/use-order-list.ts
import { useCallback, useEffect, useRef, useState } from 'react';
import { cancelOrder, getOrderList } from '@/api/order';
import type { Order } from '@/types/order';

// 业务规则：纯函数，放钩子外，可单测、可复用
export const canCancel = (o: Order) => o.status === 'UNPAID' && o.amount < 100000;

export function useOrderList(page: number, keyword: string) {
  const [rows, setRows] = useState<Order[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const seq = useRef(0);

  const load = useCallback(async () => {
    const mine = ++seq.current;
    setLoading(true);
    setError(null);
    try {
      const res = await getOrderList({ page, keyword });
      if (mine !== seq.current) return;       // 丢弃过期响应
      setRows(res.list);
      setTotal(res.total);
    } catch (e) {
      setError(e as Error);                   // 只记录，不弹提示
    } finally {
      if (mine === seq.current) setLoading(false);
    }
  }, [page, keyword]);

  const cancel = useCallback(async (id: string) => {
    await cancelOrder(id);
    setRows((prev) => prev.map((r) => (r.id === id ? { ...r, status: 'CANCELED' } : r)));
  }, []);

  useEffect(() => { void load(); }, [load]);

  return { rows, total, loading, error, load, cancel, canCancel };
}
```

要点（两版一致）：

- **逻辑层不弹提示**，只暴露 `error`；谁触发操作谁决定提示方式。
- 业务规则导出，详情页也能复用同一判定（React 版直接放模块级纯函数更彻底）。
- 取消后**局部更新**，不整表重拉。
- 竞态：序号 + 丢弃过期响应；Vue 也可用 `AbortController`，React 看 `useEffect` cleanup。

**React 差异点**：分页/筛选既可由视图层持有（`useState` 传入 hook），
也可由 hook 内部持有。前者更符合「URL 优先」（视图层能直接同步 `useSearchParams`），
推荐**受控传入**，让 hook 无内部状态、易测。

### 第 3 步：视图层变薄（只编排 + 决定提示）

### Vue

```vue
<script setup lang="ts">
import { ElMessage } from 'element-plus';
import OrderTable from '@/components/order-table.vue';
import { useOrderList } from '@/composables/useOrderList';

const { rows, total, loading, error, page, keyword, cancel, canCancel } = useOrderList();

async function onCancel(id: string) {
  try {
    await cancel(id);
    ElMessage.success('已取消');
  } catch {
    ElMessage.error('取消失败');
  }
}
</script>

<template>
  <OrderTable
    :rows="rows" :total="total" :loading="loading" :error="error"
    v-model:page="page" v-model:keyword="keyword"
    :can-cancel="canCancel"
    @cancel="onCancel"
  />
</template>
```

### React

```tsx
// pages/order-list.tsx
import { message } from 'antd';
import { OrderTable } from '@/components/order-table';
import { canCancel, useOrderList } from '@/hooks/use-order-list';
import { useOrderFilters } from '@/hooks/use-order-filters'; // 页码/关键词 → URL

export function OrderListPage() {
  const { page, keyword, setPage, setKeyword } = useOrderFilters();
  const { rows, total, loading, error, cancel } = useOrderList(page, keyword);

  async function handleCancel(id: string) {
    try {
      await cancel(id);
      message.success('已取消');
    } catch {
      message.error('取消失败');
    }
  }

  return (
    <OrderTable
      rows={rows} total={total} loading={loading} error={error}
      page={page} keyword={keyword}
      onPageChange={setPage} onKeywordChange={setKeyword}
      canCancel={canCancel}
      onCancel={handleCancel}
    />
  );
}
```

两个组件都是纯展示：只收 props、只向上抛事件，删掉全局 store 也能单独渲染。

## 2. 依赖矩阵的执行方式

完整 lint 配置（含目录映射、Angular / SvelteKit 变体）见
[framework-mapping.md §10](framework-mapping.md#10-依赖矩阵的-lint-落地)。这里只给最小可用版：

**三档方案，从零依赖到完整矩阵**（oxlint / ESLint / Vite+ 都有对应写法）：
完整配置见 [framework-mapping.md §10](framework-mapping.md#10-依赖矩阵的-lint-落地)。

```js
// 完整矩阵（ESLint / oxlint jsPlugins 通用核心）
'boundaries/dependencies': ['error', {
  default: 'disallow',
  policies: [
    { from: { element: { type: 'views' } },
      allow: { to: { element: { type: ['components', 'logic', 'api', 'store'] } } } },
    { from: { element: { type: 'components' } },
      allow: { to: { element: { type: ['components', 'logic'] } } } },
    { from: { element: { type: 'logic' } },
      allow: { to: { element: { type: ['logic', 'api', 'store'] } } } },
    { from: { element: { type: 'api' } },
      allow: { to: { element: { type: 'api' } } } },
    { from: { element: { type: 'store' } },
      allow: { to: { element: { type: 'store' } } } },
  ],
}],
```

> ⚠️ oxlint 原生 `import` 插件**没有** `no-restricted-paths`（实测会报
> `Rule 'no-restricted-paths' not found`），要用得走 JS 插件或改用原生的
> `no-restricted-imports` + `overrides`。三档写法见 framework-mapping。

### Code Review 检查项（没上 lint 时用）

- `git diff` 里 `api/` 是否出现了提示库调用 / 路由 / 状态变量
- `components/` 是否新出现 `import ... from '@/api'`
- `composables/`（或 `hooks/`）是否出现了 `import ... from '@/components'`
- `stores/` 是否出现了只在一个页面消费的字段

## 3. 纯展示组件与容器组件

**Vue**

```ts
// 纯展示：契约清楚，只收数据与回调
defineProps<{ rows: Order[]; loading: boolean; error: Error | null }>();
defineEmits<{ cancel: [id: string] }>();
```

**React**

```ts
// 纯展示：props 即契约
type OrderTableProps = {
  rows: Order[];
  loading: boolean;
  error: Error | null;
  canCancel: (o: Order) => boolean;
  onCancel: (id: string) => void;
};
```

### 容器（少数，必须显式命名）

```vue
<!-- Vue: OrderPage.vue —— 取数 + 分发，不含视觉结构 -->
<script setup lang="ts">
const { rows, loading, error, cancel } = useOrderList();
</script>
<template>
  <OrderTable :rows="rows" :loading="loading" :error="error" @cancel="cancel" />
</template>
```

```tsx
// React: OrderContainer.tsx —— 同上
export function OrderContainer() {
  const { rows, loading, error, cancel } = useOrderList();
  return <OrderTable rows={rows} loading={loading} error={error} onCancel={cancel} />;
}
```

判据：容器里如果出现 `class="..."` / `className="..."` 与布局样式，
说明它在做展示层该做的事，应该往下沉。

## 4. 状态归属：常见争端的裁决

| 争端 | 裁决（框架无关） |
| ------ | ------------------ |
| 「这个筛选条件放全局 store 还是页面？」 | 需刷新保留 / 可分享 → **URL query**；否则页面内 |
| 「列表数据放 store 还是逻辑层？」 | 逻辑层 + 查询库；全局 store 只在多页需要同一份缓存时用（且要考虑失效） |
| 「用户信息由谁拉？」 | 应用启动（登录成功后）拉一次进全局 store，页面只读 |
| 「权限判断放哪？」 | `utils` / `domain` 纯函数 `hasPermission(code)` + store 提供 `codes`；组件只调纯函数 |
| 「弹窗开关能不能进全局 store？」 | 只在「被多个不相关位置触发」时才进；否则页面内 |
| 「表单值要不要进 store？」 | 不进。表单库自管；提交成功后写 store / 失效缓存 |

## 5. 增量迁移计划（按收益排序）

| 序 | 动作 | 收益 | 风险 |
| --- | ------ | ------ | ------ |
| 1 | 加分层 lint（只拦最致命 2 条） | 阻止继续恶化 | 极低 |
| 2 | 抽 `api/`（纯声明搬运） | 请求复用、类型收口 | 低 |
| 3 | 抽最高频列表的逻辑层 | 减重最多 | 中（注意竞态与重复请求） |
| 4 | 业务规则抽成纯函数并补单测 | 规则可验证 | 低 |
| 5 | 清理全局 store 里的页面临时状态 | 消除残留 bug | 中（需逐个确认生命周期） |
| 6 | 可分享状态迁到 URL | 可分享/可回退 | 中（路由参数约定） |

**不要**：一次性大重构、先把所有东西都建好空目录（会诱发「为了填目录而抽象」）。

## 6. 竞态与重复请求（抽逻辑层时最容易踩）

### 通用思路：请求序号 + 丢弃过期响应

```ts
let seq = 0;                       // React: const seq = useRef(0)
async function load() {
  const mine = ++seq;              // React: ++seq.current
  const data = await getOrderList({ page });   // Vue: page.value
  if (mine !== seq) return;
  rows.value = data.list;          // React: setRows(data.list)
}
```

| 框架 | 现成手段 |
| ------ | ---------- |
| TanStack Query（全框架） | 自带 stale 判定与请求取消，优先用 |
| Vue | `watch` 的 `onCleanup` + `AbortController` |
| React | `useEffect` cleanup 或 `AbortController` |
| Svelte | `$effect` 返回清理函数 |
| Angular | `switchMap` / `takeUntilDestroyed` |

- 快速切换筛选 / 页码时，晚到的旧响应会覆盖新数据 —— 这是**通用问题**，不是某框架特有。
- 同一份数据被多处调用逻辑层 → **会各发一次请求**。三种解法：提升到父级只调一次、
  用查询库的共享缓存、或在逻辑层内做模块级缓存（注意多实例与测试污染）。

## 7. 逻辑层里不该做的事

| 不该做 | 应改为 | Vue | React |
| -------- | -------- | ----- | ------- |
| 弹提示 | 暴露 `error`，调用方决定 | `ElMessage` | `message` / `toast` |
| import 组件 / 产出 UI | 逻辑层不产出视图 | ✅ | 返回 JSX 是反例 |
| 写样式类名 | 视觉归展示层 | `className` | `className` |
| 直接操作 DOM（除焦点/滚动） | 用模板 ref / callback ref 在视图层做 | `ref` 模板 | `useRef` + callback |
| 路由跳转 | 抛出事件 / 返回 `goDetail` 由视图绑定 | `useRouter().push` | `navigate()` |
| 一个逻辑单元管三个接口 | 拆数据型 / 操作型 | ✅ | ✅ |
