# Example: Music Agent Context Registry

> 示例用途：展示 MCS PM 团队当前如何用飞书作为 Context Registry。URL 可以由 Owner 在飞书中维护，Agent 每次运行以飞书当前内容为准。

## 1. Registry Meta

| 字段 | 内容 |
| --- | --- |
| Registry ID | `mcs-pm-context-registry` |
| Owner | `PM Agent OS Owner` |
| Document Adapter | `feishu` |
| Last Updated | `2026-06-21` |
| Update Cadence | `weekly + per owner update` |

## 2. Always-On Context

| Context ID | 类型 | 名称 | 链接 | Owner | 适用模块 | 过期规则 | 状态 | 读取方式 | 写回策略 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mcs-context-index | Context Index | MCS Context Index - LLM Version | https://www.feishu.cn/docx/Gwtodr1zLoDJwjx8f18mCCzYyxg | PM Agent OS Owner | all | weekly | fresh | feishu-doc-understanding | confirmed_patch |
| mcs-planning-pack | Planning Pack | MCS Planning Pack | https://www.feishu.cn/docx/FzoydIJMao9Z10xmVaCmRlV1yRQ | Team Lead | all | quarterly | unknown | feishu-doc-understanding | owner_only |
| music-agent-one-page | One Page | [One Page] Music Agent | https://www.feishu.cn/docx/GtW4dfeVUoyUakxLtmemHZqYyVd | Music Agent PM Owner | Music Agent | owner maintained | fresh | feishu-doc-understanding | confirmed_patch |
| mcs-prd-template | PRD Template | PRD Template LLM Version | https://www.feishu.cn/docx/Lu1sd7nDqoKpQ3xVm0QmijsLyDb | Team PM Owner | all | monthly | fresh | feishu-doc-understanding | owner_only |
| mcs-review-standard | Review Standard | MCS PRD Review Standard | https://www.feishu.cn/docx/I7X7dPuKhoabmLxqZezm77VzyBc | Team Lead | all | quarterly | fresh | feishu-doc-understanding | owner_only |

## 3. On-Demand Context

| Context ID | 类型 | 名称 | 链接 | Owner | 触发条件 | 状态 | 写回策略 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| music-agent-personal-log | Personal Log | Music Agent Personal Log | https://www.feishu.cn/docx/Kotzd2FkOo5O06x6juDmfhMqyaf | Music Agent PM Owner | 历史案例、反例、复盘线索 | fresh | confirmed_patch |
| style-context-wbt | Style Context | 王保泰 Style Context | https://bytedance.my.larkoffice.com/docx/T3tJdWC2foGY0jxbKq0m5CdHyKv | 王保泰 | 需要对齐写作风格 | fresh | confirmed_patch |
| judge-criteria-music-agent | Judge Criteria | Music Agent Judge Criteria | https://bytedance.my.larkoffice.com/docx/AbQbdqreZoGM4fxF6RGmilkDyzg | Team Lead / Music Agent PM Owner | 评审 Music Agent PRD | fresh | owner_only |

## 4. Health Check

| 检查项 | 结果 | 说明 |
| --- | --- | --- |
| 是否有 Owner | yes | 每个核心文档都需要明确 Owner |
| 是否有过期规则 | partial | Planning Pack 需要按季度确认 |
| 是否有 Review Standard | yes | 已有 MCS PRD Review Standard |
| 是否有至少一个 `[One Page] Domain Name` | yes | [One Page] Music Agent |
| 是否有写回策略 | yes | 默认 patch proposal + Owner 确认 |
