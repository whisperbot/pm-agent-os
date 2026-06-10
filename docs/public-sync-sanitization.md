# Public Sync Sanitization Notes

This repository contains a public-safe version of the PM Agent OS framework.

## What Is Included

- General PM Agent OS methods and templates.
- Public-safe skill definitions under `skills/`.
- Generic placeholders for team-specific context documents.
- A generic multimodal document-understanding helper that requires environment-provided credentials.

## What Is Excluded

- Internal planning documents, OKRs, PRDs, review notes, and raw Feishu/Lark exports.
- Internal document URLs, dashboards, experiment links, model gateway endpoints, and service names.
- Skill zip packages and local build artifacts.
- Deprecated or internal-only skill drafts.
- API keys, tokens, secret files, and local environment files.

## Public Skill Boundary

The public skills intentionally preserve method, not company-specific knowledge.

- Dynamic knowledge belongs in each team's One Page or knowledge docs.
- Skills should load live context at runtime instead of storing changing facts.
- Any write-back to source docs should be incremental, confirmed before writing, and verified after writing.
- If a source document conflicts with local examples or prior context, the source document wins.

## Placeholder Convention

Use placeholders such as:

- `<TEAM_CONTEXT_INDEX_URL>`
- `<PLANNING_PACK_URL>`
- `<MODULE_ONE_PAGE_URL>`
- `<PRD_REVIEW_STANDARD_URL>`
- `<PRD_CASEBOOK_URL>`
- `<PRD_TEMPLATE_URL>`

Teams adopting this framework should replace these placeholders in their private workspace, not in the public repository.
