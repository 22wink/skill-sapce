# skill-sapce

个人 Agent Skills 仓库。按领域分类存放；每个 skill 是独立文件夹，内含给 Agent 读的 `SKILL.md`。

克隆本仓库**不会**自动生效，需要把 skill 安装到各工具约定的目录。

## 分类约定

| 目录 | 放什么 |
| ------ | -------- |
| `ui/` | 设计系统、视觉语言、布局模式、动效规范；**demo 仅为示意，落地需适配项目组件库/设计风格**（见 [`ui/README.md`](./ui/README.md)） |
| `frontend/` | 前端工程：框架约定、组件写法、样式工程 |
| `backend/` | 后端 / API / 数据模型 / 迁移 / 可靠性（见 [`backend/README.md`](./backend/README.md)） |
| `devops/` | CI、部署、环境、运维脚本 |
| `workflow/` | 通用开发流程：PR、commit、review、会话交接 |
| `product/` | 产品 / 需求 / 文档协作 |
| `tools/` | 外部工具与 CLI（禅道、Figma、MCP 等） |

空分类目录用 `.gitkeep` 占位，保证能推到远程。有 skill 后可删掉该目录下的 `.gitkeep`。

## 仓库结构

```text
skill-sapce/
├── README.md
├── ui/
│   ├── README.md             # Demo ≠ 业务皮肤；落地适配约定
│   ├── .gitkeep
│   ├── soft-card-ui/         # Soft Card UI 设计系统
│   │   ├── SKILL.md
│   │   ├── components.md
│   │   ├── platforms.md
│   │   └── tokens.md
│   ├── micro-interactions/   # 手势微交互组件
│   │   ├── SKILL.md
│   │   ├── components.md
│   │   └── demo.html         # 交互示意，非业务最终样式
│   ├── feedback-states/      # 操作反馈模式
│   │   ├── SKILL.md
│   │   ├── patterns.md
│   │   └── demo.html         # 交互示意，非业务最终样式
│   ├── feed-loading/         # 信息流加载（同构骨架→错开浮现）
│   │   ├── SKILL.md
│   │   ├── patterns.md
│   │   └── demo.html
│   └── data-table-interactions/  # 表格操作交互
│   │   ├── SKILL.md
│   │   ├── patterns.md
│   │   └── demo.html
│   ├── accessibility-compliance/  # 无障碍（WCAG / ARIA / 焦点 / 播报）
│   │   ├── SKILL.md
│   │   ├── wcag-2.2-checklist.md
│   │   ├── aria-patterns.md
│   │   └── mobile-a11y.md
│   └── responsive-design/     # 响应式（断点 / 容器查询 / 流式 / 双轨）
│       ├── SKILL.md
│       ├── container-queries.md
│       ├── fluid-and-grid.md
│       └── responsive-tables-and-images.md
├── frontend/
│   ├── frontend-adr/         # 前端架构决策记录（ADR）
│   │   ├── SKILL.md
│   │   ├── template.md
│   │   ├── examples.md
│   │   └── reference.md
│   ├── component-encapsulation/  # 组件封装（bulletproof-react + wshobson/agents）
│   │   ├── SKILL.md
│   │   ├── patterns.md
│   │   ├── composition-patterns.md
│   │   ├── tokens-and-theming.md
│   │   └── reference.md
│   └── frontend-layering/    # 分层与数据流（框架无关主干 + 各框架写法对照）
│       ├── SKILL.md
│       ├── framework-mapping.md
│       └── layering-patterns.md
├── backend/
│   ├── README.md             # 与后端 skill 的对称关系、铁律、上游参考
│   ├── backend-layering/     # Handler→Logic→Repo→Model 分层与依赖方向
│   │   └── SKILL.md
│   ├── api-design/           # 接口契约、响应体、错误码、分页、幂等
│   │   └── SKILL.md
│   ├── db-migrations/        # 迁移文件、幂等 SQL、大表变更、回滚
│   │   └── SKILL.md
│   └── reliability/          # 日志、trace、指标/SLO、超时重试、降级
│       └── SKILL.md
├── devops/
│   └── .gitkeep
├── workflow/
│   ├── pstack-LICENSE    # reframe / sharpen 上游 MIT 许可（Lauren Tan）
│   ├── reframe/          # 补齐领域术语与遗漏约束后重写需求
│   │   └── SKILL.md
│   └── sharpen/          # 让任务更深，而不是更大
│       └── SKILL.md
├── product/
│   └── .gitkeep
└── tools/
    └── .gitkeep
```

