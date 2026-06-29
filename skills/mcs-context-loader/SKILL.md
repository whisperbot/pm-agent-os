---
name: mcs-context-loader
description: "Use when PM Agent OS needs Context Management: read the team's Context Registry / Feishu Context Index, decide Always-On vs On-Demand context, check owner/freshness/write policy, and output a Context Loading Plan for PRD writing, review, planning, data analysis, or knowledge feedback."
---

# MCS Context Loader

这个 Skill 是 PM Agent OS 的 **Context Management** 入口。

它不保存 OKR、模块知识、PRD case、模板正文或指标结论。它读取团队维护的 Context Registry / Context Index，再决定本次任务应该加载哪些上下文。

## 核心功能 // Core Functions

| 功能 | 说明 | 产物 |
| --- | --- | --- |
| 上下文路由 | 读取 Context Registry / Index，判断本次需求属于哪个模块、场景和工作模式 | Task Mode / Module / Scenario |
| Always-On 加载 | 选择 `[AI]` Planning Pack、One Page、PRD Template、Review Standard 等基础上下文 | Required Context List |
| On-Demand 加载 | 按需选择 Style Context、Personal Log、Data Insights、Libra、TEA、SQL、Legal、XFN 等上下文 | Optional Context List |
| 新鲜度检查 | 检查 Owner、更新时间、维护频率、状态、写回策略 | Missing / stale context |
| 下一步建议 | 告诉外层 Agent 应调用哪个 Skill、是否需要人补充上下文 | Context Loading Plan + Workflow State Update |

一句话：这个 Skill 只决定“本次任务该读哪些上下文”，不写 PRD、不判断可评审、不沉淀知识。

## 独立使用契约

| 项 | 说明 |
| --- | --- |
| 独立触发 | 用户只给一句话需求、飞书需求文档、模块名，或问“这件事应该加载哪些资料？” |
| 最小输入 | 需求摘要或文档 URL；如果没有 Context Index，则输出新团队接入所需的 Registry 初始化清单 |
| 核心产出 | `Context Loading Plan`、必读/按需读文档列表、缺失上下文、下一步 Skill 建议 |
| 差异化价值 | 像“上下文路由器 / 图书管理员”，先判断该读什么，再让 Writer、Judge、Research 等技能工作 |
| 不依赖项 | 不要求已有 PRD；不要求先启动 `pm-agent`；可以作为任何需求工作的第一步独立运行 |
| 边界 | 不生成 PRD、不判断优先级、不写回知识库；只给加载计划和缺口 |

## 平台抽象

Context Registry 可以放在任何文档系统里。当前 MCS 实现使用飞书。

| 抽象 | 当前实现 |
| --- | --- |
| Document Adapter | `feishu-doc-understanding` |
| Registry 文档 | MCS Context Index - LLM Version |
| 状态存储 | 文档型 Workflow State / Review Queue |

固定入口：

- MCS Context Index - LLM Version: https://www.feishu.cn/docx/Gwtodr1zLoDJwjx8f18mCCzYyxg

如果未来团队切换到 Markdown、DingTalk、Notion、Confluence，本 Skill 的职责不变，只替换 Document Adapter 和 Registry URL。

## Feishu-first 规则

- 飞书 One Page / LLM-readable 文档是动态知识事实源。
- Skill、references、历史对话、memory、本地样例和生成结果都不能覆盖飞书文档。
- 读取任何飞书 URL / wiki / docx / sheet / 白板时，优先调用 `feishu-doc-understanding`。
- 文档标题和章节可能变化，加载时以 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 如果飞书文档与 Skill 内说明或历史上下文冲突，以飞书文档为准，并在输出中标记冲突。
- 本 Skill 只输出上下文加载计划；如发现知识库需要更新，只提出建议，不直接写入。

## Context 分类

### Always-On Context

通常多数需求都需要：

- `[AI]` Planning Pack；
- `[One Page] Domain Name`；
- PRD Template；
- Review Standard；
- Judge Criteria。

### On-Demand Context

按任务触发：

- Style Context；
- Personal Log；
- Data Insights；
- Libra / TEA / SQL / 看板；
- Experiment Report；
- Project Review；
- Personal / Team Logs；
- Governance / Legal / XFN policy。

## 任务加载规则

| 任务类型 | 必加载 | 视情况加载 |
| --- | --- | --- |
| 需求澄清 Clarify | Context Index、`[AI]` Planning Pack、One Page | Source MRD、Style Context、Personal Log |
| 方案探索 Explore | `[AI]` Planning Pack、One Page、Data Insights | `product-research-cross-analysis`、竞品/用户研究、历史实验 |
| PRD 生成 Create | One Page、PRD Template、`[AI]` Planning Pack | Style Context、Personal Log、Data Insights |
| PRD 评审 Judge | `[AI]` Planning Pack、Review Standard、Judge Criteria、One Page | PRD Template、Personal Log、Data Insights |
| 知识沉淀 Learn | 目标 One Page、源 PRD/实验/复盘 | Style Context、Review Standard、Personal Log |
| 新模块接入 | Context Index、`[AI]` Planning Pack | 新 `[One Page] Domain Name` 模板、Review Standard |

## 输出格式

```markdown
# Context Loading Plan

## 1. 任务识别

| 字段 | 内容 |
| --- | --- |
| Task Mode | `clarify / explore / create / judge / learn` |
| Module | `<module or unknown>` |
| Scenario | `<scenario>` |
| Requirement ID | `<id or proposed id>` |

## 2. 必加载 Context

| Context ID | 文档 | 链接 | 加载原因 | 状态 | Owner |
| --- | --- | --- | --- | --- | --- |

## 3. On-Demand Context

| Context ID | 文档 | 链接 | 触发原因 | 状态 | Owner |
| --- | --- | --- | --- | --- | --- |

## 4. 缺失或过期上下文

| 缺口 | Owner | 影响 | 建议动作 |
| --- | --- | --- | --- |

## 5. 需要调用的 Skill / Plugin

| 能力 | 用途 |
| --- | --- |

## 6. Workflow State Update

| 字段 | 内容 |
| --- | --- |
| Stage | `context_loading` |
| Status | `ready / waiting_for_human / blocked` |
| Next Action | `<next skill or human action>` |
```

## 禁止事项

- 不要直接写 PRD；
- 不要直接判断可评审性；
- 不要把过期文档当作当前事实；
- 不要在没有读取 Context Registry / Index 时假设上下文路径；
- 不要硬编码季度 OKR 或模块事实到 Skill；
- 不要自动恢复 Owner 已删除的文档章节。

## 相关文件

本 Skill 的输出格式已经在上文内嵌。仓库维护者可额外参考 repo-level `schemas/context-registry.schema.json`、`templates/context-registry.md` 和 `examples/music-agent-context-registry.md`；AgentBuddy clone 用户不需要这些文件也可以运行本 Skill。

## English

This skill is the Context Management entry point for PM Agent OS. It reads the team's Context Registry / Feishu Context Index, selects Always-On and On-Demand context, checks owners, freshness, status, and write policy, then outputs a Context Loading Plan. It does not write PRDs, judge PRDs, or store dynamic facts.

## 版本

| 版本 | 日期 | 变更 |
| --- | --- | --- |
| 3.0.0 | 2026-06-21 | 升级为 Context Registry / Index 管理入口，输出 Workflow State Update |
| 2.0.2 | 2026-06-21 | Feishu-first 上下文路由 |
