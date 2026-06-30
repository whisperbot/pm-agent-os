---
name: one-page-maintainer
description: "Use when a PM Agent or knowledge owner needs to create a new LLM-readable One Page from a confirmed draft, or prepare, confirm, and apply incremental updates to existing One Pages and knowledge docs from PRDs, review notes, experiments, retrospectives, or owner updates. Maintains `[AI]` Planning Packs, `[One Page]` docs, Personal Logs, Review Standards, and Context Indexes while preserving human edits; modifications to human-edited content require diff, rationale, evidence, impact scope, and confirmation."
---

# One Page Maintainer

## 在 PM Agent OS 中的定位

本 Skill 是 Knowledge Feedback 的 **写回执行器**。它不负责判断一个结论是否应该沉淀，也不负责自由重构 One Page；它消费 `pm-knowledge-distiller` 生成的 Patch Proposal，在 Owner 确认后做局部增量写回。

它必须遵守：

- 输入来自 Knowledge Feedback Log / Patch Proposal；
- 只有 `Feedback State = writeback_confirmed` 或用户明确确认目标文档、目标位置、变更内容、证据和影响范围后，才能写回；
- 写回或迭代前必须读取当前飞书版本，以人的最新编辑为准；
- 写回前确认目标文档、目标位置、变更内容、证据和影响范围；
- 写回后回读确认；
- 如果需要同步 Context Registry / Index，必须单独列出并确认；
- 不自动恢复 Owner 删除的章节；
- 不整篇覆盖。
- 不把 AI 旧稿当成事实源。

## 核心功能 // Core Functions

| 功能 | 说明 | 产物 |
| --- | --- | --- |
| Patch 审核 | 接收 Knowledge Feedback Log，检查目标文档、目标章节、证据、Owner 和影响范围 | Write-back Confirmation |
| 写回门禁 | 区分 `proposal_only`、`needs_owner_confirmation`、`writeback_confirmed`，防止把沉淀建议误当正式写回 | Write-back Gate Verdict |
| 新建 One Page | 当用户明确要求创建新模块 One Page 时，将确认后的 One Page Draft 写成新飞书文档，命名为 `[One Page] Domain Name`，不覆盖已有 Owner 文档 | New Feishu One Page |
| 局部写回 | 在用户确认后，只对 One Page / `[AI]` Planning Pack / Review Standard / Personal Log / Context Index 做局部增量更新 | Updated Feishu Doc |
| 回读校验 | 写入后重新读取目标文档，确认实际落点和内容是否匹配 | Write-back Result |
| 冲突处理 | 当源文档与 patch proposal 冲突时，标记冲突并请求 Owner 决策 | Conflict Items |
| Registry 同步 | 如果文档链接、Owner、维护频率、状态变化，生成 Context Index 更新建议 | Context Registry Patch |

一句话：这个 Skill 是知识库写回执行器，负责“确认后把知识安全写回”，不负责发明知识、不负责整篇重构 One Page。

## 独立使用契约

| 项 | 说明 |
| --- | --- |
| 独立触发 | 用户明确要新建 One Page，或已有 Patch Proposal / Owner 更新需要写回飞书知识库 |
| 最小输入 | 目标文档或新文档名称、Patch Proposal、证据来源、Owner 确认；更新已有文档前必须读取当前飞书版本 |
| 核心产出 | Write-back Confirmation、局部更新后的飞书文档、Read-back Result、Context Index 同步建议 |
| 差异化价值 | 作为“安全写回器”，把知识更新从模型建议变成可确认、可追踪、可回读的文档修改 |
| 不依赖项 | 不要求由 `pm-knowledge-distiller` 生成；用户口述更新也可先转成 Patch Proposal 再确认 |
| 边界 | 不发明知识、不整篇覆盖、不绕过 Human 确认、不恢复 Owner 已删除章节 |

## 中文说明

这个 Skill 用于维护团队文档里的 LLM-readable One Page 和知识文档。它是知识库生命周期工具，不用于 runtime 直接写 PRD。

它解决的问题是：OKR、业务重点、领域知识、Personal Log、Review Standard 都会持续变化，不能写死在 Skill 里。变化的知识应由 Owner 在源文档中维护，Skill 负责把新材料转成可被 LLM 读取和复用的结构，并在确认后做局部增量更新。

### One Page 事实源和写入规则

