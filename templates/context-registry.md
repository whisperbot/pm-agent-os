# Context Registry / Index

> 用途：登记团队的正式知识源。文档内容由人维护，PM Agent 只读取、引用、检查新鲜度，并在确认后提出更新建议。

## 1. Registry Meta

| 字段 | 内容 |
| --- | --- |
| Registry ID | `<team>-context-registry` |
| Owner | `<PM Agent OS Owner>` |
| Document Adapter | `feishu / markdown / notion / confluence / dingtalk / google-docs` |
| Last Updated | `YYYY-MM-DD` |
| Update Cadence | `weekly / monthly / quarterly / per launch` |

## 2. Always-On Context

| Context ID | 类型 | 名称 | 链接 | Owner | 适用模块 | 过期规则 | 状态 | 读取方式 | 写回策略 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| planning-pack | Planning Pack | `[AI]` 当前 Q OKR / 重点方向 | `<url>` | `<owner>` | all | quarterly | fresh | doc-understanding | proposal_only |
| one-page-xxx | One Page | `[One Page] <Domain Name>` | `<url>` | `<owner>` | `<module>` | owner maintained | fresh | doc-understanding | confirmed_patch |
| prd-template | PRD Template | PRD Template LLM Version | `<url>` | `<owner>` | all | monthly | fresh | doc-understanding | owner_only |
| review-standard | Review Standard | PRD Review Standard | `<url>` | `<owner>` | all | quarterly | fresh | doc-understanding | owner_only |

## 3. On-Demand Context

| Context ID | 类型 | 名称 | 链接 | Owner | 触发条件 | 状态 | 写回策略 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| style-context-owner | Style Context | `<PM>` Style Context | `<url>` | `<owner>` | 需要对齐个人写作风格 | fresh | confirmed_patch |
| data-insights-xxx | Data Insights | `<dashboard / experiment>` | `<url>` | `<owner>` | 需要数据、实验、指标判断 | unknown | read_only |
| personal-log-xxx | Personal Log | `<module>` Personal Log | `<url>` | `<owner>` | 需要历史案例、反例、评审追问、过程记录 | fresh | confirmed_patch |

## 4. Tool / Skill Registry

| 能力 | 当前实现 | 用途 | Owner | 备注 |
| --- | --- | --- | --- | --- |
| Document Understanding | feishu-doc-understanding | 读取和写回飞书富内容 | Platform Owner | 可替换为其他文档适配器 |
| Context Loader | mcs-context-loader | 读取本 Registry 并选择上下文 | PM Agent OS Owner | 不保存动态事实 |
| PRD Writer | music-agent-prd | 生成领域 PRD | Module PM Owner | 当前先覆盖 Music Agent |
| Review Judge | mcs-prd-review-judge | 判断是否可评审 | Team Lead | Maker / Checker 分离 |
| Research | product-research-cross-analysis | 需求/机会调研、竞品横向分析、赛道与方案对比 | PM Agent OS Owner | Explore 阶段按需调用 |
| Knowledge Distiller | pm-knowledge-distiller | 蒸馏知识与风格 | PM Agent OS Owner | 输出 patch proposal |
| One Page Maintainer | one-page-maintainer | 局部写回知识文档 | PM Agent OS Owner | 写前确认，写后回读 |

## 5. Health Check

| 检查项 | 结果 | 说明 |
| --- | --- | --- |
| 是否有 Owner | `<yes/no>` |  |
| 是否有过期规则 | `<yes/no>` |  |
| 是否有 Review Standard | `<yes/no>` |  |
| 是否有至少一个 `[One Page] Domain Name` | `<yes/no>` |  |
| 是否有写回策略 | `<yes/no>` |  |
