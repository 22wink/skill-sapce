# ADR 双读示例

## 示例 1：构建迁移（Webpack → Rspack）

```markdown
---
id: ADR-0007
title: 主项目构建从 Webpack 5 迁 Rspack 1.x
status: Accepted
date: 2025-03-12
deciders: [alice, bob]
tags: [build, tooling, dx]
decision: "主项目增量迁 Rspack 1.x：兼容 Webpack 配置且冷构/HMR 数量级提速"
supersedes: []
related: []
retroactive: false
---

# ADR-0007：主项目构建从 Webpack 5 迁 Rspack 1.x

## Decision

**采用 Rspack 1.x 增量迁移主项目。** 性能目标可达且与现有 webpack.config 兼容成本可控。

- 冷构/HMR 社区案例约 10x；目标冷构 < 30s、HMR < 1s
- 保留 loader/plugin 心智，迁移面小于 Vite
- 可继续使用部分 Webpack 生态分析工具

## Agent Contract

**MUST**

1. 新构建入口与 CI 脚本以 Rspack 配置为准，并保留 perf-baseline 采集
2. 迁移期改动按模块增量合入，禁止一次性删光 Webpack 配置后无回滚点
3. 自研 loader 不兼容时先登记再重写，合入需附兼容说明

**MUST NOT**

1. 禁止在主项目新增「仅 Webpack 5 可运行」的构建插件依赖
2. 禁止绕过 baseline 把明显回退的配置当默认合入
3. 禁止把 Vite 全量迁移当作本 ADR 范围内的默认路径

## Context

- 主项目 200+ entry：冷构 158s，HMR ~8.3s，DX 阻塞 RSC 实验
- Vite 仅中后台试点；主项目深度依赖 Webpack 插件生态
- Rspack 1.0 稳定，宣称 Webpack 配置高兼容

## Consequences

| 类型 | 条目 |
| --- | --- |
| 好处 | 冷构/HMR 与 CI 时长下降 |
| 好处 | 仍可贴合现有 Webpack 知识 |
| 代价 | 1–2 迭代兼容 patch（自研 X loader 需重写） |
| 代价 | 部分报错信息弱于 Webpack；约 1 周学习成本 |
| 治理 | 每周读 perf-baseline；一季内清 Webpack 4 残留 |

## Alternatives

| 方案 | 否决理由 |
| --- | --- |
| 保留 Webpack 5 | 不解决性能痛点 |
| 迁 Vite | 插件不兼容，迁移成本远高于 Rspack |
| Turbopack | 时机未到，与 Next 绑定深 |

## References

- Rspack 迁移指南：https://rspack.dev/guide/migration
- 打分：Rspack 4.30 > Webpack5 4.00 > Vite 3.65
```

---

## 示例 2：状态管理并存（Zustand）

```markdown
---
id: ADR-0012
title: 新业务模块状态管理采用 Zustand
status: Accepted
date: 2025-04-08
deciders: [carol, david]
tags: [state, react]
decision: "新模块用 Zustand 4.x，老业务保留 RTK，短期两套并存"
supersedes: []
related: []
retroactive: false
---

# ADR-0012：新业务模块状态管理采用 Zustand

## Decision

**新业务用 Zustand 4.x；老业务保留 RTK，两套并存。** API 极简、体积小，匹配 6 周交付。

- 新人约 1 小时上手；团队半数已有经验
- 无 Provider 嵌套；~1KB

## Agent Contract

**MUST**

1. 「客户管理」及本 ADR 覆盖的新模块 store 只用 Zustand 4.x
2. 跨模块共享数据经 API 或约定 context 透出，不直接交叉 import 对方 store 实现细节
3. 新文件路径/命名遵循项目现有 store 约定并在模块 README 标明「Zustand」

**MUST NOT**

1. 禁止在新模块再引入 RTK/Redux 样板「图省事对齐老代码」
2. 禁止在未另开 ADR 前把老业务批量改写成 Zustand
3. 禁止用 Jotai/Recoil 作为新模块默认方案

## Context

- 老业务 RTK 样板重，新人 2–3 天上手
- 「客户管理」中等复杂度，约 30+ store，周期 6 周

## Consequences

| 类型 | 条目 |
| --- | --- |
| 好处 | 新模块开发提速约 30%（POC） |
| 好处 | 体积/DX 优于继续堆 RTK |
| 代价 | 两套状态库并存，心智与跨模块共享变难 |
| 代价 | DevTools 弱于 RTK；老业务短期不迁 |
| 治理 | 半年后评估迁老业务 ROI；固化跨模块数据规范 |

## Alternatives

| 方案 | 否决理由 |
| --- | --- |
| 继续 RTK | onboarding 慢，拖交付 |
| Jotai | 团队偏好 store-based，非原子模型 |
| Recoil | 上游投入下降 |

## References

- POC 对比：[link]
```

---

## 示例 3：反向决策（暂缓 RSC）

```markdown
---
id: ADR-0021
title: 未来 6 个月暂缓引入 RSC
status: Accepted
date: 2025-05-20
deciders: [eve, frank, grace]
tags: [react, architecture, reverse-decision]
decision: "6 个月内不上 RSC，维持 Vite + SPA + React Query；到期重评"
supersedes: []
related: []
retroactive: false
---

# ADR-0021：未来 6 个月暂缓引入 RSC

## Decision

**6 个月内不引入 RSC**，保持 Vite + SPA + React Query。**到期必须重评本 ADR。**

- 后台无 SEO；现首屏约 1.4s 已可接受
- Server/Client 边界团队心智未稳，全量迁风险高于收益

## Agent Contract

**MUST**

1. 主产品新页面默认 SPA + 现有数据获取方案（React Query）
2. RSC 仅允许在已批准的 toC 营销试点仓库/目录试验，并文档标明试点
3. 到期日前提交重评材料或显式 Supersede/续期 ADR

**MUST NOT**

1. 禁止将主产品路由迁到依赖 RSC 的 App Router 架构
2. 禁止以「局部试一下」为由把 Server Component 默认模式带进主包
3. 禁止删除本 ADR 而不走 Supersede

## Context

- 评估 Next App Router + RSC 已约半年
- 80% 登录态后台；现架构满足首屏目标

## Consequences

| 类型 | 条目 |
| --- | --- |
| 好处 | 避免大改回归；稳住迭代节奏 |
| 代价 | 短期拿不到 RSC bundle 收益；未来迁徙或更贵 |
| 代价 | 招聘叙事上「不够新」 |
| 治理 | 小项目试点；跟踪 React 演进；6 个月重走 ADR |

## Alternatives

| 方案 | 否决理由 |
| --- | --- |
| 立即全量 RSC | 风险高，心智不足 |
| 部分页面 RSC + 部分 SPA | 组合最复杂，运维成本高 |

## References

- https://react.dev/
```
