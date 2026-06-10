---
name: one-page-maintainer
description: "Use when a PM Agent or knowledge owner needs to prepare, confirm, and apply incremental updates to LLM-readable One Pages and knowledge docs from new PRDs, review notes, experiment results, launch retrospectives, or owner updates. Maintains Planning Packs, module One Pages, Casebooks, Review Standards, and Context Indexes without mixing knowledge maintenance into runtime PRD writing."
---

# One Page Maintainer

## 中文说明

这个 Skill 用于维护团队文档里的 LLM-readable One Page 和知识文档。它是知识库生命周期工具，不用于 runtime 直接写 PRD。

它解决的问题是：OKR、业务重点、领域知识、Casebook、Review Standard 都会持续变化，不能写死在 Skill 里。变化的知识应由 Owner 在源文档中维护，Skill 负责把新材料转成可被 LLM 读取和复用的结构，并在确认后做局部增量更新。

### One Page 事实源和写入规则

- One Page / LLM-readable 文档是动态知识的事实源。
- Skill、references、历史对话、memory、本地样例和生成结果都不能覆盖源文档。
- 运行时涉及 OKR、Owner、领域边界、评审标准、模板、case、指标、名词和治理结论时，必须读取最新源文档。
- 文档标题和章节可能变化，加载时以 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 如果源文档与 Skill 内说明或历史上下文冲突，以源文档为准，并在输出中标记冲突。
- Owner 可以按内部共识调整 One Page 结构、名词、章节和结论；Skill 不应自动恢复被删除的旧章节。
- 默认先输出 `patch proposal`，说明目标文档、目标位置、变更类型、证据和影响范围。
- 写入源文档前必须获得用户确认；确认内容至少包括目标文档、更新位置、变更内容和是否同步 Context Index。
- 写入只能做局部增量更新，不要整篇覆盖或重写 Owner 维护的文档。
- 写入后必须回读确认，并报告实际写入位置、更新时间、未写入项和仍需 Owner 确认的问题。

### 固定入口

优先读取：

- Context Index: `<TEAM_CONTEXT_INDEX_URL>`

建议首批可维护文档：

- Planning Pack: `<PLANNING_PACK_URL>`
- PRD Review Standard: `<PRD_REVIEW_STANDARD_URL>`
- Module One Page: `<MODULE_ONE_PAGE_URL>`
- PRD Casebook: `<PRD_CASEBOOK_URL>`
- PRD Template: `<PRD_TEMPLATE_URL>`

### 使用场景

- 新 PRD 评审后，更新模块 One Page；
- 实验结束后，更新 Data / Evaluation 文档；
- 上线复盘后，更新 Casebook；
- 新周期 OKR 后，更新 Planning Pack；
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
   - 富内容文档先使用 `rich-doc-understanding`；
   - 保留证据 ID、链接、表格、截图、Sheet 和关键评论；
   - 不要只做正文摘要。

3. **判断目标文档**
   - Planning Pack；
   - PRD Review Standard；
   - 模块 One Page；
   - Casebook；
   - PRD Template；
   - Context Index；
   - 未来 Data / Evaluation / Governance 文档。

4. **生成更新建议**
   - 默认输出 patch proposal，不直接覆盖；
   - 标注新增、修改、删除、过期、待确认；
   - 明确 Owner 和影响范围。

5. **更新源文档**
   - 只有用户确认目标文档、更新位置和变更内容后才写回；
   - 只做局部增量 patch，不整篇覆盖；
   - 写回后回读确认；
   - 如果文档链接、Owner、更新时间或状态变化，再确认是否同步 Context Index。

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
- 不要把完整 PRD 原文复制进 One Page 或知识文档；
- 不要把一次性 case 误写成长期规则；
- 不要在没有证据的情况下更新 Review Standard 或 Planning Pack。

## English

This skill maintains LLM-readable One Pages and knowledge docs. It is a knowledge lifecycle tool, not a runtime PRD writer.

Use it to prepare, confirm, and apply incremental updates to Planning Packs, Review Standards, module One Pages, Casebooks, templates, and Context Indexes from new PRDs, review notes, experiment results, launch retrospectives, or owner updates.

One Pages and LLM-readable docs are the source of truth for dynamic knowledge. Skills, local references, examples, memory, and generated outputs must not override them. Titles and sections may change; load by URL or Context Index. Owners can change structure, terms, sections, and conclusions; the skill must not restore deleted sections automatically.

By default, output an update proposal instead of writing back. Only update the source document after the user confirms the target document, location, patch content, and Context Index impact. Apply incremental patches only; never overwrite the full owner-maintained document. Read back after writing and report what changed.
