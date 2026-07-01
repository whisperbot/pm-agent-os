# Context Registry / Index Reference

This reference is a local pointer only. Runtime facts must be read from the current Context Registry / Feishu Context Index.

## Current MCS Entry

- MCS Context Index - LLM Version: https://www.feishu.cn/docx/Gwtodr1zLoDJwjx8f18mCCzYyxg

## Source-of-truth Rule

- Read this Feishu entry at runtime when task context depends on current packs, owners, links, staleness, or tool routing.
- If this local reference conflicts with the Feishu Context Index, the Feishu Context Index wins.
- Document titles and sections may change. Load by URL / token, not stale names.

## Product Contract

The Context Registry should identify:

- Context ID
- Type
- Name
- URL
- Owner
- Load policy: always_on / on_demand / manual_only / deprecated
- Applicable modules
- Applicable tasks
- Freshness rule
- Current status
- Read adapter
- Write policy

Canonical schema:

- `schemas/context-registry.schema.json`

MVP document template:

- `templates/context-registry.md`

## Current Core Document Types

Always-On examples:

- Planning Pack
- One Page (`[One Page] Domain Name`)
- PRD Template
- PRD Review Standard
- Judge Criteria

On-Demand examples:

- Style Context
- Personal Log
- Data Insights
- Experiment Report
- Project Review
- Personal / Team Logs

## Current MCS Links

These are convenience pointers. Runtime should still read Context Index first.

- MCS Planning Pack: https://www.feishu.cn/docx/FzoydIJMao9Z10xmVaCmRlV1yRQ
- MCS PRD Review Standard: https://www.feishu.cn/docx/I7X7dPuKhoabmLxqZezm77VzyBc
- PRD Template LLM Version: https://www.feishu.cn/docx/Lu1sd7nDqoKpQ3xVm0QmijsLyDb
- Judge Criteria — Music Agent: https://bytedance.my.larkoffice.com/docx/AbQbdqreZoGM4fxF6RGmilkDyzg
- `[One Page] Music Agent`: https://bytedance.my.larkoffice.com/docx/GtW4dfeVUoyUakxLtmemHZqYyVd
- Style Context — 王保泰: https://bytedance.my.larkoffice.com/docx/T3tJdWC2foGY0jxbKq0m5CdHyKv
- Music Agent Personal Log: https://www.feishu.cn/docx/Kotzd2FkOo5O06x6juDmfhMqyaf
