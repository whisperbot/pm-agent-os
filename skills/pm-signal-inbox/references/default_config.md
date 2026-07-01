# Default Config

Use this reference when the user asks to configure schedules, watched chats, lookback windows, or signal extraction strategy.

## Default Schedule

```json
{
  "timezone": "Asia/Shanghai",
  "schedules": {
    "chat_digest": ["22:00"],
    "at_me_digest": ["10:00", "22:00"]
  },
  "defaults": {
    "lookback_hours": 24,
    "at_me_lookback_hours": 12,
    "page_limit": 5,
    "page_size": 50,
    "expand_threads": true
  },
  "delivery": {
    "primary": "feishu_doc",
    "feishu_doc": {
      "parent_position": "my_library",
      "title_prefix": "PM Daily Brief"
    },
    "mail": {
      "enabled": false
    }
  },
  "watch_chats": [
    {
      "name": "AI Music小群",
      "chat_id": "oc_8c0787fff30411c3013a209148b58bee",
      "enabled": true,
      "tags": ["ai-music", "modelhub", "infra"]
    },
    {
      "name": "PM-Metadata",
      "chat_id": "oc_f217a10ae123c5ecad196ae9ec91becd",
      "enabled": true,
      "tags": ["metadata", "pm", "mcs"]
    },
    {
      "name": "[SH数据需求评审] 上游学习源数据打通",
      "chat_id": "oc_0c5260716b3d99919b45d5a2f564b545",
      "enabled": true,
      "tags": ["sound-harbor", "data", "upstream-learning-source", "review"]
    }
  ],
  "strategy": {
    "demote_broadcasts": true,
    "ignore_deleted": true,
    "output_focus": ["insights", "conclusions", "module_relevance", "todos", "open_questions", "evidence"],
    "noise_keywords": ["@all", "@everyone", "活动", "招募", "产品功能更新"],
    "action_keywords": ["辛苦", "麻烦", "帮忙", "看一下", "确认", "处理", "更新", "提交", "DDL", "阻塞", "风险", "尽快", "是不是", "要不要", "如何", "怎么"],
    "requirement_keywords": ["需求", "PRD", "希望", "支持", "新增", "能力", "接入", "优化", "提个需求"],
    "knowledge_keywords": ["结论", "目前", "后续", "因此", "口径", "成本", "计费", "账单", "PSM", "服务树", "节点", "推账", "modelhub", "实验", "上线", "数据"]
  }
}
```

## Customization Rules

- Default delivery should be Feishu Doc, not Markdown. Markdown is only a local debug artifact; JSON is the machine-readable detail file.
- Email should be treated as an optional notification channel, not the primary carrier, because PM daily briefs need links, follow-up edits, and knowledge-base backfill.
- If the user only provides a chat name, resolve `chat_id` first through Feishu IM search.
- If the user provides `chat_id`, use it directly.
- If the user asks for a daily PM digest, default to `chat_digest` at 22:00 and `at_me_digest` at 10:00/22:00.
- If the user asks for a more frequent inbox, keep lookback windows non-overlapping when the scheduler supports last-run state.
- If the user changes signal strategy, preserve default categories: Action, Requirement, Knowledge, Noise.
- Do not present Signal Inbox as a raw issue list. The default output should prioritize insights, stable conclusions, module relevance, knowledge-backfill value, todos, open questions, and compact evidence.
- The default Markdown output is a short daily brief, not a full audit report. It should answer only three questions: what conclusions/insights matter, what todos need attention, and what can be added to the knowledge base.
- Keep full signal lists, classification details, open questions, workflow state, and evidence appendix in JSON details unless the user explicitly asks for an expanded report.
- Conclusions should be topic-level synthesis, not raw message excerpts. A useful conclusion explains what rule, evaluation caliber, ownership decision, or planning input can be carried forward.
- Industry newsletters should default to observation / Planning context unless they are explicitly tied to current OKR, competitor judgment, compliance strategy, or an active requirement.
- Automated alerts should default to Review Queue / monitoring follow-up and should not be repeated as open questions unless a human message asks for clarification.
