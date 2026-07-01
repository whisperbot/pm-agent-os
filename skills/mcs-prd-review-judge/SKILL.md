---
name: mcs-prd-review-judge
description: "Use when a PM, Teamleader, reviewer, or MCS PM Agent needs to judge whether a PRD, requirement brief, Feishu document, or generated product spec is ready for formal MCS review. Loads MCS Context Index, Planning Pack, PRD Review Standard, module One Pages, and template context; outputs a reviewability verdict, value/OKR alignment, P0 blockers, owner-routed questions, and next actions."
---

# MCS PRD Review Judge

## 在 PM Agent OS 中的定位

本 Skill 是 `Judge` 工作模式下的 **质量门禁 / Checker**。它不负责写 PRD，也不负责改写 PRD；它负责判断当前产物是否可以进入正式评审，并把阻塞项路由到 Review Queue。

它的输出要同时服务三件事：

1. PM 知道 PRD 是否可评审；
2. Workflow State 知道下一步进入 `human_review / create / blocked`；
3. Review Queue 知道谁需要补充哪些 P0/P1 信息。

## 核心功能 // Core Functions

| 功能 | 说明 | 产物 |
| --- | --- | --- |
| 可评审性裁决 | 判断 PRD / 需求 brief / Agent 产物当前是否能进入正式评审 | Reviewability Verdict |
| 价值判断 | 结合 Planning Pack、OKR、老板关注重点判断需求价值和优先方向 | Value / OKR Judgment |
| P0 阻断识别 | 找出会阻断 RD/DS/OP/QA/Legal 评审的信息缺口 | P0 Blockers |
| 人工路由 | 把缺口按 Owner Role 分配给 PM、TL、业务方、RD、DS、OP、Legal 等 | Review Queue Items |
| 证据审计 | 检查正文、表格、图片、comments、实验/数据证据是否足够支撑结论 | Evidence Map / Extraction Gaps |
| 工作流推进 | 给外层 Agent 输出下一阶段、当前 Owner 和是否继续迭代 | Workflow State Update |

一句话：这个 Skill 是独立 Checker，负责判断“能不能评审、差什么、谁补”，不负责替 PM 把 PRD 写完整。

## 独立使用契约

| 项 | 说明 |
| --- | --- |
| 独立触发 | 用户给一份 PRD / 需求 brief / 飞书文档，并问“能评审了吗、还缺什么、帮我 review” |
| 最小输入 | PRD 文本或 Doc Understanding Pack；如果缺少 Planning / Review Standard / One Page，需要先标记缺失而不是脑补 |
| 核心产出 | `Reviewability Verdict`、价值/OKR 判断、P0/P1 阻断项、Owner-routed Review Queue、下一步动作 |
| 差异化价值 | 作为 Maker 之外的 Checker，专门把“看起来完整”拆成“是否真的可评审” |
| 不依赖项 | 不要求由 `music-agent-prd` 生成；任何产品文档都可以被独立审查 |
| 边界 | 不替 PM 重写全文、不编造指标或 Owner、不把建议直接写回知识库 |

## 中文说明

这个 Skill 用于判断 MCS 产品需求是否可以进入正式评审。它是 Teamleader 维护的团队治理 Skill，代表团队对“什么需求值得做、什么 PRD 能评审”的共识。

它不是 PRD Writer，也不是润色工具。它不会把不完整文档改写成完整 PRD，而是判断状态、指出阻断项，并生成最少追问。

### Feishu 文档事实源规则

- 飞书 One Page / LLM-readable 文档是动态知识的事实源。
- Skill、references、历史对话、memory、本地样例和生成结果都不能覆盖飞书文档。
- 运行时涉及 OKR、Owner、领域边界、评审标准、模板、历史日志、指标、名词和治理结论时，必须读取最新飞书文档。
- 读取任何飞书 URL / wiki / docx / sheet / 白板时，优先调用 `feishu-doc-understanding`，不要用纯文本抓取替代富内容理解。
- 文档标题和章节可能变化，加载时以 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 如果飞书文档与 Skill 内说明或历史上下文冲突，以飞书文档为准，并在输出中标记冲突。
- 本 Skill 只判断可评审性，不默认写回知识库；如发现评审标准或领域知识需要更新，应输出建议并交给 `one-page-maintainer` 处理。