- One Page / LLM-readable 文档是动态知识的事实源。
- Skill、references、历史对话、memory、本地样例和生成结果都不能覆盖源文档。
- 人在飞书中的编辑优先级高于 AI 生成版本。后续迭代必须以当前飞书内容为基准，而不是以 AI 上一次输出、本地 Markdown 或历史快照为基准。
- 运行时涉及 OKR、Owner、领域边界、评审标准、模板、历史日志、指标、名词和治理结论时，必须读取最新源文档。
- 读取任何飞书 URL / wiki / docx / sheet / 白板时，优先调用 `feishu-doc-understanding`，不要用纯文本抓取替代富内容理解。
- 文档标题和章节可能变化，加载时以 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 如果源文档与 Skill 内说明或历史上下文冲突，以源文档为准，并在输出中标记冲突。
- Owner 可以按内部共识调整 One Page 结构、名词、章节和结论；Skill 不应自动恢复被删除的旧章节。
- 如果 AI 建议调整 Owner 已经编辑过的内容，必须给出修改理由、证据、影响范围和变更前后差异；没有把握时只输出建议并请求确认。
- 默认先输出 `patch proposal`，说明目标文档、目标位置、变更类型、证据和影响范围。
- 写入源文档前必须获得用户确认；确认内容至少包括目标文档、更新位置、变更内容和是否同步 Context Index。
- 写入只能做局部增量更新，不要整篇覆盖或重写 Owner 维护的文档。
- 写入后必须回读确认，并报告实际写入位置、更新时间、未写入项和仍需 Owner 确认的问题。

### 固定入口

优先读取：

- MCS Context Index - LLM Version: https://www.feishu.cn/docx/Gwtodr1zLoDJwjx8f18mCCzYyxg

首批可维护文档不应写死在 Skill 里。运行时从 Context Registry / Index 读取：

- `[AI]` Planning Pack；
- PRD Review Standard；
- `[One Page] Domain Name`；
- Personal Log；
- PRD Template；
- Judge Criteria；
- Style Context。

### 使用场景

- 新 PRD 评审后，更新模块 One Page；
- 实验结束后，更新 Data / Evaluation 文档；
- 上线复盘后，更新 Personal Log，并把稳定结论沉淀到 One Page；
- 新周期 OKR 后，更新 `[AI]` Planning Pack；
- Team Lead 更新评审标准后，更新 Review Standard；
- 新增文档或 Owner 后，更新 Context Index。

### 工作流程

1. **识别源材料**
   - PRD；
   - 评审纪要；
   - 实验报告；
   - 上线复盘；
   - Owner 口述更新；
   - 数据看板或分析报告。

2. **理解源材料**
   - 富内容文档先使用 `feishu-doc-understanding`；
   - 保留证据 ID、链接、表格、截图、Sheet、comments 和关键评论；
   - 不要只做正文摘要。
   - 如果目标文档已经有人编辑过，读取目标文档当前版本并作为合并基线。

3. **判断目标文档**
   - `[AI]` Planning Pack；
   - PRD Review Standard；
   - 模块 One Page；
   - Personal Log；
   - PRD Template；
   - Context Index；
   - 未来 Data / Evaluation / Governance 文档。

4. **生成更新建议**
   - 默认输出 patch proposal，不直接覆盖；
   - 标注新增、修改、删除、过期、待确认；
   - 明确 Owner 和影响范围。

5. **更新源文档**
   - 用户明确要求新建 One Page 时，可以创建新飞书文档；
   - 只有用户确认目标文档、更新位置和变更内容后才写回；
   - 只做局部增量 patch，不整篇覆盖；
   - 不覆盖、回滚或删除人的编辑；如果确实需要调整人的编辑，先输出 diff / 理由 / 影响范围，并等待确认或留档；
   - 写回后回读确认；
   - 如果文档链接、Owner、更新时间或状态变化，再确认是否同步 Context Index。

### PM Agent OS 输入契约

优先接收以下输入：

```markdown
# Knowledge Feedback Log

## Patch Proposals

| Target Context | 目标位置 | 类型 | 建议更新 | 证据 | Owner | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
```

如果用户只给口述更新，也必须先转成 Patch Proposal，再请求确认。

### Write-back Gate 硬规则

