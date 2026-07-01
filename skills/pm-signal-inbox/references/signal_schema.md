# Signal Schema

Use this reference when converting chat messages or `@me` messages into PM Agent OS artifacts.

## Signal Object

```json
{
  "signal_id": "sig-YYYYMMDD-HHMMSS-001",
  "category": "action | requirement | knowledge | noise",
  "priority": "P0 | P1 | P2 | P3",
  "source_type": "chat | at_me",
  "source_name": "AI Music小群",
  "chat_id": "oc_xxx",
  "message_id": "om_xxx",
  "thread_id": "omt_xxx",
  "time": "2026-06-23 20:33",
  "sender": "杨苏键",
  "summary": "ModelHub 计费归属需要调整",
  "evidence_link": "https://applink.feishu.cn/...",
  "suggested_workflow": "clarify | explore | create | learn | review_queue | ignore",
  "suggested_owner": "PM / Module Owner / TL / RD / Data / Unknown",
  "target_context": "One Page / Personal Logs / Review Queue / Workflow State / None",
  "write_policy": "proposal_only | no_write | can_write_after_confirmation"
}
```

## Routing Rules

| Category | Suggested Workflow | Target Artifact |
| --- | --- | --- |
| Action | `review_queue` | Review Queue / personal todo |
| Requirement | `clarify` | Requirement Intake / Workflow State |
| Knowledge | `learn` | Knowledge Feedback / One Page Patch Proposal |
| Noise | `ignore` | Digest appendix only |

## Priority Rules

- `P0`: urgent blocker, explicit DDL today, production issue, compliance/legal risk.
- `P1`: direct ask to PM or owner, requirement discussion waiting for confirmation.
- `P2`: useful knowledge, planning context, non-urgent follow-up.
- `P3`: low priority broadcast or weak signal.

## Evidence Rules

- Always keep `message_id` and `evidence_link` when available.
- Keep `thread_id` when thread context was used.
- Do not paste long raw chat history into One Page or Review Queue; use concise summary plus evidence link.
