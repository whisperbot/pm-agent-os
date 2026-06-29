# LLM-readable One Page / Knowledge Doc Guidance

Every maintained One Page or knowledge doc is owned by a human Owner. Its current source content is the source of truth. The sections below are recommended for LLM readability, not a mandatory template:

- 更新时间
- Owner
- 维护频率
- 适用范围
- 使用方式
- 核心结论
- 结构化表格
- Evidence or reference links
- 过期规则
- 待补缺口

Update rules:

- One Pages and knowledge docs are the source of truth for dynamic knowledge.
- Human edits in the current source document take precedence over AI drafts, local snapshots, historical chat context, and previous generated versions.
- Document titles and sections may change. Load by URL or Context Index instead of old titles.
- Before iterating an existing document, read the latest source document and use it as the merge base.
- Skills can write only after the user confirms the target document, target location, patch content, and Context Index impact.
- Apply incremental patches only. Do not overwrite or rewrite the full owner-maintained document.
- If the Owner deleted a section, do not restore it automatically. Treat the current source structure as canonical and provide optional suggestions separately.
- If changing human-edited content, provide a diff, rationale, evidence, impact scope, and confirmation status. When uncertain, ask for confirmation instead of writing.
- After writing, read back and report the actual changed location, timestamp, skipped items, and remaining owner-confirmation questions.

Recommended first-batch doc types are registered in Context Registry / Index:

- Context Index / Registry
- Planning Pack
- PRD Review Standard
- `[One Page] Domain Name`
- Personal Log
- PRD Template
- Judge Criteria
- Style Context