### 固定依赖

运行前应先通过 `mcs-context-loader` 读取：

- MCS Context Index: https://www.feishu.cn/docx/Gwtodr1zLoDJwjx8f18mCCzYyxg
- MCS Planning Pack: https://www.feishu.cn/docx/FzoydIJMao9Z10xmVaCmRlV1yRQ
- MCS PRD Review Standard: https://www.feishu.cn/docx/I7X7dPuKhoabmLxqZezm77VzyBc
- PRD Template LLM Version: https://www.feishu.cn/docx/Lu1sd7nDqoKpQ3xVm0QmijsLyDb

如果需求属于特定领域，应额外加载对应模块 One Page；Personal Log 仅在需要历史案例、反例或复盘线索时按需读取。

### 适用场景

- “这份 PRD 能评审了吗？”
- “帮我 review 这个需求文档”
- “判断这个需求还缺什么”
- “这个 Agent 生成的 PRD 是否合格”
- “帮我准备评审前的 P0 缺口”
- “结合 OKR 和老板关注重点判断价值”

如果输入是飞书富内容文档，先使用 `feishu-doc-understanding` 生成 `Doc Understanding Pack`。

### 核心原则

- 先给结论，再给缺口；
- 先判断 P0，再看 P1/P2；
- 价值判断必须结合 Planning Pack；
- 评审标准必须结合 MCS PRD Review Standard；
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
| 治理 | 版权、地区、AIGC、安全、隐私、容灾是否明确 |
| XFN | PM、RD、DS、OP、QA、Legal Owner 是否明确 |
| 上线 | 灰度、实验、监控、回滚、培训、发版节奏是否明确 |

### 输出格式

```markdown
# MCS PRD Review Judge

## 1. 评审状态

## 2. 价值与 OKR 判断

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

### PM Agent OS 附加输出

除原有评审结果外，必须追加：

```markdown
## Review Queue Items

| Item ID | Owner Role | Owner | P级别 | 问题 | 为什么阻断 | 更新到哪里 |
| --- | --- | --- | --- | --- | --- | --- |

## Workflow State Update

| 字段 | 内容 |
| --- | --- |
| Stage | `judge / human_review / create / blocked` |
| Status | `ready / waiting_for_human / blocked` |
| Agent Loop Verdict | `pass / iterate / blocked` |
| Current Owner | `<owner>` |
| Next Action | `<next action>` |
```

判断规则：

- 可正式评审 → `VERDICT = pass`，下一步进入 `human_review`；
- 可做 P0 缺口对齐 → `VERDICT = iterate`，把 P0 写入 Review Queue；
- 只能作为方向草案 → `VERDICT = iterate`，下一步回到 `clarify / explore / create`；
- 需要回到需求澄清或超出权限 → `VERDICT = blocked`，明确 Owner 和阻塞原因。

### 禁止事项

- 不要因为文档长就判断可评审；
- 不要把格式完整当成信息完整；
- 不要把所有缺口都升级为 P0；
- 不要编造指标、Owner、合规、实验或上线结论；
- 不要忽略飞书图片、表格、Sheet、画板和 comments；
- 不要直接重写 PRD，除非用户明确要求。

## English

This skill judges whether an MCS product requirement is ready for formal review. It is a governance skill maintained by Teamleader and represents the team's standard for value, OKR alignment, and review readiness.

Feishu One Pages and LLM-readable docs are the source of truth for dynamic knowledge. Skills, local references, examples, memory, and generated outputs must not override them. Titles and sections may change; load by URL or Context Index. If Feishu document content conflicts with this skill or prior context, use the document and flag the conflict.

Before running, load MCS Context Index, MCS Planning Pack, MCS PRD Review Standard, and PRD Template. Load module One Pages when the requirement belongs to a specific domain.

Lead with the verdict, then value/OKR judgment, P0 blockers, P1 risks, minimum questions, XFN owner routing, evidence mapping, and next steps. Do not rewrite the PRD unless explicitly asked.
