# PM Agent OS Start Here

这是一页给团队 PM 的入口说明。

## 1. 先理解一句话

PM Agent OS 不是“让 AI 帮你写 PRD”，而是：

> 让需求从一个模糊想法，经过 Context 加载、Agent Loop、人工确认、PRD 生成、评审检查和知识回流，变成可评审、可执行、可沉淀的产品工作流。

## 2. 你可以从哪里开始

如果你是第一次使用：

1. 阅读 `docs/pm-agent-os-user-guide.md`；
2. 找到团队的 Context Registry / Context Index；
3. 找到你负责模块的 One Page；
4. 用 Bot / AgentBuddy / CLI 对 `pm-agent` 发起需求；
5. 不要直接要求写完整 PRD，先让 Agent 输出 P0 待确认问题。

## 3. 一句话启动模板

```text
这是一个 <模块> 相关需求：<一句话诉求>
业务文档：<飞书链接>

请按 PM Agent OS 流程推进：
1. 读取 Context Registry / Context Index；
2. 加载必要上下文；
3. 创建或更新 Workflow State；
4. 先执行 Clarify Gate，输出 P0 待确认问题和 Review Queue；
5. Clarify Gate 通过后生成 PRD；
6. 调用 Judge 判断是否可评审；
7. 评审或实验后生成 Knowledge Feedback。
```

## 4. 团队需要维护哪些文档

| 文档 | 模板 | 负责人 |
| --- | --- | --- |
| Context Registry / Index | `templates/context-registry.md` | PM Agent OS Owner |
| `[One Page] Domain Name` | 团队自有 One Page | Module PM Owner |
| Review Queue | `templates/review-queue.md` | PM Agent OS Owner / PM |
| Workflow State | `templates/workflow-state.md` | Agent / PM |
| Knowledge Feedback Log | `templates/knowledge-feedback.md` | Module PM Owner |

## 5. 本地快速创建需求状态包

```bash
python3 scripts/new_requirement_workspace.py \
  --id REQ-20260621-001 \
  --title "需求标题" \
  --requester "PM" \
  --module "Music Agent" \
  --scenario "CapCut Sound FX" \
  --source-url "https://example.com"
```

生成的状态包包含：

- `01-requirement-intake.md`
- `02-workflow-state.md`
- `03-review-queue.md`
- `04-knowledge-feedback.md`

## 6. 核心 Skill 怎么用

| 你要做什么 | 优先使用 |
| --- | --- |
| 不知道该怎么推进一个需求 | `pm-agent` |
| 判断该加载哪些上下文 | `mcs-context-loader` |
| 读取飞书富内容 | `feishu-doc-understanding` |
| 写 Music Agent PRD | `music-agent-prd`，但必须先通过 Clarify Gate |
| 判断 PRD 是否可评审 | `mcs-prd-review-judge` |
| 从 PRD/实验/复盘沉淀知识 | `pm-knowledge-distiller` |
| 确认后更新 One Page | `one-page-maintainer` |

## 7. 最重要的边界

- 飞书文档是当前事实源；
- Skill 不保存会变化的业务事实；
- P0 缺口进入 Review Queue；
- 每次需求推进都要更新 Workflow State；
- 写回知识库前必须先给 Patch Proposal；
- Owner 确认后才写回。
