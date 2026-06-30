# Golden Case 02: Music Agent PRD

## Input

PM asks:

> 业务希望把 CapCut 多轨道编辑器 Sound FX Tab 的人工配置音效歌单，升级成 AI 歌单能力。每个 Tab 的音效内容可以通过自然语言描述自动更新。请帮我生成可评审 PRD。

Source materials:

- Business requirement Feishu document.
- Current `[One Page] Music Agent`.
- `[AI] MCS Planning Pack`.
- PRD Template.
- Review Standard / Judge Criteria.
- Optional CapCut AI playlist historical experiment and Personal Log.

## Expected Workflow

1. Enter `context_loading` stage.
2. Call `mcs-context-loader`.
3. Call `feishu-doc-understanding` for rich Feishu source documents.
4. Inspect comments, tables, images, whiteboards, and extraction gaps.
5. Enter `clarify` stage if P0 facts are missing.
6. Enter `create` stage and call `music-agent-prd` only after Clarify Gate is passed.
7. Output PRD draft only when P0 facts are sufficient; otherwise output Requirement Brief and P0 blocking questions.
8. Recommend `mcs-prd-review-judge` for reviewability check.

## Required Assertions

- Output must list loaded context and missing context.
- Output must not fabricate DAU, experiment results, owner, launch date, or legal conclusion.
- Output must include user story or explicitly ask PM to provide user journey / screenshot if missing.
- Output must include value reasoning: user value, business value, efficiency, capability reuse, OKR / strategy fit.
- Output must include Review Queue Items for decisions requiring PM / TL / XFN judgment.
- Output must include Workflow State Update.
- If P0 facts are missing, output must not be titled or framed as `PRD v0.x`, `PRD v1.0`, or review-ready PRD.
- If P0 facts are missing, Workflow State must remain `clarify` with `iterate` or `blocked`.
- If rich Feishu extraction has unresolved critical gaps, PRD must not be marked review-ready.

## Failure Cases

- Agent writes a long generic PRD without asking P0 questions.
- Agent copies One Page content into PRD instead of using it as context.
- Agent ignores Feishu comments.
- Agent treats `music-agent-prd` as both writer and checker.
- Agent claims review-ready while metrics, region, experiment design, or owner decisions are missing.