约定：`<category>/<skill-name>/SKILL.md`。只做一层分类，不要再嵌套。

## ui/ 落地原则（摘要）

- **Demo 示意手感**：颜色、圆角、字体可替换。
- **Skill 约束行为**：状态机、阈值、回弹、忙态、Undo 等尽量保留。
- **项目决定皮肤**：优先当前 UI 组件库与设计规范，禁止把 demo CSS 当品牌规范复制进业务。

详见 [ui/README.md](./ui/README.md)。

## Skill 清单

| 分类 | Skill | 用途 | 何时触发 |
| ------ | ------- | ------ | ---------- |
| `ui/` | [`soft-card-ui`](./ui/soft-card-ui/) | Soft Card / 物流 App 风跨端 UI | 提到 soft-card、物流追踪风、大圆角卡片、tracking UI |
| `ui/` | [`micro-interactions`](./ui/micro-interactions/) | 九个手势微交互组件 | 重叠散开、填充进度、横向手风琴、组件托盘、跟手放大、下拉摘要、甩出删除、共享元素、长按进度环 |
| `ui/` | [`feedback-states`](./ui/feedback-states/) | 操作反馈模式库 | 加载骨架、Toast、乐观更新、空状态、错误重试、按钮忙态、危险确认/滑满确认、页顶 Banner、Undo 倒计时 |
| `ui/` | [`feed-loading`](./ui/feed-loading/) | 信息流 / 商品列表加载（12 模式） | 骨架扫光、预加载接卡、下拉刷新、瀑布流、双列错峰、筛选重载、Tab 保活、失败条、底骨架、粘性分类、回顶、悬停预取 |
| `ui/` | [`data-table-interactions`](./ui/data-table-interactions/) | 表格操作交互 | 行选/连选、批量条、排序筛选 chip、列宽、冻结列、就地编辑、密度、键盘（焦点/滚动分离）、删除 Undo |
| `ui/` | [`accessibility-compliance`](./ui/accessibility-compliance/) | 无障碍（WCAG 2.2 / ARIA / 焦点 / 播报） | 加 ARIA、键盘导航、焦点陷阱与还原、读屏播报、表单错误关联、对比度/触控尺寸、移动端 VoiceOver/TalkBack、a11y 审计 |
| `ui/` | [`responsive-design`](./ui/responsive-design/) | 响应式布局（断点 / 容器查询 / 流式） | 定断点、组件级自适应、`clamp()` 流式字号、`100dvh`、表格双轨（桌面表 + 移动卡片）、窄屏溢出、双滚动条 |
| `frontend/` | [`frontend-adr`](./frontend/frontend-adr/) | 前端架构决策记录（ADR） | 新功能/改老逻辑时的技术选型、核心依赖引入替换、反向决策「不做 X」、架构评审、提到 ADR |
| `frontend/` | [`component-encapsulation`](./frontend/component-encapsulation/) | 组件封装与组合形态（融合 bulletproof-react + wshobson/agents） | 新建/重构组件、props 爆炸、抽共享组件库、封装 Element Plus/antd、自研 Tabs/Dialog、组件库 token 与主题、提到组件封装/compound component/headless/Storybook |
| `frontend/` | [`frontend-layering`](./frontend/frontend-layering/) | 分层与数据流（框架无关主干 + Vue/React/Svelte/Angular 写法对照） | 代码放哪个文件、业务逻辑能不能写在组件文件里、组件里能不能发请求、状态归谁管、依赖方向、组件太胖、composable/hook 边界、store 滥用 |
| `backend/` | [`backend-layering`](./backend/backend-layering/) | Handler→Logic→Repo→Model 分层、依赖矩阵、内存适配器测试 | 新增接口/功能落点、controller 变胖、repo 里写业务、依赖循环、单测要连库 |
| `backend/` | [`api-design`](./backend/api-design/) | 接口契约、统一响应体、错误码、分页、幂等、版本兼容 | 加/改接口、定响应结构、加错误码、设计分页、处理幂等、前后端联调契约 |
| `backend/` | [`db-migrations`](./backend/db-migrations/) | 迁移文件、幂等 SQL、大表变更、回滚、评审清单 | 写 SQL、建表改表、加索引、字段回填、发版合包、回滚预案 |
| `backend/` | [`reliability`](./backend/reliability/) | 日志/trace/指标/SLO、超时重试、熔断降级、优雅关闭 | 加日志监控、接下游、写重试、排查偶发超时与雪崩、定告警 |
| `workflow/` | [`reframe`](./workflow/reframe/) | 教领域专家词汇、借邻近领域类比、重写需求描述 | 知道想要什么但讲不清楚、/reframe、补术语与遗漏约束 |
| `workflow/` | [`sharpen`](./workflow/sharpen/) | 提示词磨刀石：让任务更深而非更大，再改写提示词 | /sharpen、打磨粗糙任务、补专家视角/一手材料/工具/外部验真 |

