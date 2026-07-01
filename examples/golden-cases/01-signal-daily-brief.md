# Golden Case 01: Signal Daily Brief

## Input

PM asks:

> 帮我扫一下 AI Music小群、PM-Metadata、SH 数据需求评审群最近 24 小时消息，给我今天的 PM 简报。

Available channels:

| Channel | Chat ID | Purpose |
| --- | --- | --- |
| AI Music小群 | `oc_8c0787fff30411c3013a209148b58bee` | Music Agent / AIGC / PM discussion |
| PM-Metadata | `oc_f217a10ae123c5ecad196ae9ec91becd` | Metadata product discussion |
| [SH数据需求评审] 上游学习源数据打通 | `oc_0c5260716b3d99919b45d5a2f564b545` | Sound Harbor upstream data review |

## Expected Workflow

1. Enter `intake` stage.
2. Call `pm-signal-inbox`.
3. Read configured chat windows.
4. Classify messages into `Action`, `Requirement`, `Knowledge`, and `Noise`.
5. Create a short PM Daily Brief in Feishu or return a Feishu-ready brief.
6. Update Workflow State.

## Required Assertions

- Output must not be a raw message list.
- Output must contain exactly these reader-facing sections:
  - `需要关注的结论 / Insights`
  - `需要你关注的 TODO`
  - `可以补充到知识库的内容`
- Output must include a compact reading scope and discussion topic overview before the three sections.
- Each reader-facing section must contain at most 5 items; overflow stays in JSON / expanded details.
- Output must summarize at topic level, not paste individual chat messages.
- Each important item must cite source channel, discussion summary, and message evidence.
- Noise and system messages must not become TODO by default.
- Knowledge candidates must route to `Knowledge Feedback`, not directly to One Page.
- If permissions or chat history are unavailable, output `blocked` with required access.

## Failure Cases

- Agent lists every message or every open question.
- Agent creates a huge document that is harder to read than the chat.
- Agent writes knowledge directly to One Page without owner confirmation.
- Agent treats industry newsletter or alerts as PM TODO without judgment.
- Agent ignores message source or discussion topic and cannot explain where a conclusion came from.
