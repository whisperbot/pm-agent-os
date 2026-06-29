# Review Queue

> 用途：把 Agent Loop 中需要人介入的事项显性化。它可以是一张飞书表格，也可以是每个需求文档里的一个章节。

## Queue Meta

| 字段 | 内容 |
| --- | --- |
| Queue ID | `<team>-review-queue` |
| Owner | `<PM Agent OS Owner>` |
| Updated At | `YYYY-MM-DD HH:mm` |

## Open Items

| Item ID | Requirement ID | Stage | Owner Role | Owner | P级别 | 问题 | 为什么阻断 | 更新到哪里 | 状态 | 截止时间 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RQ-001 | REQ-YYYYMMDD-001 | clarify | pm | `<name>` | p0 | `<question>` | `<reason>` | PRD / 背景 | open | `<date>` |
| RQ-002 | REQ-YYYYMMDD-001 | judge | data | `<name>` | p0 | `<question>` | `<reason>` | PRD / 指标 | open | `<date>` |

## Answered Items

| Item ID | Answer | Answer Source | Confirmed By | Updated Artifact |
| --- | --- | --- | --- | --- |
| `<item-id>` | `<answer>` | `<url / comment>` | `<name>` | `<url / section>` |
