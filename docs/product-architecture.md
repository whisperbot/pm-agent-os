# PM Agent OS Product Architecture

## 1. 一句话定位

PM Agent OS 是一个模块化 PM Agent 工作流系统，可以接入任意文档系统、Skill 平台和对话入口，帮助产品团队把需求工作从经验驱动升级为 Context 驱动。

它不是：

- 不是新的文档系统；
- 不是新的 SkillHub；
- 不是新的 Bot 平台；
- 不是单纯的 PRD 生成器。

它是：

> 连接团队知识、Agent Runtime、Skill 平台和人类决策的 Workflow Control Layer。

## 2. 产品主骨架

```text
Context Management → Workflow Orchestration → Knowledge Feedback
```

这三块分别回答：

| 模块 | 回答的问题 | 当前实现 |
| --- | --- | --- |
| Context Management | Agent 应该相信哪些知识？这些知识由谁维护？是否过期？ | Context Registry / Feishu Context Index |
| Workflow Orchestration | 一个需求现在在哪一步？谁要补什么？下一步是什么？ | Workflow State + Review Queue + pm-agent |
| Knowledge Feedback | 一次需求结束后，哪些经验要沉淀回团队知识库？ | Knowledge Feedback Log + Distiller + Maintainer |

## 3. 模块化适配器

PM Agent OS 不绑定具体平台。每一层都通过 Adapter 替换。

| Adapter | 抽象能力 | MCS 当前选择 | 可替换对象 |
| --- | --- | --- | --- |
| Interaction Adapter | 用户在哪里提需求、对话、确认 | Bot / AgentBuddy / CLI / 飞书 | Slack、Teams、Web、IDE |
| Document Adapter | 知识文档在哪里维护 | Feishu | Markdown、DingTalk、Notion、Confluence、Google Docs |
| Skill Adapter | Skill 在哪里安装、分发、更新 | AgentBuddy | SkillHub、ClawHub、自建平台 |
| Data Adapter | 数据和实验从哪里读 | Libra / TEA / SQL / 看板链接 | Amplitude、Looker、BigQuery、内部 BI |
| State Store | 工作流状态存在哪里 | 飞书/Markdown 文档型状态表 | 数据库、Airtable、Jira、Linear |

## 4. Context Management

### 4.1 Context Registry / Index

Context Registry 是 PM Agent OS 的上下文路由表，不保存业务事实正文，只保存正式知识源的索引和治理信息。

它至少维护：

- Context ID；
- 文档类型；
- URL；
- Owner；
- 适用模块；
- 适用任务；
- Always-On / On-Demand；
- 过期规则；
- 当前状态；
- 读取方式；
- 写回策略。

Schema：`schemas/context-registry.schema.json`
模板：`templates/context-registry.md`

### 4.2 Human Edit Precedence

Context Management 的最高优先级规则是：

> 人在正式文档中的编辑，高于 AI 初稿、历史对话、本地快照、memory 和 Skill 旧说明。

因此，任何 Agent 在更新既有文档前都必须：

1. 读取当前源文档；
2. 把当前源文档作为 merge base；
3. 只生成增量 patch proposal；
4. 对会修改人工编辑内容的变更，标记理由、证据、影响范围和确认状态；
5. 没有明确把握或权限时，进入 Review Queue，而不是直接写回。

这条规则适用于所有 PM Agent OS 管理的文档：One Page、PRD、`[AI]` Planning Pack、Review Standard、Context Index、Personal Log、Style Context 和 Knowledge Feedback Log。

### 4.3 Always-On Context

默认应在多数任务中加载：

- Planning Pack；
- `[One Page] Domain Name`；
- PRD Template；
- Review Standard；
- Judge Criteria。

### 4.4 On-Demand Context

按任务触发加载：

- Style Context；
- Data Insights；
- Personal Log；
- Experiment Report；
- Project Review；
- Personal / Team Logs。

## 5. Workflow Orchestration

Workflow Orchestration 是 PM Agent OS 的核心产品能力。

它不只是调用 Skill，而是记录和推进一个需求的完整状态。

### 5.1 Agent Loop

```text
Load Context
  → Execute Skill
  → Judge Result
  → Ask Human if Needed
  → Update State
  → Continue / Stop
```

Agent Loop 不是全自动循环。它包含 Human-in-the-loop：

- 价值和优先级需要 PM / Team Lead 确认；
- 领域边界和 One Page 更新需要 PM Owner 确认；
- 数据和实验需要 Data Owner 确认；
- 合规、版权、地区策略需要对应 Owner 确认；
- 写回知识库必须是 Patch Proposal + Owner 确认。

### 5.2 工作模式

| 模式 | 作用 | 典型输出 |
| --- | --- | --- |
| Clarify | 把模糊需求变成结构化问题/需求 | Requirement Brief、P0 Questions |
| Explore | 做机会分析、方案对比、价值判断 | Strategy Suggestions、Scope Options |
| Create | Clarify Gate 通过后生成 PRD、方案、评审材料 | PRD v1.0、Review Package |
| Learn | 从需求、评审、实验中抽取知识 | One Page Patch、Skill Backlog |

### 5.3 Workflow State

Workflow State 是单个需求的状态记录。它回答：

- 当前需求在哪个阶段？
- 当前状态是什么？
- 加载了哪些 Context？
- 调用了哪些 Skill？
- 产出了哪些文档？
- 当前谁阻塞？
- 下一步是什么？

Schema：`schemas/workflow-state.schema.json`
模板：`templates/workflow-state.md`
示例：`examples/capcut-sound-fx-workflow-state.md`

