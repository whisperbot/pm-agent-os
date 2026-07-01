---
name: pm-knowledge-distiller
description: "PM domain knowledge engine. Feishu-first: reads source PRDs, doc indexes, comments, images, experiments, retrospectives, and current One Page / Style Context via feishu-doc-understanding; distills One Page drafts, ingestion review logs, Evidence Maps, Review Queues, patch proposals, author style, Judge Criteria, and skill improvement backlog. Uses the latest human-edited Feishu document as merge base; changes to human-edited conclusions, terms, or structure require owner confirmation."
---

# PM Knowledge Distiller

## 在 PM Agent OS 中的定位

本 Skill 是 `Learn` 工作模式下的 **Knowledge Feedback Engine**。它不只是从 PRD 中抽取 One Page 更新点，还要把一次需求的 Output 与 Feedback Signals 转成可确认、可追踪的知识更新建议。它默认不写回正式知识库。

它的标准输出是：

- Knowledge Feedback Log；
- One Page / Personal Log / Review Standard / Style Context Patch Proposal；
- Skill Improvement Backlog；
- Workflow State Update 建议。

## 核心功能 // Core Functions

| 功能 | 说明 | 产物 |
| --- | --- | --- |
| 资料蒸馏 | 从 PRD、评审 comments、实验报告、复盘、数据看板中抽取可复用知识 | Distillation Notes |
| 知识对比 | 与当前 One Page / Style Context / Review Standard 对比，识别新增、冲突、过期和缺口 | Conflict / Gap Report |
| Patch Proposal | 把可沉淀内容转成 Owner 可确认的增量更新建议，而不是直接改写知识库 | Knowledge Feedback Log |
| Human Edit Diff | 将新材料与当前飞书 One Page 的人类编辑结果对比，只输出增量建议和冲突项 | Human-reviewed Patch Proposal |
| 风格提取 | 从作者 PRD 和修改历史中提取可复用写作风格 | Style Context Patch |
| Skill 反哺 | 识别本次链路暴露的 Skill 缺陷，比如漏读 comments、模板不适用、Judge 标准缺失 | Skill Improvement Backlog |
| 写回准备 | 把确认后的写回任务交给 `one-page-maintainer`；本 Skill 不直接写回 | Write-back Handoff |
| 文档集 One Page | 从一个索引文档和多篇原子文档中蒸馏领域 One Page，保留 Evidence Map、Review Queue 和摄取覆盖 | One Page Draft / Review Log |

一句话：这个 Skill 负责“把一次项目经验变成可确认的知识更新”，不负责 runtime 写 PRD，也不绕过 Owner 直接改知识库。

## 独立使用契约

| 项 | 说明 |
| --- | --- |
| 独立触发 | 用户给一篇或多篇 PRD / 实验 / 复盘 / 评审评论，要求“沉淀知识、更新 One Page、提炼规律” |
| 最小输入 | 源文档 Pack 或 Markdown 快照 + 当前目标 One Page / Style / Review Standard 快照；缺目标文档时输出新建草案 |
| 核心产出 | Knowledge Feedback Log、One Page / Personal Log / Review Standard Patch Proposal、Skill Improvement Backlog |
| 差异化价值 | 把“项目输出 + 反馈信号”转成可审计知识更新，区分稳定结论、过程记录、风格和评审标准 |
| 不依赖项 | 可单独生成 Markdown 蒸馏报告；需要读取/写入飞书时再调用 `feishu-doc-understanding` |
| 边界 | 不直接写回知识库、不覆盖人的编辑、不把一次性 case 写成长期规则 |

## 中文说明

`pm-knowledge-distiller` 是 PM Agent OS 的领域知识引擎。每篇新 PRD 进入系统后，它负责：

1. **蒸馏分析**：从 Doc Understanding Pack 中提取领域知识、指标、决策
2. **交叉校验**：与现有 `[One Page]` 对比，检测冲突和缺口
3. **风格提取**：从作者文档中提取写作风格 → Personal Style Context
4. **学习沉淀**：跨文档聚合 → Judge Criteria / Principle / Example 候选
5. **输出更新建议**：默认输出 Knowledge Feedback Log / Patch Proposal，由人工确认后再交给 `one-page-maintainer` 写回

### Feishu-first 知识规则

- 源 PRD、实验结论、复盘文档、当前 One Page、Style Context、Judge Criteria 都应从飞书读取。
- 读取飞书文档必须通过 `feishu-doc-understanding`，保留正文、表格、图片、画板、嵌入表、comments、comment 图片和引用关系。
- 本地 Markdown 只允许作为“刚从飞书导出的临时快照”或用户明确指定的离线输入，不能作为长期知识源。
- 人在飞书中的编辑优先级高于 AI 草稿、旧 snapshot、历史对话和 Skill 旧说明。蒸馏同一领域的后续材料时，必须读取当前 One Page，并把人的最新编辑作为对比基线。
- 如果新材料与当前飞书 One Page / Style Context 冲突，输出冲突说明和 patch proposal，不直接改写结论。
- 如果建议修改人已编辑过的结论、结构、命名或判断，必须说明为什么改、依据是什么、影响哪些章节，并把该项标记为 `needs_owner_confirmation`。
- 写回前必须经过 Human Review Gate；确认目标文档、更新位置、变更内容和影响范围后，才能交给 `one-page-maintainer` 局部写回。本 Skill 不直接调用写回。

