# 框架对照（framework-mapping.md）

> `SKILL.md` 里的判断规则是框架无关的；这里只放「**同一件事在各框架怎么写**」。
> 四列并列，避免规则被复制成四份。

## 1. 分层术语与目录

| 职责 | Vue 3 | React | Svelte 5 | Angular |
| ------ | ------- | ------- | ---------- | --------- |
| 视图层 | `views/` + `.vue` | `pages/` + `.tsx` | `routes/` + `.svelte` | 路由组件 |
| 展示层 | `components/` | `components/` | `components/` | `components/` |
| 逻辑层 | `composables/useXxx.ts` | `hooks/useXxx.ts` | `use-xxx.svelte.ts` | `services/` |
| 请求层 | `api/` | `api/` | `api/` | `services/http/` |
| 全局状态 | `stores/`（Pinia） | `stores/`（Zustand / Jotai / Redux） | `*.svelte.ts`（runes） | `services/store`（NgRx / Signal） |
| 类型/工具 | `types/` `utils/` | `types/` `utils/` | `types/` `utils/` | `models/` `utils/` |

## 2. 逻辑层：状态与派生

### Vue 3（composable）

```ts
// composables/useOrderList.ts
import { ref, computed, watch } from 'vue';

export function useOrderList() {
  const rows = ref<Order[]>([]);
  const loading = ref(false);
  const error = ref<Error | null>(null);
  const page = ref(1);
  const count = computed(() => rows.value.length);

  async function load() { /* … */ }

  watch(page, load, { immediate: true });
  return { rows, loading, error, page, count, load };
}
```

### React（custom hook）

```ts
// hooks/use-order-list.ts
import { useCallback, useEffect, useMemo, useState } from 'react';

export function useOrderList() {
  const [rows, setRows] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const [page, setPage] = useState(1);
  const count = useMemo(() => rows.length, [rows]);

  const load = useCallback(async () => { /* … */ }, [page]);

  useEffect(() => { void load(); }, [load]);
  return { rows, loading, error, page, setPage, count, load };
}
```

### Svelte 5（runes）

```ts
// use-order-list.svelte.ts
export function createOrderList() {
  let rows = $state<Order[]>([]);
  let loading = $state(false);
  let page = $state(1);
  const count = $derived(rows.length);

  async function load() { /* … */ }

  $effect(() => { void load(); });
  return { get rows() { return rows; }, get loading() { return loading; },
           get page() { return page; }, set page(v) { page = v; }, get count() { return count; }, load };
}
```

### Angular（service）

```ts
// services/order-list.service.ts
@Injectable({ providedIn: 'root' })
export class OrderListService {
  private readonly rows = signal<Order[]>([]);
  readonly loading = signal(false);
  readonly page = signal(1);
  readonly count = computed(() => this.rows().length);

  async load(): Promise<void> { /* … */ }
}
```

### 差异要点

| 事项 | Vue | React | Svelte | Angular |
| ------ | ----- | ------- | -------- | --------- |
| 响应式原语 | `ref` / `reactive` | `useState` | `$state` | `signal` |
| 派生 | `computed` | `useMemo` | `$derived` | `computed` |
| 副作用/监听 | `watch` / `watchEffect` | `useEffect` | `$effect` | `effect` |
| 稳定引用 | 函数天然稳定 | 必须 `useCallback` / `useMemo` | 天然稳定 | 天然稳定 |
| 在渲染期读状态 | 直接读 `.value` | 直接读变量 | 直接读 | 调 signal |
| 常见坑 | 解构 `ref` 丢响应性 | `useEffect` 依赖漏项 / 重复请求 | `$effect` 里写状态成环 | `effect` 里同步读取顺序 |

> React 的「依赖数组」是独有负担：**逻辑层建议内部封装成「只返回稳定的 actions」**，
> 让视图层不写 `useEffect`，这也是把请求从组件移到 hook 的主要收益。

## 3. 逻辑层：跨组件共享（无需全局 store）

| 框架 | 手段 |
| ------ | ------ |
| Vue | `provide` / `inject`（+ `readonly` 保护）；`InjectionKey` 配 TS |
| React | `createContext` + `useContext`；Provider 在视图层挂 |
| Svelte | `setContext` / `getContext`（SSR 安全） |
| Angular | 组件级 `providers` 或 `providedIn: 'root'` |

判据不变：**只在某个子树共享 → 用上下文；跨页面长期共享 → 全局状态层。**

## 4. 展示组件契约

