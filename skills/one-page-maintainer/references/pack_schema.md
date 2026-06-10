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
- Document titles and sections may change. Load by URL or Context Index instead of old titles.
- Skills can write only after the user confirms the target document, target location, patch content, and Context Index impact.
- Apply incremental patches only. Do not overwrite or rewrite the full owner-maintained document.
- If the Owner deleted a section, do not restore it automatically. Treat the current source structure as canonical and provide optional suggestions separately.
- After writing, read back and report the actual changed location, timestamp, skipped items, and remaining owner-confirmation questions.

Recommended first-batch docs:

- Context Index: `<TEAM_CONTEXT_INDEX_URL>`
- Planning Pack: `<PLANNING_PACK_URL>`
- PRD Review Standard: `<PRD_REVIEW_STANDARD_URL>`
- Module One Page: `<MODULE_ONE_PAGE_URL>`
- PRD Casebook: `<PRD_CASEBOOK_URL>`
- PRD Template: `<PRD_TEMPLATE_URL>`
