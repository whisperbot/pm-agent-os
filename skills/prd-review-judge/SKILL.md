---
name: prd-review-judge
description: "Use when a PM, team lead, reviewer, or PM Agent needs to judge whether a PRD, requirement brief, rich document, or generated product spec is ready for formal review. Loads Context Index, Planning Pack, PRD Review Standard, module One Pages, and template context; outputs a reviewability verdict, value alignment, P0 blockers, owner-routed questions, and next actions."
---

# PRD Review Judge

## 中文说明

这个 Skill 用于判断产品需求是否可以进入正式评审。它是团队治理 Skill，代表团队对“什么需求值得做、什么 PRD 能评审”的共识。

它不是 PRD Writer，也不是润色工具。它不会把不完整文档改写成完整 PRD，而是判断状态、指出阻断项，并生成最少追问。

### 文档事实源规则

- One Page / LLM-readable 文档是动态知识的事实源。
- Skill、references、历史对话、memory、本地样例和生成结果都不能覆盖源文档。
- 运行时涉及 OKR、Owner、领域边界、评审标准、模板、case、指标、名词和治理结论时，必须读取最新源文档。
- 文档标题和章节可能变化，加载时以 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 如果源文档与 Skill 内说明或历史上下文冲突，以源文档为准，并在输出中标记冲突。
- 本 Skill 只判断可评审性，不默认写回知识库；如发现评审标准或领域知识需要更新，应输出建议并交给 `one-page-maintainer` 处理。

### 固定依赖

运行前应先通过 `pm-context-loader` 读取：

- Context Index: `<TEAM_CONTEXT_INDEX_URL>`
- Planning Pack: `<PLANNING_PACK_URL>`
- PRD Review Standard: `<PRD_REVIEW_STANDARD_URL>`
- PRD Template: `<PRD_TEMPLATE_URL>`

如果需求属于特定领域，应额外加载对应模块 One Page 和 Casebook。

### 适用场景

- “这份 PRD 能评审了吗？”
- “帮我 review 这个需求文档”
- “判断这个需求还缺什么”
- “这个 Agent 生成的 PRD 是否合格”
- “帮我准备评审前的 P0 缺口”
- “结合 OKR 和业务重点判断价值”

如果输入是富内容文档，先使用 `rich-doc-understanding` 生成 `Doc Understanding Pack`。

### 核心原则

- 先给结论，再给缺口；
- 先判断 P0，再看 P1/P2；
- 价值判断必须结合 Planning Pack；
- 评审标准必须结合 PRD Review Standard；
- 如果 Planning Pack 或 Review Standard 过期，必须提示；
- 缺事实时追问，不要脑补；
- 默认最多提出 5-7 个 P0 问题；
- 每个问题必须有 Owner、阻断原因和 PRD 更新位置。

### 评审状态

| 状态 | 定义 |
| --- | --- |
| 可正式评审 | P0 信息完整，P1 风险不阻断评审，XFN 能进入讨论 |
| 可做 P0 缺口对齐 | 方向成立，但范围、数据、评测、治理、Owner 等存在关键缺口 |
| 只能作为方向草案 | 价值、场景或方案不稳定，无法让 RD/DS/OP/QA/Legal 评审 |
| 需要回到需求澄清 | 用户、问题、目标或场景至少一个无法判断 |

### 通用判断维度

| 维度 | 关键问题 |
| --- | --- |
| 问题 | 当前问题、用户痛点或业务损失是否清晰 |
| 用户 / 场景 | 用户角色、用户故事、当前链路和目标链路是否清晰 |
| 范围 | 一期做什么、不做什么、后续方向是否明确 |
| 价值 | 用户价值、业务价值、效率价值、OKR / 战略对齐是否成立 |
| 数据 | 基线、主指标、过程指标、护栏和口径是否明确 |
| 方案 | 输入、处理、输出、配置、异常、回滚是否可评审 |
| 评测 | 离线评测、在线实验、业务 review、badcase 是否闭环 |
| 治理 | 合规、安全、隐私、容灾是否明确 |
| XFN | PM、RD、DS、OP、QA、Legal Owner 是否明确 |
| 上线 | 灰度、实验、监控、回滚、培训、发版节奏是否明确 |

### 输出格式

```markdown
# PRD Review Judge

## 1. 评审状态

## 2. 价值与目标判断

## 3. P0 阻断项

| 阻断项 | 影响 | 当前证据 | Owner | 需要补齐什么 |
| --- | --- | --- | --- | --- |

## 4. P1 风险项

## 5. 最少追问

| 问题 | Owner | 为什么阻断 | 回答后更新到 PRD 哪一部分 |
| --- | --- | --- | --- |

## 6. XFN Owner 路由

## 7. 证据映射

## 8. 下一步动作
```

### 禁止事项

- 不要因为文档长就判断可评审；
- 不要把格式完整当成信息完整；
- 不要把所有缺口都升级为 P0；
- 不要编造指标、Owner、合规、实验或上线结论；
- 不要忽略富文档里的图片、表格、Sheet 和画板；
- 不要直接重写 PRD，除非用户明确要求。

## English

This skill judges whether a product requirement is ready for formal review. It is a governance skill that represents a team's standard for value alignment and review readiness.

One Pages and LLM-readable docs are the source of truth for dynamic knowledge. Skills, local references, examples, memory, and generated outputs must not override them. Titles and sections may change; load by URL or Context Index. If source document content conflicts with this skill or prior context, use the document and flag the conflict.

Before running, load Context Index, Planning Pack, PRD Review Standard, and PRD Template. Load module One Pages when the requirement belongs to a specific domain.

Lead with the verdict, then value judgment, P0 blockers, P1 risks, minimum questions, XFN owner routing, evidence mapping, and next steps. Do not rewrite the PRD unless explicitly asked.