| 框架 | 收 props | 向上通知 | 透传属性 |
| ------ | ---------- | ---------- | ---------- |
| Vue | `defineProps<T>()` | `defineEmits` / 回调 prop | `v-bind="$attrs"`（`inheritAttrs: false`） |
| React | props 参数 | 回调 prop（`onCancel`） | `...rest` |
| Svelte | `$props()` | 回调 prop | `{...rest}` |
| Angular | `@Input()` / `input()` | `@Output()` / `output()` | 组件宿主元素 |

事件命名：Vue 用 `emit('cancel', id)`，React 用 `onCancel(id)` —— **语义一致，双向都能映射**。
不要在 Vue 里为了「统一」也写 `onCancel` prop（丢掉 `.sync` / 修饰符风格，收益为负）。

## 5. 表单值归属

| 框架 | 表单库 | 说明 |
| ------ | -------- | ------ |
| Vue | vee-validate + zod、Element Plus `ElForm` | `ElForm` 自带校验；复杂表单建议 vee-validate |
| React | react-hook-form + zod、Formik | RHF 非受控为主，重渲染少 |
| Svelte | superforms、felte | |
| Angular | Reactive Forms | |

共同原则：**表单值不进全局 store**；提交成功后写 store / 失效查询缓存。

## 6. 提示与反馈归属

| 框架/库 | 提示 API | 归属 |
| --------- | ---------- | ------ |
| Vue + Element Plus | `ElMessage` / `ElNotification` | 视图层 / 容器组件 |
| Vue + antd-vue | `message` / `notification` | 同上 |
| React + antd | `message` / `notification` | 同上 |
| React + sonner | `toast` | 同上 |
| Svelte | `svelte-french-toast` 等 | 同上 |

**红线一致**：请求层与逻辑层**不 import 提示库**。逻辑层返回 `error`，
由触发操作的视图层决定「toast / 表单内联 / 错误页」。

## 7. 查询库（服务端状态缓存）

| 框架 | 库 |
| ------ | ----- |
| React | TanStack Query（`@tanstack/react-query`）、SWR |
| Vue | `@tanstack/vue-query`、`@vueuse/core` 的 `useFetch`（限 Nuxt） |
| Svelte | `@tanstack/svelte-query` |
| Angular | `@tanstack/angular-query`、NgRx Data |

引入后，**逻辑层的 `useXxxList` 应退化为查询库的薄封装**（key 约定 + 参数映射），
不要同时手写缓存和失效逻辑。

## 8. URL 状态

| 框架 | 读 | 写 |
| ------ | ----- | ----- |
| Vue Router | `useRoute().query` | `router.replace({ query })` |
| React Router | `useSearchParams()` | `setSearchParams()` |
| SvelteKit | `$page.url.searchParams` | `goto(url)` |
| Angular Router | `ActivatedRoute.queryParamMap` | `router.navigate([], { queryParams })` |

原则：页码 / 筛选 / tab 进 URL；`replace` 而非 `push`（避免回退历史被筛选污染）。

## 9. 竞态处理（逻辑层内，跨框架同构）

```ts
// 通用思路：请求序号 + 丢弃过期响应
let seq = 0;
async function load() {
  const mine = ++seq;
  const data = await getOrderList({ page: page.value }); // React: page 变量
  if (mine !== seq) return;
  rows.value = data.list;                                // React: setRows(data.list)
}
```

| 框架/库 | 现成方案 |
| --------- | ---------- |
| TanStack Query（全框架） | 自带 stale 判定与取消，直接用 |
| Vue | `watch` 的 `onCleanup` + `AbortController` |
| React | `useEffect` cleanup 里 `aborted = true` 或 `AbortController` |
| Svelte | `$effect` 返回清理函数 |
| Angular | `switchMap` / `takeUntilDestroyed` |

## 10. 依赖矩阵的 lint 落地

规则本身与框架 / linter 都无关，只换「目录映射」和「配置语法」。三档方案，
从零依赖到完整矩阵，可以逐级升级。

### 10.1 方案选择

| 档 | 工具 | 能拦什么 | 代价 |
| ---- | ------ | ---------- | ------ |
| **① 零依赖** | oxlint 原生 `no-restricted-imports` + `overrides` | 「某目录不许 import 某前缀」这类粗粒度禁令 | 要按层写多条 override，层多时啰嗦 |
| **② 轻量** | `oxlint-plugin-import-next` → `import-next/no-restricted-paths` | 同 eslint 的 `zones`（target / from / except） | 多一个 devDependency |
| **③ 完整矩阵** | `eslint-plugin-boundaries` 经 `jsPlugins` 加载 | 元素类型化 + 依赖矩阵一次配完，报错文案最友好 | 需要 `import/resolver` |

