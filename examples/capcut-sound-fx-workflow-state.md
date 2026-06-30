# Example: CapCut Sound FX AI Playlist Workflow State

> 示例用途：展示一个需求如何在 PM Agent OS 中被状态化。真实运行时，字段应由 Agent Loop 持续更新。

## 1. 基本信息

| 字段 | 内容 |
| --- | --- |
| Requirement ID | `REQ-20260621-001` |
| Title | `CapCut Sound FX Tab 接入 AI 歌单能力` |
| Requester | `业务方 / PM` |
| Current Owner | `Music Agent PM Owner` |
| Module | `Music Agent` |
| Scenario | `CapCut AI 歌单 - Sound FX Tab` |
| Source Channel | `Feishu / Bot` |
| Source Link | `<业务需求文档链接>` |
| Stage | `clarify` |
| Status | `waiting_for_human` |
| Updated At | `2026-06-21 16:00` |

## 2. Agent Loop

| 字段 | 内容 |
| --- | --- |
| Iteration | `1` |
| Max Iterations | `3` |
| Verdict | `iterate` |
| Last Reason | `用户故事截图、实验 guardrail、评测阈值仍需 Owner 确认` |

## 3. Loaded Context

| Context ID | 名称 | 链接 | 加载时间 | 状态 | 为什么加载 |
| --- | --- | --- | --- | --- | --- |
| mcs-context-index | Context Index | https://www.feishu.cn/docx/Gwtodr1zLoDJwjx8f18mCCzYyxg | 2026-06-21 | fresh | 路由知识源 |
| mcs-planning-pack | Planning Pack | https://www.feishu.cn/docx/FzoydIJMao9Z10xmVaCmRlV1yRQ | 2026-06-21 | unknown | 价值和优先级判断 |
| music-agent-one-page | [One Page] Music Agent | https://www.feishu.cn/docx/GtW4dfeVUoyUakxLtmemHZqYyVd | 2026-06-21 | fresh | 领域定义、边界、评测 |
| music-agent-personal-log | Music Agent Personal Log | https://www.feishu.cn/docx/Kotzd2FkOo5O06x6juDmfhMqyaf | 2026-06-21 | fresh | 历史 PRD、反例、复盘线索 |
| mcs-prd-template | PRD Template | https://www.feishu.cn/docx/Lu1sd7nDqoKpQ3xVm0QmijsLyDb | 2026-06-21 | fresh | 生成 PRD 结构 |

## 4. Skill Runs

| Skill | 用途 | 状态 | 输入 | 输出 |
| --- | --- | --- | --- | --- |
| mcs-context-loader | 选择上下文 | done | 业务需求 + Context Index | Context Loading Plan |
| feishu-doc-understanding | 读取业务需求文档 | done | 飞书 URL | Doc Understanding Pack |
| music-agent-prd | 执行 Clarify Gate | done | Context Pack | Requirement Brief + P0 Questions |
| mcs-prd-review-judge | 判断可评审性 | skipped | 无 PRD Draft | 等 Clarify Gate 通过后执行 |

## 5. Outputs

| 类型 | 标题 | 链接 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| requirement_brief | Sound FX AI Playlist Brief | `<url>` | ready | 已结构化业务诉求 |
| prd | CapCut Sound FX AI Playlist PRD | `<url>` | blocked_until_clarify_gate_passes | P0 信息不足时不得创建 |
| review_package | PRD Reviewability Judge Result | `<url>` | blocked_until_prd_exists | 等 PRD 生成后执行 |
| execution_decision | Execution Decision | `<url>` | pending | 等 PRD 可评审后判断 |
| patch_proposal | [One Page] Music Agent Patch | `<url>` | pending | 评审或实验后再生成 |

## 6. Open Review Queue Items

| Queue Item ID | Owner | P级别 | 问题 | 状态 |
| --- | --- | --- | --- | --- |
| RQ-20260621-001 | PM Owner | p0 | 补当前 Sound FX 入口 UI 截图和用户链路 | open |
| RQ-20260621-002 | Data Owner | p0 | 明确 RoW 实验日期、主指标、护栏指标和导出渗透口径 | open |
| RQ-20260621-003 | OP Owner | p1 | 明确 Tab 标签描述由谁产出、是否需要发布前 review | open |

## 7. Audit Log

| Time | Actor | Event | Details |
| --- | --- | --- | --- |
| 2026-06-21 15:20 | pm-agent | context_loaded | 加载 Context Index、Planning、One Page、Template、Personal Log |
| 2026-06-21 15:40 | music-agent-prd | clarify_gate_iterate | 输出 Requirement Brief 和 3 个待补 P0/P1 |
| 2026-06-21 15:50 | pm-agent | review_queue_created | 等 Owner 补充后再进入 PRD 写作 |
