# Requirement Workflow State

> 用途：记录一个需求从 Intake 到 Knowledge Feedback 的状态。可以作为飞书文档、表格或 JSON 数据库的一行。

## 1. 基本信息

| 字段 | 内容 |
| --- | --- |
| Requirement ID | `REQ-YYYYMMDD-001` |
| Title | `<需求标题>` |
| Requester | `<提出人>` |
| Current Owner | `<当前责任人>` |
| Module | `<模块>` |
| Scenario | `<场景>` |
| Source Channel | `<bot / feishu / cli / agentbuddy / web>` |
| Source Link | `<source-url>` |
| Stage | `intake / context_loading / clarify / explore / create / judge / human_review / execution_decision / knowledge_feedback / done / blocked` |
| Status | `running / waiting_for_human / ready / done / blocked` |
| Updated At | `YYYY-MM-DD HH:mm` |

## 2. Agent Loop

| 字段 | 内容 |
| --- | --- |
| Iteration | `0 / 1 / 2 / 3` |
| Max Iterations | `3` |
| Verdict | `not_run / pass / iterate / blocked` |
| Last Reason | `<为什么进入当前状态>` |

## 3. Loaded Context

| Context ID | 名称 | 链接 | 加载时间 | 状态 | 为什么加载 |
| --- | --- | --- | --- | --- | --- |
| `<context-id>` | `<name>` | `<url>` | `<time>` | `fresh/stale/unknown` | `<reason>` |

## 4. Skill Runs

| Skill | 用途 | 状态 | 输入 | 输出 |
| --- | --- | --- | --- | --- |
| mcs-context-loader | 选择上下文 | done | Source brief | Context Loading Plan |
| feishu-doc-understanding | 读取飞书文档 | done | Feishu URL | Doc Understanding Pack |
| music-agent-prd | 执行 Clarify Gate / 生成 PRD | running | Context Pack | Requirement Brief / PRD Draft |
| mcs-prd-review-judge | 判断可评审性 | not_started | PRD Draft | Review Package |

## 5. Outputs

| 类型 | 标题 | 链接 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| requirement_brief | Requirement Brief | `<url>` | ready |  |
| prd | PRD v1.0 | `<url>` | blocked_until_clarify_gate_passes | P0 信息不足时不得创建 |
| review_package | Review Package | `<url>` | pending |  |
| execution_decision | Execution Decision | `<url>` | pending |  |
| patch_proposal | One Page Patch | `<url>` | pending |  |

## 6. Open Review Queue Items

| Queue Item ID | Owner | P级别 | 问题 | 状态 |
| --- | --- | --- | --- | --- |
| `<item-id>` | `<owner>` | `p0/p1/p2` | `<question>` | open |

## 7. Audit Log

| Time | Actor | Event | Details |
| --- | --- | --- | --- |
| `<time>` | `<agent/user>` | `<event>` | `<details>` |