> ⚠️ **已实测**：oxlint 原生 `import` 插件**没有** `no-restricted-paths`
> （写进配置会直接报 `Rule 'no-restricted-paths' not found in plugin 'import'`，
> 官方 tracking issue 里该规则仍是未实现状态）。所以第 ② ③ 档必须走 JS 插件。

### 10.2 oxlint ①：零依赖（原生 `no-restricted-imports`）

`.oxlintrc.json`：

```json
{
  "plugins": ["import"],
  "rules": {
    "no-restricted-imports": ["error", {
      "patterns": [
        { "group": ["@/api/*", "**/api/*"], "message": "展示层/逻辑层以外的代码禁止直接 import 请求层。" },
        { "group": ["@/stores/*", "**/stores/*"], "message": "不要直接读全局状态，请由父级传 props。" }
      ]
    }]
  },
  "overrides": [
    {
      "files": ["src/views/**", "src/composables/**", "src/hooks/**"],
      "rules": {
        "no-restricted-imports": ["error", {
          "patterns": [
            { "group": ["@/api/*", "**/api/*"], "message": "保持：允许请求层" },
            { "group": ["@/stores/*", "**/stores/*"], "message": "不要直接读全局状态，请由父级传 props。" }
          ]
        }]
      }
    }
  ]
}
```

**关键坑（已实测）**：oxlint 的 `overrides[].rules` 是**整体替换**，不是合并 ——
override 里必须把父级 `patterns` 完整重写一遍，否则父级禁令在那些文件里直接失效。
这也是 Uniswap / Expensify 等把 `patterns` 抽成常量在 override 里展开的原因。

`ignorePatterns` 记得排除 `**/node_modules/**`，否则会把依赖里的源码一起报出来。

### 10.3 oxlint ②：`import-next/no-restricted-paths`

```bash
pnpm add -D oxlint-plugin-import-next
```

```json
{
  "ignorePatterns": ["**/node_modules/**"],
  "jsPlugins": ["oxlint-plugin-import-next"],
  "rules": {
    "import-next/no-restricted-paths": ["error", {
      "basePath": ".",
      "zones": [
        {
          "target": ["./src/api", "./src/stores"],
          "from": "./src",
          "except": ["./src/api", "./src/types.ts", "./src/utils"],
          "message": "内层禁止 import 外层（请求层/全局状态层只认类型与 utils）。"
        },
        {
          "target": "./src/components",
          "from": "./src/api",
          "message": "展示层禁止直接 import 请求层，请走逻辑层。"
        }
      ]
    }]
  }
}
```

实测报错形如：
`import-next(no-restricted-paths): 🏗️ Unexpected path "../api/order" imported in restricted zone. …`

`zones` 语义与 `eslint-plugin-import` 一致：`target` 里的文件不许 import `from` 里的文件，
`except` 开白名单。**注意 `except` 要写完整相对路径**（`./src/api`），写 `./api` 不生效。

### 10.4 oxlint ③：`eslint-plugin-boundaries`（推荐，完整矩阵）

```bash
pnpm add -D eslint-plugin-boundaries eslint-import-resolver-typescript
```

`.oxlintrc.json`（**已实测可用**，oxlint 1.74 与 1.97 均通过）：

```json
{
  "ignorePatterns": ["**/node_modules/**"],
  "jsPlugins": ["eslint-plugin-boundaries"],
  "settings": {
    "boundaries/elements": [
      { "type": "views",      "pattern": "src/views" },
      { "type": "components", "pattern": "src/components" },
      { "type": "logic",      "pattern": ["src/composables", "src/hooks"] },
      { "type": "api",        "pattern": "src/api" },
      { "type": "store",      "pattern": "src/stores" }
    ],
    "import/resolver": {
      "typescript": { "alwaysTryTypes": true },
      "node": true
    }
  },
  "rules": {
    "boundaries/dependencies": ["error", {
      "default": "disallow",
      "policies": [
        { "from": { "element": { "type": "views" } },
          "allow": { "to": { "element": { "type": ["components", "logic", "api", "store"] } } } },
        { "from": { "element": { "type": "components" } },
          "allow": { "to": { "element": { "type": ["components", "logic"] } } } },
        { "from": { "element": { "type": "logic" } },
          "allow": { "to": { "element": { "type": ["logic", "api", "store"] } } } },
        { "from": { "element": { "type": "api" } },
          "allow": { "to": { "element": { "type": "api" } } } },
        { "from": { "element": { "type": "store" } },
          "allow": { "to": { "element": { "type": "store" } } } }
      ]
    }]
  }
}
```

