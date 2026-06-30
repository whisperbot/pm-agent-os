# Knowledge Feedback Log

> 用途：记录一次需求结束后，哪些产物和反馈信号需要沉淀成团队知识。

## 1. 基本信息

| 字段 | 内容 |
| --- | --- |
| Feedback ID | `KF-YYYYMMDD-001` |
| Requirement ID | `REQ-YYYYMMDD-001` |
| Owner | `<PM Owner>` |
| Updated At | `YYYY-MM-DD` |

## 2. Work Output

| 类型 | 标题 | 链接 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| Requirement Brief / PRD v1.0 | `<title>` | `<url>` | clarify/reviewed | P0 未补齐时只登记 Requirement Brief，不包装成 PRD |
| Strategy Suggestions | `<title>` | `<url>` | accepted/rejected |  |
| Execution Decision | `<title>` | `<url>` | decided |  |

## 3. Feedback Signals

| 类型 | 标题 | 链接 | 状态 | 关键结论 |
| --- | --- | --- | --- | --- |
| Libra Report | `<title>` | `<url>` | available | `<summary>` |
| Review Comments | `<title>` | `<url>` | available | `<summary>` |
| Project Review | `<title>` | `<url>` | available | `<summary>` |

## 4. Patch Proposals

| Target Context | 目标位置 | 类型 | 建议更新 | 证据 | Owner | Feedback State |
| --- | --- | --- | --- | --- | --- | --- |
| One Page | `<section>` | add/update/deprecate | `<proposal>` | `<evidence>` | `<owner>` | proposal_only |
| Personal Log | `<section>` | add/update/deprecate | `<proposal>` | `<evidence>` | `<owner>` | proposal_only |
| Review Standard | `<section>` | update | `<proposal>` | `<evidence>` | `<owner>` | needs_owner_confirmation |

> 默认 `proposal_only`，不写回正式知识库。只有 Owner 明确确认目标文档、目标章节、变更内容、证据和影响范围后，才进入 `writeback_confirmed` 并交给 `one-page-maintainer`。

## 5. Skill Improvement Backlog

| Skill | 问题 | 优先级 | 建议改法 | 状态 |
| --- | --- | --- | --- | --- |
| music-agent-prd | `<issue>` | p1 | `<suggestion>` | open |
| mcs-prd-review-judge | `<issue>` | p1 | `<suggestion>` | open |
