# PM Agent OS Golden Cases

这些 golden cases 用来验证 `pm-agent.contract.yaml` 是否能约束真实工作流。

它们不是演示文案，而是回归测试样例：每个 case 都应该暴露一类 PM Agent OS 必须处理的问题。

| Case | 验证重点 | 主要 Skill |
| --- | --- | --- |
| `01-signal-daily-brief.md` | 群聊 / @我消息必须先提炼成简报，不能输出消息流水 | `pm-signal-inbox` |
| `02-music-agent-prd.md` | PRD 生成必须先加载 Context，并保留 P0 问题和 Review Queue | `mcs-context-loader`, `feishu-doc-understanding`, `music-agent-prd` |
| `03-review-knowledge-feedback.md` | Maker / Checker 分离，知识写回必须先给 patch proposal | `mcs-prd-review-judge`, `pm-knowledge-distiller`, `one-page-maintainer` |
| `04-missing-api-key.md` | API key / token / 登录态缺失时必须提醒用户，不能静默降级 | `pm-agent`, `feishu-doc-understanding`, `pm-signal-inbox` |

运行原则：

- 每个 case 都必须包含 `Input`、`Expected Workflow`、`Required Assertions` 和 `Failure Cases`。
- 如果 Agent 输出缺少 required assertions，说明 contract 或 prompt 还不够硬。
- 如果 case 中的 Feishu 链接或业务事实与当前飞书文档冲突，以飞书最新内容为准。