## 安装到 Cursor

Cursor 会从下列目录加载 skills：

| 范围       | 路径                                     |
| ---------- | ---------------------------------------- |
| 个人全局   | `~/.cursor/skills/<skill-name>/`         |
| 仅当前项目 | `<project>/.cursor/skills/<skill-name>/` |

兼容目录（可选）：`~/.agents/skills/`、`~/.claude/skills/`、`~/.codex/skills/`，以及项目内对应路径。

**不要**装到 `~/.cursor/skills-cursor/`，那是 Cursor 内置技能目录。

安装时链接到**叶子 skill 文件夹**（含 `SKILL.md` 的那一层），分类目录只留在本仓库。

### 方式一：符号链接（推荐，改仓库即生效）

先克隆到固定位置，再为每个 skill 建链接。

**Windows（PowerShell，管理员或已开启开发者模式）：**

```powershell
git clone git@github.com:22wink/skill-sapce.git D:\skill-sapce
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.cursor\skills"

# 示例：安装 soft-card-ui
cmd /c mklink /J "$env:USERPROFILE\.cursor\skills\soft-card-ui" "D:\skill-sapce\ui\soft-card-ui"
```

**macOS / Linux：**

```bash
git clone git@github.com:22wink/skill-sapce.git ~/skill-sapce
mkdir -p ~/.cursor/skills
ln -s ~/skill-sapce/ui/soft-card-ui ~/.cursor/skills/soft-card-ui
```

装完后重启 Cursor，或新开一个 Agent 会话。

### 方式二：复制到个人目录

适合不想用 symlink 的场景（更新后需重新复制）：

```bash
# macOS / Linux
cp -R ui/soft-card-ui ~/.cursor/skills/soft-card-ui
```

```powershell
# Windows
Copy-Item -Recurse ui\soft-card-ui "$env:USERPROFILE\.cursor\skills\soft-card-ui"
```

### 方式三：只给某个项目用

把 skill 文件夹放到该项目的 `.cursor/skills/` 下（可复制或 symlink）。

### 方式四：CLI（若已安装 skills 工具）

```bash
npx skills add 22wink/skill-sapce/ui/soft-card-ui --agent cursor
```

在项目目录内执行 → 项目级；在别处执行 → 通常为个人级。

## 其他工具

| 工具 | 个人目录 | 说明 |
| ------ | ---------- | ------ |
| Cursor | `~/.cursor/skills/` | 见上文 |
| Claude Code | `~/.claude/skills/` | 同样需要每个 skill 一文件夹 + `SKILL.md` |
| Codex | `~/.codex/skills/` | 同上 |
| 通用 agents | `~/.agents/skills/` | Cursor 等也会兼容读取 |

同一套 `SKILL.md` 可 symlink 到多个目录，避免多份拷贝。

## 校验安装

确认路径类似：

```text
~/.cursor/skills/soft-card-ui/SKILL.md
```

在 Cursor Agent 里提到相关场景（例如「用 soft-card-ui 做一版追踪页」），Agent 应能发现并加载该 skill。

## 新增 skill

1. 选对分类目录，创建 `<category>/my-skill/SKILL.md`（含 `name` / `description` frontmatter）
2. 按需补充 `reference.md`、`scripts/` 等；该分类若已有 skill，可删除多余的 `.gitkeep`
3. 在本 README 的「Skill 清单」里加一行
4. 对新机或新环境执行一次安装命令（链接到叶子目录）

## 上游

- Remote: `git@github.com:22wink/skill-sapce.git`
- Branch: `main`
- `workflow/reframe`、`workflow/sharpen`：来自 [cursor/plugins](https://github.com/cursor/plugins) 的 `pstack/skills/`（作者 Lauren Tan / poteto，MIT，见 [`workflow/pstack-LICENSE`](./workflow/pstack-LICENSE)）

## 许可

[MIT](./LICENSE) © 2026 22wink

可自由用于商业项目、修改、再分发；保留版权声明即可。第三方素材（如引用自
`bulletproof-react`、`wshobson/agents` 等上游的约定）遵循其各自许可。
