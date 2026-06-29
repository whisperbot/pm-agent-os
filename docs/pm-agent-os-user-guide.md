# MCS PM Agent OS 使用说明

> 给第一次接触这套系统的 PM：你可以把它理解成一个“会读团队知识库、会追问、会写 PRD、会做评审前检查、会把经验沉淀回 One Page 的 PM 工作引擎”。

## 1. 它到底是什么

MCS PM Agent OS 不是一个单独的 PRD 生成器，也不是一个 Skill 列表。

它是一套产品工作流控制系统：

```text
Context Management → Workflow Orchestration → Knowledge Feedback
```

一句话：

> 文档系统管知识，Skill 管方法，Agent 管编排，Workflow State 管过程。

当前 MCS 版本使用飞书作为文档系统，使用 AgentBuddy 管理 Skill。后续也可以替换为 Markdown、DingTalk、Notion、Confluence、SkillHub 或其他平台。

## 2. 它能帮 PM 做什么

| 能力 | 说明 | 典型产物 |
| --- | --- | --- |
| 需求澄清 | 把一句话需求变成结构化问题 | Requirement Brief、P0 Questions |
| Context 加载 | 读取 One Page、Planning、Template、Personal Log、数据链接 | Context Loading Plan |
| 机会调研 | 做需求/机会调研、竞品横向分析、赛道和方案对比 | Research Brief、Opportunity Map |
| 方案咨询 | 做机会分析、范围收敛、方案对比、价值判断 | Strategy Suggestions |
| PRD 生成 | 基于领域模板和上下文生成 PRD | PRD v1.0 |
| 可评审性判断 | 独立 Judge 评估是否能进入正式评审 | Review Package |
| 人工确认队列 | 把阻塞问题路由给对应 Owner | Review Queue |
| 知识沉淀 | 把评审、实验、复盘沉淀回 One Page | Knowledge Feedback Log、Patch Proposal |

## 3. 你需要知道的 6 个概念

| 概念 | 你可以怎么理解 | 当前例子 |
| --- | --- | --- |
| Context Registry / Index | 团队正式知识源路由表 | MCS Context Index |
| One Page | 某个模块的长期知识库，命名为 `[One Page] Domain Name` | `[One Page] Music Agent` |
| Workflow State | 一个需求当前在哪一步 | `templates/workflow-state.md` |
| Review Queue | 谁需要补什么、确认什么 | `templates/review-queue.md` |
| Skill | 一种稳定能力或方法 | 写 PRD、评审 PRD、读飞书、蒸馏知识 |
| Agent Loop | 加载上下文、执行 Skill、判断结果、必要时找人确认 | `pm-agent` |

## 4. 最重要规则：Feishu-first

这套系统的事实源永远是飞书，不是本地 Markdown，也不是某个 Skill 里写死的说明。

每次使用 PM Agent OS 时，Agent 应该先做三件事：

1. 读取飞书 Context Registry / Context Index，确认本次任务应该加载哪些知识文档；
2. 用 `feishu-doc-understanding` 理解飞书文档里的正文、表格、图片、画板、嵌入表和引用关系；
3. 再调用 PRD Writer、Review Judge、Knowledge Distiller 等 Skill。

如果本地文件、历史对话、memory、旧 Skill 说明和飞书文档冲突，以飞书文档为准。Skill 只能提供方法，不能私自改写团队知识。

### 4.1 人的编辑优先于 AI

AI 可以生成初稿、整理结构、提出 patch proposal，但**人的飞书编辑优先级永远高于 AI**。

这意味着：

1. 后续迭代同一篇 One Page / PRD / Review Standard / Context Index 时，Agent 必须先读取当前飞书版本；
2. 当前飞书文档中的人工编辑，是下一轮工作的合并基线；
3. AI 上一次生成的版本、本地 Markdown、历史对话、memory、旧 Skill 说明，都不能覆盖人的编辑；
4. 如果 AI 建议修改人已经编辑过的结论、结构、名词或判断，必须说明修改理由、证据、影响范围，并输出变更前后差异；
5. 没有把握时，不直接写回，进入 Review Queue 或请求 Owner 确认。

一句话：

> AI 负责生成和建议，人负责定稿和维护；后续 AI 必须尊重人的定稿。

## 5. 整体架构

```mermaid
flowchart LR
  A["Context Management<br/>Context Registry / Index<br/>Always-On + On-Demand Context"] --> B["Workflow Orchestration<br/>Agent Loop<br/>Clarify / Explore / Create / Learn"]
  B --> C["Knowledge Feedback<br/>Output + Feedback Signals<br/>Patch Proposal + Skill Backlog"]

  B -. "更新" .-> D["Workflow State<br/>当前阶段、状态、Owner、Skill Runs"]
  B -. "路由人工确认" .-> E["Review Queue<br/>P0/P1问题、Owner、状态"]
  C -. "写回前确认" .-> F["One Page / Review Standard / Personal Log"]
```

