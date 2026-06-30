# Example: Knowledge Feedback Log

## 1. 基本信息

| 字段 | 内容 |
| --- | --- |
| Feedback ID | `KF-20260621-001` |
| Requirement ID | `REQ-20260621-001` |
| Owner | `Music Agent PM Owner` |
| Updated At | `2026-06-21` |

## 2. Work Output

| 类型 | 标题 | 链接 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| Requirement Brief | CapCut Sound FX AI Playlist Brief | `<url>` | clarify | 当前仍有 P0 待补，尚未生成 PRD |
| Strategy Suggestions | Sound FX AI Playlist Scope Suggestions | `<url>` | pending | 等价值判断确认 |
| Execution Decision | Vibe Coding vs Incremental Build | `<url>` | pending | 等 PRD 可评审后判断 |

## 3. Feedback Signals

| 类型 | 标题 | 链接 | 状态 | 关键结论 |
| --- | --- | --- | --- | --- |
| Review Comments | PRD Review Comments | `<url>` | pending | 等评审后填充 |
| Libra Report | RoW Experiment Report | `<url>` | pending | 等实验结束后填充 |
| Project Review | Launch Retrospective | `<url>` | pending | 等上线后填充 |

## 4. Patch Proposals

| Target Context | 目标位置 | 类型 | 建议更新 | 证据 | Owner | Feedback State |
| --- | --- | --- | --- | --- | --- | --- |
| [One Page] Music Agent | 场景矩阵 / CapCut Sound FX | add | 增加 Sound FX Tab 作为文本模态 AI 歌单应用场景 | Requirement Brief + Review Comments | Music Agent PM Owner | proposal_only |
| Personal Log | Sound FX AI Playlist | add | 增加需求澄清历史、常见 P0 追问和反例 | Requirement Brief | Music Agent PM Owner | proposal_only |
| Review Standard | 数据与实验 | update | 补充 AI 歌单类需求必须说明实验国家、主指标、护栏指标 | Judge Result | Team Lead | needs_owner_confirmation |

## 5. Skill Improvement Backlog

| Skill | 问题 | 优先级 | 建议改法 | 状态 |
| --- | --- | --- | --- | --- |
| music-agent-prd | 容易把 Tab 配置细节写得过粗 | p1 | 在模板中增加“运营配置与更新机制”检查项 | open |
| mcs-prd-review-judge | 对实验 guardrail 的追问可以更固定 | p1 | 增加 AI 歌单实验口径固定检查 | open |
