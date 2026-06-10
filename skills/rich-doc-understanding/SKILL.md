---
name: rich-doc-understanding
description: "Use when a PM Agent, product workflow, or knowledge distillation pipeline needs to read a rich collaboration document and preserve meaning across text, tables, embedded sheets, images, whiteboards, links, mentions, and comments. Converts source material into an LLM-friendly Doc Understanding Pack and uses an environment-configured multimodal model; not for lossless one-to-one Markdown conversion."
---

# Rich Doc Understanding

## 中文说明

这个 Skill 用于把协作文档理解成可被 PM Agent、PRD-Skill、Reviewability Judge、Domain Distiller 使用的 `Doc Understanding Pack`。

它的目标不是把在线文档 1:1 转成 Markdown，而是保留文档中的业务含义。关键信息经常存在于图片、画板、嵌入 Sheet、表格、评论、mention 和外链中；纯 Markdown 只能作为部分证据。

### 文档事实源规则

- 源文档、One Page 和 LLM-readable 文档是动态知识的事实源。
- `Doc Understanding Pack` 是对源文档的语义抽取，不是新的事实源，不能覆盖 Owner 维护的文档。
- 如果抽取结果与现有 One Page / 知识文档冲突，以当前源文档为准，并把冲突写入 extraction gaps 或 open questions。
- 文档标题和章节可能变化，理解时以 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 本 Skill 默认只生成理解产物，不写回知识库；如需要沉淀为长期知识，应交给 `one-page-maintainer` 生成并确认增量 patch。

### 使用场景

当用户提供以下内容时使用本 Skill：

- 在线文档、wiki、sheet、docx 链接；
- 包含截图、表格、画板、嵌入 Sheet、评论的 PRD 或规划文档；
- 需要将文档接入 PM Agent OS、One Page、PRD-Skill 或 Judge Rules；
- 需要保留文档证据，以便后续知识蒸馏。

如果只是普通纯文本总结，且不进入 PM Agent 知识链路，可以不使用本 Skill。

### 安全规则

- 不要把 API Key 写入 `SKILL.md`、脚本、样例、日志或产物。
- 模型 Key 从环境变量、密钥文件或团队 secret manager 读取。
- 不要打印密钥。认证失败时，只说明缺少哪个环境变量或密钥文件。
- 除非用户明确要求可分享产物，否则不要提交或传播导出的内部文档与媒体文件。
- 最终回答中只保留必要证据，不要大段复制原文。

### 团队分发密钥策略

在内部 SkillHub 中分发时，Skill 包不包含任何密钥。Skill Owner 或 workspace 管理员应在平台侧统一配置模型 secret，并暴露给运行时：

- 首选：`MULTIMODAL_API_KEY`
- 备选：`MULTIMODAL_API_KEY_FILE`

产品同学不需要配置个人 API Key，只需要在有权限的工作空间内调用 Skill。若运行平台不支持 secret 注入，应改为团队托管的模型代理服务，由服务端完成鉴权。

### 工作流程

1. 使用文档平台导出、API、CLI 或浏览器插件获取源文档。
2. 建立富内容清单：
   - 标题与正文；
   - 表格及行列语义；
   - 嵌入 Sheet 或 Bitable；
   - 图片、截图、图表、画板；
   - 上下游链接；
   - mention、Owner、评论和未决问题。
3. 导出或解析媒体资源。如果图片 URL 无法外部访问，下载到本地后用 base64 data URI 传给多模态模型。
4. 对截图、画板、图表、白板使用多模态模型理解。单次最多 10 张图，每张不超过 5 MB。
5. 对表格和 Sheet 做结构化理解，不要在未保留行列含义前直接改写成散文。
6. 按 `references/output_schema.md` 生成 `Doc Understanding Pack`。
7. 原始导出和媒体证据单独保存，Pack 中用 evidence ID 或路径引用。
8. 对不可访问、无法识别或有歧义的内容，必须标记 extraction gaps。

### 多模态调用

使用 `scripts/multimodal_understand.py` 理解图片、截图、图表和画板。

默认模型配置：

- endpoint env var: `MULTIMODAL_ENDPOINT`
- model env var: `MULTIMODAL_MODEL`
- key env var: `MULTIMODAL_API_KEY`

可选覆盖：

- `MULTIMODAL_API_KEY_FILE`
- `MULTIMODAL_MAX_TOKENS`
- `MULTIMODAL_LOGID`

调用示例：