### 与 feishu-doc-understanding 的关系

```
feishu-doc-understanding          pm-knowledge-distiller
┌─────────────────────┐          ┌──────────────────────────┐
│ 通用文档管道          │          │ PM 领域知识引擎            │
│                     │          │                          │
│ feishu2structured   │──Pack──→│ 蒸馏 → 校验 → 风格 → 学习   │
│ structured2feishu   │←─XML────│ (默认输出 patch proposal)   │
└─────────────────────┘          └──────────────────────────┘
```

- `feishu-doc-understanding`：纯管道，不包含任何 PM 领域逻辑
- `pm-knowledge-distiller`：PM 领域知识引擎，默认输出飞书文档
- Distiller 调用 `feishu-doc-understanding` 的 `feishu2structured` 获取 Pack，调用 `structured2feishu` 输出文档

### 使用场景

当用户提供以下内容时使用：

- 新的 PRD 文档需要蒸馏到 One Page 或 Personal Log
- 一个领域 / 模块有索引文档和多篇原子 PRD，需要形成可维护 One Page
- 实验结论需要更新领域知识
- 需要提取作者写作风格
- 需要跨文档生成学习建议

### 工作流程

**完整三步 Pipeline**：

```

**文档集 One Page Pipeline**：

```
Step 1 — feishu-doc-understanding
  索引文档 + 原子文档逐篇 READ
  → raw packs
  → comments / images / whiteboards / extraction gaps

Step 2 — pm-knowledge-distiller
  → 单篇 note / ingestion review log
  → 跨文档聚类：链路、模块、术语、数据口径、稳定结论、缺口
  → One Page Draft
  → Review Queue + Evidence Map

Step 3 — feishu-doc-understanding
  在用户确认后创建新 Feishu One Page，或由 one-page-maintainer 局部更新已有 One Page
```

文档集模式的必要输出：

- `One Page Draft`：只放稳定事实、术语、链路、口径、规划方向和待确认项；
- `Ingestion Review Log`：逐篇说明读到了什么、哪些 comments / 图片有价值、哪些地方要复核；
- `Evidence Map`：保留原始飞书链接，不让结论脱离来源；
- `Review Queue`：把无法自动定论的问题给到 Owner Role，而不是伪造结论。
Step 1 — feishu-doc-understanding
  feishu2structured --multimodal
  → Doc Understanding Pack

Step 2 — pm-knowledge-distiller
  → 蒸馏报告 / patch proposal（临时 Markdown，供人工 review）
  → ★ Human Review Gate ★

Step 3 — feishu-doc-understanding
  structured2feishu
  → 更新飞书 One Page + Personal Log + Style Context
```

```bash
export PM_AGENT_SKILL_HOME="${PM_AGENT_SKILL_HOME:-$HOME/.agents/skills}"
cd "$PM_AGENT_SKILL_HOME/pm-knowledge-distiller"

# Step 1: 获取 Doc Pack
python ../feishu-doc-understanding/scripts/feishu2structured.py \
  --doc "https://bytedance.larkoffice.com/wiki/TOKEN" \
  --multimodal \
  --output ./doc-pack.json

# 同步读取当前飞书 One Page / Style Context，导出临时快照后再对比。
# 这些 snapshot 不是知识源，只是本次运行的输入缓存；人的飞书编辑是对比基线。

# Step 2: 蒸馏 → review report
python scripts/pm-knowledge-distiller.py \
  --pack ./doc-pack.json \
  --domain-one-page ./current-domain-one-page.snapshot.md \
  --style-context ./current-style-context.snapshot.md \
  --author "王保泰" \
  --output-md ./distillation-review.md
# → 人工 review 后进入 Step 3

# Step 3: 发布更新
python scripts/pm-knowledge-distiller.py \
  --pack ./doc-pack.json \
  --domain-one-page ./current-domain-one-page.snapshot.md \
  --style-context ./current-style-context.snapshot.md \
  --author "王保泰" \
  --feishu-doc "DOMAIN_DOC_TOKEN" \
  --style-doc "STYLE_DOC_TOKEN"
```

### 输出结构

蒸馏报告包含以下章节：

| 章节 | 说明 |
|------|------|
| 新术语 | 从文档中提取的新概念和缩写 |
| 指标数据 | 通过率、渗透率等关键指标 |
| 关键决策 | 方案选择、架构决策 |
| 冲突标记 | 与现有 One Page 的矛盾 |
| One Page 更新建议 | 能力层/应用层/指标的增量 patch |
| 人工编辑影响 | 是否会修改人已编辑内容、影响范围、确认状态 |
| 评审标准候选 | 高频质量问题 → Judge Criteria |
| 原则候选 | 重复决策逻辑 → Team Principles |
| 风格更新 | 作者写作风格肖像更新 |

