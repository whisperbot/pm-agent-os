---
name: pm-context-loader
description: "Use when a PM Agent or PM workflow needs to decide which LLM-readable knowledge docs, templates, module One Pages, review standards, and data/tool contexts should be loaded for a requirement, PRD review, PRD writing task, or knowledge maintenance task. Reads a maintained Context Index instead of storing changing knowledge in the skill."
---

# PM Context Loader

## 中文说明

这个 Skill 用于根据任务动态加载 PM Agent OS 的上下文。它不保存 OKR、模块知识、PRD case 或模板正文，而是读取团队维护的 `Context Index`，再根据任务选择需要加载的 One Page、知识文档、Skill 和 Plugin。

### 核心定位

- Skill 存方法；
- 团队文档存动态知识；
- Plugin / CLI / MCP 存工具能力；
- 专辑组合 Skill 和 Plugin；
- Agent 面向 PM 编排完整链路。

### Feishu 文档事实源规则

- One Page / LLM-readable 文档是动态知识的事实源。
- Skill、references、历史对话、memory、本地样例和生成结果都不能覆盖源文档。
- 运行时涉及 OKR、Owner、领域边界、评审标准、模板、case、指标、名词和治理结论时，必须读取最新源文档。
- 文档标题和章节可能变化，加载时以 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 如果源文档与 Skill 内说明或历史上下文冲突，以源文档为准，并在输出中标记冲突。
- 如果 Owner 删除了某些章节，例如 Evidence Map、当前结论或当前缺口，不要自动补回；只能按当前文档结构工作，并提出可选维护建议。
- 本 Skill 只输出上下文加载计划；如发现知识库需要更新，只提出更新建议，不直接写入。

### 固定入口

优先读取：

- Context Index: `<TEAM_CONTEXT_INDEX_URL>`

Context Index 会指向：

- Planning Pack；
- PRD Review Standard；
- Module One Page；
- PRD Casebook；
- PRD Template LLM Version；
- 其他后续模块 One Page、知识文档和工具。

### 使用场景

当用户提出以下请求时使用本 Skill：

- 写 PRD；
- review PRD；
- 判断需求是否可评审；
- 维护知识库；
- 根据一句话需求选择上下文；
- 不确定应该调用哪个领域 Skill；
- 需要判断 OKR、模块、Owner、数据或工具依赖。

### 工作流程

1. **识别任务类型**
   - PRD 生成；
   - PRD 评审；
   - 需求澄清；
   - 知识维护；
   - 数据分析；
   - 领域规划。

2. **读取 Context Index**
   - 使用文档平台插件、CLI、MCP 或 API 读取固定入口文档；
   - 获取文档链接、Owner、适用场景、过期规则和依赖工具。

3. **选择上下文**
   - 任意 PRD 评审：加载 Planning Pack、PRD Review Standard、PRD Template；
   - 领域 PRD：加载 Planning Pack、目标 Module One Page、Casebook、PRD Template；
   - 领域 PRD 评审：加载 Planning Pack、PRD Review Standard、目标 Module One Page、Casebook；
   - 知识维护：加载目标 One Page / 知识文档、源文档、Review Standard、Template；
   - 富内容源文档：先调用 `rich-doc-understanding`。

4. **检查过期**
   - 如果文档超过过期规则，必须提示上下文可能过期；
   - 如果跨季度而 Planning Pack 未更新，不能给确定性优先级判断；
   - 如果 One Page 缺 Owner 或更新时间，必须标记风险。

5. **输出 Context Loading Plan**
   - 不要直接写 PRD；
   - 输出需要加载的文档、为什么加载、是否过期、缺什么、下一步应该调用哪个 Skill。

### 输出格式

```markdown
# Context Loading Plan

## 1. 任务识别

## 2. 必加载源文档

| 文档 | 链接 | 加载原因 | 过期状态 |
| --- | --- | --- | --- |

## 3. 需要调用的 Skill / Plugin

| 能力 | 用途 |
| --- | --- |

## 4. 缺失或过期上下文

| 缺口 | Owner | 影响 |
| --- | --- | --- |

## 5. 下一步
```

### 禁止事项

- 不要把源文档原文复制进输出；
- 不要把过期文档当作当前事实；
- 不要在没有读取 Context Index 时假设上下文路径；
- 不要把 Context Loader 当成 PRD Writer 或 Judge；
- 不要硬编码季度 OKR 或模块事实到 Skill。

## English

This skill dynamically selects context for PM Agent workflows. It does not store OKRs, module knowledge, PRD cases, or templates. It reads a maintained Context Index and decides which One Pages, knowledge docs, skills, and plugins should be loaded.

One Pages and LLM-readable docs are the source of truth for dynamic knowledge. Skills, local references, examples, memory, and generated outputs must not override them. Document titles and sections may change; load by URL or Context Index, not by stale names. If the source document conflicts with this skill or prior context, use the document and flag the conflict.

Use it for PRD writing, PRD review, requirement clarification, knowledge maintenance, data analysis, or when the agent is unsure which domain context to load.

The fixed entry point is:

- Context Index: `<TEAM_CONTEXT_INDEX_URL>`

Output a concise Context Loading Plan with required packs, links, reasons, staleness status, missing context, and the next skill to invoke. Do not write or judge the PRD directly.