| Feedback State | 允许动作 | 禁止动作 |
| --- | --- | --- |
| `proposal_only` | 输出 Patch Proposal、证据、影响范围、Owner 问题 | 不写飞书源文档，不更新 Context Index |
| `needs_owner_confirmation` | 输出 Write-back Confirmation，请 Owner 确认 | 不写飞书源文档，不默认替 Owner 决策 |
| `writeback_confirmed` | 局部写回，随后回读确认 | 不整篇覆盖，不改未确认章节，不调整人类编辑结论 |

如果输入没有明确的 `Feedback State`，默认视为 `proposal_only`。不得因为用户说“沉淀一下”“整理一下”“看看要不要更新”就直接写回。

### PM Agent OS 输出附加要求

写回前输出：

```markdown
## Write-back Confirmation

| 字段 | 内容 |
| --- | --- |
| Target Document | `<url>` |
| Target Section | `<section>` |
| Change Type | `add/update/deprecate` |
| Evidence | `<source>` |
| Owner | `<owner>` |
| Context Registry Impact | `none/update required` |
| Feedback State | `proposal_only / needs_owner_confirmation / writeback_confirmed` |
```

写回后输出：

```markdown
## Write-back Result

| 字段 | 内容 |
| --- | --- |
| Written | `yes/no` |
| Actual Location | `<url / section>` |
| Read-back Status | `confirmed / mismatch / blocked` |
| Skipped Items | `<items>` |
| Workflow State Update | `knowledge_feedback → done / waiting_for_human / blocked` |
```

### 输出格式

```markdown
# One Page / Knowledge Doc Update Proposal

## 1. 源材料

## 2. 目标文档

## 3. 建议更新

| 类型 | 位置 | 内容 | 证据 | Owner |
| --- | --- | --- | --- | --- |

## 4. 需要 Owner 确认的问题

## 5. 过期或冲突信息

## 6. 写回计划

## 7. 写入前确认项
```

### One Page / 知识文档写作规范

One Page 是 Owner 的真实工作文档，结构以当前源文档为准。为了便于 LLM 使用，建议保留以下信息，但不是硬性模板：

- 更新时间；
- Owner；
- 维护频率；
- 适用范围；
- 使用方式；
- 核心结论；
- 结构化表格；
- 证据或引用链接；
- 过期规则；
- 待补缺口。

### 禁止事项

- 不要把未经确认的推断写成事实；
- 不要整篇覆盖或重写 Owner 维护的源文档；
- 不要在用户确认前写入；
- 不要用 AI 草稿、本地快照或历史对话覆盖人的飞书编辑；
- 不要自动恢复 Owner 删除或重命名的章节；
- 不要把完整 PRD 原文复制进 One Page 或知识文档；
- 不要把一次性 case 误写成长期规则；
- 不要在没有证据的情况下更新 Review Standard 或 Planning Pack。

## English

This skill maintains LLM-readable One Pages and knowledge docs. It is a knowledge lifecycle tool, not a runtime PRD writer.

Use it to prepare, confirm, and apply incremental updates to `[AI]` Planning Packs, Review Standards, `[One Page]` docs, Personal Logs, templates, and Context Indexes from new PRDs, review notes, experiment results, launch retrospectives, or owner updates.

One Pages and LLM-readable docs are the source of truth for dynamic knowledge. Skills, local references, examples, memory, and generated outputs must not override them. Titles and sections may change; load by URL or Context Index. Owners can change structure, terms, sections, and conclusions; the skill must not restore deleted sections automatically.

Human edits in the current source document take precedence over AI drafts, local snapshots, memory, and previous generated versions. Before iterating an existing document, read the latest Feishu version and use it as the merge base. If changing human-edited content, provide a diff, rationale, evidence, impact scope, and confirmation status; when uncertain, ask for confirmation instead of writing.

By default, output an update proposal instead of writing back. Only update the source document after the user confirms the target document, location, patch content, and Context Index impact. Apply incremental patches only; never overwrite the full owner-maintained document. Read back after writing and report what changed.

## 版本历史

| 版本 | 日期 | 变更 |
| --- | --- | --- |
| 1.1.1 | 2026-06-22 | 增加 Human Edit Precedence：后续迭代以人的飞书编辑为准；调整人已编辑内容必须留痕或确认 |
| 1.1.0 | 2026-06-22 | 明确支持在用户要求时创建新 One Page；已有 Owner 文档仍只能确认后局部更新 |