## 6. 当前入口与 Skill 清单

| 类型 | 名称 | 做什么 | 什么时候用 |
| --- | --- | --- | --- |
| Agent | `pm-agent` | 统一调度 Agent Loop，并维护 Workflow State / Review Queue 输出 | 你不确定该用哪个 Skill 时，直接让它接管 |
| Skill | `pm-signal-inbox` | 从群聊、`@我`、会议纪要、邮件和评论中提取 PM Signal | 消息太多，需要先筛出行动项、需求和知识时 |
| Skill | `mcs-context-loader` | 读 Context Registry / Index，决定需要加载哪些上下文 | 写 PRD、评审 PRD、维护知识库前 |
| Skill | `feishu-doc-understanding` | 把飞书文档、表格、图片、画板理解成结构化内容 | 你给 Agent 飞书链接时 |
| Skill | `product-research-cross-analysis` | 做需求/机会调研、竞品横向分析、赛道与方案对比 | 方向不清、机会不确定、需要先判断是否值得做时 |
| Skill | `music-agent-prd` | 写或升级 Music Agent 相关 PRD | AutoCut、CapCut AI 歌单、Sound FX、Short Drama、Live、Edit Pro |
| Skill | `mcs-prd-review-judge` | 判断 PRD 是否可以正式评审 | PRD 评审前、Agent 生成 PRD 后 |
| Skill | `pm-knowledge-distiller` | 从 PRD/实验/复盘里提炼知识 | 一个领域积累了新材料后 |
| Skill | `one-page-maintainer` | 在确认后增量维护 One Page / Context Index | 要把新知识写回飞书知识库时 |

可选横向能力：

| Skill | 做什么 |
| --- | --- |
| `product-research-cross-analysis` | 做产品、竞品、赛道调研；不是主链路硬依赖 |

## 7. 你日常怎么用

### 场景 A：我有一个新需求，想推进到 PRD

你可以这样发：

```text
这是一个 Music Agent 相关需求：[一句话背景]
业务文档：[飞书链接]
请按 PM Agent OS 流程推进：
1. 读取 Context Registry；
2. 创建/更新 Workflow State；
3. 先输出 P0 待确认问题；
4. 信息足够后生成 PRD；
5. 调用 Judge 判断是否可评审。
```

Agent 会做：

1. 读取 Context Index；
2. 加载最新 `[One Page] Music Agent`、`[AI] MCS Planning Pack`、PRD Template、Style Context；
3. 用 `feishu-doc-understanding` 理解你给的飞书文档；
4. 创建 Workflow State；
5. 输出已知信息、合理假设、P0 待确认问题；
6. 把需要人回答的问题写入 Review Queue；
7. 等信息补齐后生成 PRD；
8. 调用 Judge 判断是否可评审。

### 场景 B：我已经写了 PRD，想知道能不能评审

你可以这样发：

```text
帮我 review 这份 PRD 是否可正式评审：[飞书链接]
重点看价值、范围、数据、评测、合规和 XFN Owner。
请同时输出 Review Queue 更新建议。
```

Agent 会输出：

- 评审状态；
- P0 阻断项；
- P1 风险；
- 最少追问；
- 每个问题应该由谁回答；
- Review Queue Items；
- 下一步动作。

### 场景 C：我有新的实验结论或 PRD，想沉淀到 One Page

你可以这样发：

```text
这是一篇新的 PRD/实验结论：[飞书链接]
请生成 Knowledge Feedback Log：
1. 读取源文档和当前 One Page；
2. 提炼 Output 和 Feedback Signals；
3. 生成 One Page / Personal Log / Review Standard patch proposal；
4. 不要直接写回，先让我确认。
```

Agent 会做：

1. 读取源文档；
2. 读取当前飞书 One Page / Style Context 作为对照；
3. 抽取新术语、指标、决策、冲突和缺口；
4. 给出 One Page 更新建议；
5. 给出 Style Context / Review Standard 更新建议；
6. 等你确认后再写回飞书。

## 8. PM 需要维护什么

PM Agent OS 能不能好用，关键不在 Skill 写得多不多，而在团队知识库和状态表是否被持续维护。

| 资产 | 谁维护 | 维护什么 |
| --- | --- | --- |
| Context Registry / Index | PM Agent OS Owner | 所有知识文档、Skill、Owner、过期规则和工具入口 |
| `[AI]` Planning Pack | Team Lead / PM Lead | 当前 Q 的 OKR、老板关注重点、优先级判断依据；AI 整理但需要人维护 |
| `[One Page] Domain Name` | 模块 PM Owner | 模块定义、边界、长期规划、能力地图、关键结论 |
| Personal Log | 模块 PM Owner / PM Agent | 好 PRD、反例、常见追问、历史决策和过程记录；不作为稳定事实源 |
| PRD Review Standard | Team Lead | 团队对“可评审 PRD”的统一标准 |
| Style Context | 对应 PM / 系统辅助维护 | 不同 PM 的写作结构、数据偏好和表达习惯 |
| Workflow State | PM Agent / PM | 每个需求当前状态、产物、阻塞项 |
| Review Queue | PM Agent OS Owner / PM | 所有待确认问题和责任人 |
| Knowledge Feedback Log | PM Owner | 需求结束后的知识回流和 Skill 迭代建议 |