实测报错形如：
`boundaries(dependencies): There is no policy allowing dependencies from elements of type "components" to elements of type "api"`

四个必须注意的点（每一条都是踩过的坑）：

1. **`pattern` 写目录路径，不要写 `src/views/**/*`**。默认是 `folder` 模式，
   目录路径会递归包含子目录；写成 `**/*` 这种 glob 反而一个都匹配不上，
   满屏 `no-unknown-files`。
2. **`import/resolver` 必须配**。不配时相对导入被判为 unknown，别名导入被静默归为 external
   —— 规则看似全过，其实一条没生效。
3. **规则名用 `boundaries/dependencies` + `policies`**。`boundaries/element-types` 和
   `rules` 都还能跑，但会打印两条 deprecation 警告（v7 已改名）。
4. **`allow` 里要包一层 `to`**：`allow: { to: { element: { type: [...] } } }`。
   直接写 `allow: { element: ... }` 不报错也不生效。

### 10.5 ESLint 版（boundaries）

```js
// eslint.config.js（flat config）
{
  settings: {
    'boundaries/elements': [
      { type: 'views',      pattern: 'src/views' },
      { type: 'components', pattern: 'src/components' },
      { type: 'logic',      pattern: ['src/composables', 'src/hooks'] },
      { type: 'api',        pattern: 'src/api' },
      { type: 'store',      pattern: 'src/stores' },
      { type: 'types',      pattern: ['src/types', 'src/utils'] },
    ],
  },
  rules: {
    'boundaries/dependencies': ['error', {
      default: 'disallow',
      policies: [
        { from: { element: { type: 'views' } },
          allow: { to: { element: { type: ['components', 'logic', 'api', 'store', 'types'] } } } },
        { from: { element: { type: 'components' } },
          allow: { to: { element: { type: ['components', 'logic', 'types'] } } } },
        { from: { element: { type: 'logic' } },
          allow: { to: { element: { type: ['logic', 'api', 'store', 'types'] } } } },
        { from: { element: { type: 'api' } },
          allow: { to: { element: { type: ['api', 'types'] } } } },
        { from: { element: { type: 'store' } },
          allow: { to: { element: { type: ['store', 'types'] } } } },
      ],
    }],
  },
}
```

### 10.6 其他 linter / 框架

| 环境 | 做法 |
| ------ | ------ |
| ESLint | 上面 10.5，或零依赖用 `import/no-restricted-paths` 的 `zones` |
| oxlint | 10.2 / 10.3 / 10.4 三档任选 |
| Vite+（`vite-plus`） | 同 oxlint，配置写进 `defineConfig({ lint: { jsPlugins, rules } })` |
| Angular | 多用 `@typescript-eslint` + `dependency-cruiser` |
| SvelteKit | 同 oxlint / ESLint，`eslint-plugin-boundaries` 目录规则一致 |

> **`boundaries/include` 不是必需的**：只在「config 文件也被 lint 到、报 unknown element」
> 时才需要加 `"boundaries/include": ["src/**/*"]` 收窄分析范围。加了它但 pattern 写成
> glob 时反而全部失配 —— 两者一起用要小心。
>
> 顺带：用了 oxfmt 的话，它的 import 排序和 `no-restricted-imports` 不冲突（一个排序、一个拦 import），
> 但**别再用 `import/order`** —— oxlint 明确不实现它，交给 oxfmt。

## 11. 一句话对照总表

| 判断规则（框架无关） | Vue | React | Svelte | Angular |
| ---------------------- | ----- | ------- | -------- | --------- |
| 逻辑层叫什么 | composable | custom hook | `*.svelte.ts` | service |
| 状态放哪 | `ref` | `useState` | `$state` | `signal` |
| 派生 | `computed` | `useMemo` | `$derived` | `computed` |
| 副作用 | `watch` | `useEffect` | `$effect` | `effect` |
| 子树上共享 | `provide/inject` | Context | `setContext` | 组件 providers |
| 透传属性 | `$attrs` | `...rest` | `...rest` | 宿主元素 |
| 提示归属 | 视图层 | 视图层 | 视图层 | 视图层 |
| 服务端缓存 | vue-query | TanStack Query | svelte-query | angular-query |
| URL 状态 | `useRoute().query` | `useSearchParams` | `$page.url` | `queryParamMap` |

**规则只有一套，写法四套。** 新增框架时只需在本文件加一列，不要复制 SKILL.md。