### 5.4 Review Queue

Review Queue 是所有需要人介入事项的列表。它回答：

- 谁需要补信息？
- 这个问题为什么阻断？
- 需要补到哪个产物的哪个章节？
- 当前是否已经回答？
- 是否已经被确认？

Schema：`schemas/review-queue.schema.json`
模板：`templates/review-queue.md`
示例：`examples/review-queue.example.md`

## 6. Runtime Capability Layer

Runtime Capability 是 Agent 运行时调用的能力组件。Skill 是当前实现形式。

| Runtime Capability | 当前资产 | 作用 |
| --- | --- | --- |
| Signal Intake | `pm-signal-inbox` | 读取群聊、`@我`、会议纪要、邮件和评论，提取可推进的 PM Signal |
| Loader | `mcs-context-loader` | 读取 Context Registry / Index，选择上下文 |
| Document Understanding | `feishu-doc-understanding` | 读取/写回飞书富内容，保留表格、图片、画板、引用 |
| Writer | `music-agent-prd` | 先执行 Clarify Gate，再生成领域 PRD / 方案 / 评审材料 |
| Judge | `mcs-prd-review-judge` | 判断 PRD 是否可评审，输出 P0/P1 缺口 |
| Distiller | `pm-knowledge-distiller` | 从 PRD/实验/复盘中抽取知识 |
| Maintainer | `one-page-maintainer` | 生成并确认知识库局部更新 |
| Orchestrator | `agents/pm-agent.md` | Agent tab 入口负责团队使用入口和工作流编排；不作为 Skill tab 资产发布 |

## 7. Runtime Contract Layer

`agents/pm-agent.md` 是自然语言入口说明，适合 PM 和 Agent 阅读，但它不是强约束 runtime。

因此 PM Agent OS 增加一层 contract：

| 层级 | 文件 | 作用 |
| --- | --- | --- |
| Agent Prompt | `agents/pm-agent.md` | 描述工作流、模式、输出顺序和使用入口 |
| Contract | `agents/pm-agent.contract.yaml` | 机器可检查的阶段、Skill 路由、Human Gate、输出和写回规则 |
| Validator | `scripts/validate_pm_agent_os.py` | 校验 Skill、Agent、contract、schema、template、golden cases；发布前可用 `--require-dist` 额外检查上传包 |
| Golden Cases | `examples/golden-cases/` | 用真实场景回归测试 contract 是否足够约束 Agent 行为 |

原则：

- Markdown 说明可以变得易读，但关键约束必须进入 contract；
- contract 只硬化必要规则，不把所有 PM 主观判断都机器化；
- validator 是仓库级质量门禁，不属于 `pm-agent` 运行时本体；
- golden cases 必须覆盖坏情况，而不只是展示理想输出。
- AgentBuddy Agent 包当前只允许一个 `.md` 文件，因此 contract 不随 Agent zip 分发；它通过仓库校验和 `pm-agent.md` 中的 Runtime Contract 摘要发挥约束作用。
- API key / token / 登录态这类运行依赖必须在调用前或失败时显式暴露；缺失时要告诉用户影响的能力和补齐方式，不能静默跳过相关上下文。
- 面向普通 PM 的 AgentBuddy clone 路径必须自包含：运行必需规则要写进 `pm-agent.md` 或 packaged `SKILL.md`，repo-only schema/template/contract 只能作为维护者校验资产，不能成为本地启动硬依赖。

## 8. Output 与 Feedback Signals

### Output

PM Agent 当次工作直接产物：

- Requirement Brief；
- Clarify Gate 通过后的 PRD v1.0；
- Strategy Suggestions；
- Review Package；
- Execution Decision；
- One Page Patch Proposal。

### Feedback Signals

需求评审、实验和上线后产生的外部结果：

- Libra Report；
- Review Comments；
- Project Review；
- Launch Note；
- Data Analysis；
- QA / Incident Notes。

## 9. Knowledge Feedback

Knowledge Feedback 把 Output 和 Feedback Signals 沉淀成团队资产。

它至少输出：

- One Page Patch Proposal；
- Personal Log 更新建议；
- Review Standard / Judge Criteria 更新建议；
- Style Context 更新建议；
- Skill Improvement Backlog。

Schema：`schemas/knowledge-feedback.schema.json`
模板：`templates/knowledge-feedback.md`
示例：`examples/knowledge-feedback-log.example.md`

## 9. MVP 实现策略

第一阶段不需要数据库。

| 产品能力 | MVP 方式 | 后续可升级 |
| --- | --- | --- |
| Context Registry | 飞书文档 / Markdown 表格 | 数据库 + 后台管理 |
| Workflow State | 每个需求一份状态文档 | 状态机服务 |
| Review Queue | 飞书表格 / 文档章节 | Web Queue / 通知系统 |
| Knowledge Feedback | Patch Proposal 文档 | 自动 diff + 审批流 |
| Skill Lifecycle | AgentBuddy | 内置 Skill Registry 或外部平台 |

## 10. 团队接入清单

一个新团队接入 PM Agent OS 时，至少需要准备：

1. Context Registry；
2. Planning Pack；
3. 至少一个 `[One Page] Domain Name`；
4. PRD Template；
5. Review Standard；
6. Review Queue；
7. 一个真实需求作为 showcase；
8. 已安装的核心 Skill；
9. 一个 Owner 负责 Context Registry 和写回治理。

准备完成后，团队可以用自己的 Bot / CLI / AgentBuddy 入口触发 `pm-agent`，不需要切换到新的产品页面。