```bash
python scripts/multimodal_understand.py \
  --prompt "Extract the product workflow, UI states, data fields, owners, and unresolved questions from these images." \
  --image-file ./media/screenshot-01.png \
  --image-file ./media/whiteboard-01.png \
  --output ./image-understanding.json
```

### 理解规则

- Markdown 导出只是部分证据，不代表完整文档。
- 优先保留业务含义，而不是追求视觉还原。
- 对截图，要识别入口、用户动作、UI 状态、可见文案、展示数据和对需求的影响。
- 对表格和 Sheet，要保留字段、枚举、状态、Owner、地区、上线状态和指标口径。
- 对评论和 mention，只在可访问时抽取决策状态、Owner 和 follow-up。
- 对规划文档，要抽取 OKR、业务重点、模块 roadmap、周期重点和优先级理由。
- 对影响用户体验的需求，要识别或要求补充 `UX Evidence Pack`：用户故事、当前界面截图、目标链路、可度量用户行为。
- 对模型 / 算法需求，要抽取评测方法、离线指标、在线指标、业务 review 和验收阈值。
- 对合规敏感需求，要识别 US、EU、RoW 等地区差异，并标记 Legal / Policy Owner。

### 输出要求

最终产物是紧凑的 `Doc Understanding Pack`，不是长篇总结。必须包含：

- 文档元信息和源链接；
- executive summary；
- source intent；
- key facts；
- rich-content inventory；
- image and diagram understanding；
- table and Sheet understanding；
- links and dependencies；
- product implications；
- evidence map；
- extraction gaps；
- open questions。

下游 PM Agent 应优先读取 Pack，而不是每次 runtime 重新读原始文档。

### 质量标准

好的 Pack 应能回答：

- 这篇文档要解决什么问题或推动什么决策？
- 哪些事实有明确证据支撑？
- 哪些信息只存在于图片、表格、Sheet 或评论里？
- PRD 写作或评审需要加载哪些上下文？
- 这篇文档距离可评审 PRD 还缺什么？

如果无法回答这些问题，继续抽取或明确标记缺失证据。

## English

This skill converts Feishu/Lark documents into a `Doc Understanding Pack` for PM Agent workflows, PRD writing, reviewability judging, and domain distillation.

The goal is semantic preservation, not one-to-one Markdown or visual fidelity. Important product information is often stored in screenshots, whiteboards, embedded Sheets, tables, comments, mentions, and links; Markdown export is only partial evidence.

Source documents, One Pages, and LLM-readable docs are the source of truth for dynamic knowledge. A `Doc Understanding Pack` is an extraction artifact, not a replacement source of truth. Titles and sections may change; load by URL or Context Index. If it conflicts with an existing source doc, use the doc and mark the conflict.

### When To Use

Use this skill when the user provides:

- a rich doc, wiki, sheet, or docx URL;
- a PRD or planning document with screenshots, tables, diagrams, embedded Sheets, or comments;
- a request to ingest documents into PM Agent OS, One Pages, PRD-Skills, or Judge rules;
- a request to preserve document evidence for knowledge distillation.

### Security Rules

- Never hardcode API keys in the skill, scripts, examples, logs, or generated artifacts.
- Read the multimodal model key from `MULTIMODAL_API_KEY`, `MULTIMODAL_API_KEY_FILE`, or the team's secret manager.
- Do not print secrets. If authentication fails, only report the missing variable or key file.
- PM users should not configure personal keys; the workspace owner should inject a managed secret.

### Workflow

1. Fetch the source document with the document platform's export tools, API, CLI, or browser plugin.
2. Build a rich-content inventory across text, tables, embedded Sheets, images, whiteboards, links, mentions, owners, comments, and unresolved decisions.
3. Resolve media assets. Use base64 data URIs when internal image URLs are not externally reachable.
4. Use multimodal understanding for screenshots, diagrams, whiteboards, and images. Batch at most 10 images per call and keep each image under 5 MB.
5. Parse tables and embedded Sheets structurally before summarizing them.
6. Produce a `Doc Understanding Pack` using `references/output_schema.md`.
7. Save raw exports and media evidence separately, referenced by evidence ID or path.
8. Mark inaccessible, unsupported, or ambiguous content as extraction gaps.

### Output Contract

The pack should include document metadata, executive summary, source intent, key facts, rich-content inventory, image understanding, table and Sheet understanding, links and dependencies, product implications, evidence map, extraction gaps, and open questions.

Downstream PM Agent skills should consume the pack instead of repeatedly re-reading raw documents at runtime.