## 9. 什么情况下不要直接让 Agent 写完整 PRD

下面这些信息缺失时，应该先澄清，不要直接生成评审稿：

- 不知道目标用户是谁；
- 不知道当前问题或业务损失是什么；
- 没有一期范围和不做范围；
- 没有指标基线、口径或实验方案；
- 涉及模型但没有离线评测/人工评估/线上实验关系；
- 涉及音乐版权、地区、AIGC、付费内容但没有治理结论；
- XFN Owner 大量 TBD。

这些缺口应该进入 Review Queue，而不是停留在聊天记录里。

## 10. 安装方式

### 10.1 最短安装

安装整个 MCS PM 空间下的 Skill：

```bash
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest skill add skills.byted.org/mcs/pm -g -y
```

查看可安装 Agent：

```bash
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest agent add skills.byted.org/mcs/pm -l
```

安装 PM Agent：

```bash
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest agent add skills.byted.org/mcs/pm -g -y
```

注意：AgentBuddy 的 Skill tab 和 Agent tab 是两类资产。

- Skill tab 安装的是 `pm-signal-inbox`、`feishu-doc-understanding`、`music-agent-prd`、`mcs-prd-review-judge` 等原子能力；
- Agent tab 安装的是 `pm-agent` 这个团队入口，它负责编排 Context、Skill、Review Queue、Workflow State 和 Knowledge Feedback；
- 如果 Skill 更新了，Agent tab 里的 `pm-agent` 也要同步检查，避免入口说明仍然引用旧版本或旧流程。

### 10.2 本地 AI 工具怎么接

如果你使用 Trae 或 Codex，目标是：

> 从 AgentBuddy clone Skill / Agent 后，本地工具可以直接读取这些能力。

先做启动检查：

```bash
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest whoami --region cn
which lark-cli
python3 --version
```

如果 `whoami` 失败，先登录 AgentBuddy；如果 `lark-cli` 不存在或未登录，飞书读写类能力无法完整运行。

AgentBuddy 全局安装后的 Skill 通常在：

```bash
$HOME/.agents/skills
```

主支持路径：

```bash
# Trae：Skill + Agent 直装
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest skill add skills.byted.org/mcs/pm -a trae --skill '*' -y
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest agent add skills.byted.org/mcs/pm -a trae --agent pm-agent -y

# Codex：Skill 直装；pm-agent.md 作为项目指令 / AGENTS.md 桥接
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest skill add skills.byted.org/mcs/pm -a codex --skill '*' -y
```

Codex bridge：

1. 用 `skill add -a codex` 安装 8 个 Skill；
2. 将 `pm-agent.md` 作为 Codex 项目指令使用，推荐放到项目级 `AGENTS.md` 或本地系统指令；
3. 不要把 `pm-agent` 改装成 Skill，它仍然是 Agent 编排入口。

其他本地 AI 工具不作为主支持路径。需要使用时，手动安装 8 个 Skill，并把 `pm-agent.md` 作为 Agent / System 指令桥接。

运行时依赖：

| 你要做什么 | 需要配置什么 |
| --- | --- |
| 读飞书 PRD / One Page / comments | 飞书登录态和目标文档权限 |
| 理解文档图片、画板、comment 图片 | `MODELHUB_API_KEY` 或 `MODELHUB_API_KEY_FILE` |
| 扫群聊、`@我`、线程 | 飞书消息权限和对应群权限 |
| 创建飞书简报或写回 One Page | 目标目录 / 文档 token 和写权限 |

如果缺少 API key、token、cookie、登录态或权限，Agent 必须先提醒你缺什么、影响哪一步、怎么补齐，不能静默跳过。

## 11. 新 PM 的最短上手路径

1. 先读 Context Registry，知道团队有哪些知识文档。
2. 再读自己负责模块的 One Page。
3. 找 2-3 篇同领域历史 PRD，理解这个领域的写法。
4. 第一次提需求时，把一句话需求、业务文档、数据背景一起发给 Agent。
5. 不要要求 Agent 一步到位写 PRD，先让它输出 P0 待确认问题。
6. PRD 生成后，一定用 `mcs-prd-review-judge` 做评审前检查。
7. 评审结束或实验结束后，用 `pm-knowledge-distiller` 把经验沉淀回 One Page。

## 12. 一句话记住

> PM Agent OS 的价值不是替 PM “代写文档”，而是让 PM 的判断、上下文、评审标准和经验沉淀变成可复用的团队资产。