### PM Agent OS 标准输出

当它作为 PM Agent OS 的 Learn 阶段使用时，输出应采用：

```markdown
# Knowledge Feedback Log

## 1. Work Output

| 类型 | 标题 | 链接 | 状态 | 说明 |
| --- | --- | --- | --- | --- |

## 2. Feedback Signals

| 类型 | 标题 | 链接 | 状态 | 关键结论 |
| --- | --- | --- | --- | --- |

## 3. Patch Proposals

| Target Context | 目标位置 | 类型 | 建议更新 | 证据 | Owner | Feedback State |
| --- | --- | --- | --- | --- | --- | --- |

Feedback State 只能是：

- `proposal_only`：默认状态，只提出建议，不写回；
- `needs_owner_confirmation`：需要 Owner 判断后才能进入写回；
- `writeback_confirmed`：用户已明确确认目标文档、目标章节、变更内容、证据和影响范围，可交给 `one-page-maintainer`。

## 4. Skill Improvement Backlog

| Skill | 问题 | 优先级 | 建议改法 | 状态 |
| --- | --- | --- | --- | --- |

## 5. Workflow State Update

| 字段 | 内容 |
| --- | --- |
| Stage | `knowledge_feedback` |
| Status | `proposal_only / waiting_for_human / blocked` |
| Agent Loop Verdict | `pass / iterate / blocked` |
| Next Action | `<confirm patch / hand off to one-page-maintainer / update skill backlog>` |
```

输出结构已经内嵌在本 Skill 中；仓库维护者可参考 repo-level `schemas/knowledge-feedback.schema.json` 和 `templates/knowledge-feedback.md`，但 AgentBuddy clone 用户不需要这些文件也可以运行本 Skill。

### 运行模式

本 Skill 可**独立使用**。完整 Pipeline 的需要 `feishu-doc-understanding`。

| 模式 | 命令 | 独立可用？ |
|------|------|-----------|
| 蒸馏 review（Markdown） | `--output-md ./report.md` | ✅ 可独立运行，但输入应来自最新飞书快照 |
| 发布飞书文档 | `--feishu-doc TOKEN --style-doc TOKEN` | ⚠️ 需要 `feishu-doc-understanding`，缺失时给出明确错误提示 |

### 依赖

- **Step 1（获取 Pack）**：`feishu-doc-understanding/scripts/feishu2structured.py`
- **Step 3（输出飞书）**：`feishu-doc-understanding/scripts/structured2feishu.py`
- **Step 2（蒸馏分析）**：无外部依赖，本 Skill 独立完成
- 如果 sibling skill 不在 `../feishu-doc-understanding`，请设置 `PM_AGENT_SKILL_HOME` 到实际 skill 根目录，或把 `feishu-doc-understanding` 安装到同一 skill 根目录。

---

## English

`pm-knowledge-distiller` is the PM Agent OS domain knowledge engine. It distills PRDs and experiment docs into One Page / Personal Log updates, extracts author writing styles, and aggregates cross-document learnings.

It calls `feishu-doc-understanding` for document ingestion and output, but contains all PM-specific domain logic.

Feishu documents are the source of truth. Local Markdown is only a temporary snapshot or review artifact. Default output is a Knowledge Feedback Log / Patch Proposal, not a source-document writeback. Formal writeback is delegated to `one-page-maintainer` only after explicit owner confirmation.

Human edits in Feishu take precedence over AI drafts and previous generated versions. Always compare against the latest source document before proposing updates. Changes to human-edited conclusions, section structure, terms, or judgments must be marked for owner confirmation unless explicitly approved.

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.3.2 | 2026-06-30 | Split Knowledge Feedback from formal writeback: default `proposal_only`, writeback only via `one-page-maintainer` after explicit owner confirmation |
| 1.3.1 | 2026-06-22 | 增加 Human Edit Precedence：蒸馏后续材料时以当前飞书 One Page 的人工编辑为对比基线，修改人工编辑内容需标记确认 |
| 1.3.0 | 2026-06-22 | 增加文档集 One Page 蒸馏模式：索引文档 + 原子文档 + comments + 图片 → One Page Draft / Ingestion Review Log / Evidence Map / Review Queue |
| 1.2.2 | 2026-06-21 | 强化 Feishu-first：源材料和目标 One Page / Style Context 必须从飞书读取，本地 Markdown 仅作为临时快照 |
| 1.2.1 | 2026-06-21 | 修复 Style Context patch 中引用不存在字段导致运行失败的问题 |
| 1.1.1 | 2026-06-16 | PRD 生成规范：Requirement Detail = Feature List + 需求详细描述、Open Questions 末尾、Phase 独立 Roadmap；Showcase 验证通过 |
| 1.1.0 | 2026-06-14 | Style Context 独立飞书文档、完整三步 Pipeline、Human Review Gate |
| 1.0.0 | 2026-06-14 | 初始版本 |
