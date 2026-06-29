# MCS PM Agent OS

MCS PM Agent OS 是一个面向产品团队的模块化 PM Agent 工作流系统。它不是单纯的 PRD 生成器，也不是一组散落的 Skill，而是把团队知识、Agent Loop、Skill 编排、评审队列和知识回流串起来的产品工作引擎。

核心价值：

> 让 PM 的需求工作从经验驱动变成 Context 驱动、可复用、可审计、可沉淀。

## 1. 产品定位

PM Agent OS 可以接入任意文档系统、Skill 平台和交互入口：

| 抽象模块 | 职责 | 当前 MCS 实现 |
| --- | --- | --- |
| Interaction Adapter | 用户在哪里提需求和对话 | Bot / AgentBuddy / CLI / 飞书入口 |
| Document Adapter | 团队知识在哪里维护 | Feishu |
| Skill Adapter | Skill 在哪里安装和分发 | AgentBuddy |
| Context Management | 管理哪些知识是有效上下文 | Context Registry / Context Index |
| Workflow Orchestration | 记录需求状态、推进 Agent Loop、路由人工确认 | 文档型 Workflow State + Review Queue |
| Knowledge Feedback | 把 PRD、评审、实验和复盘结果沉淀回知识库 | Knowledge Feedback Log + One Page Patch |

因此，飞书和 AgentBuddy 是当前实现，不是产品本体。后续可以替换成 Markdown、DingTalk、Notion、Confluence、SkillHub、ClawHub 或其他平台。

## 2. 产品架构

PM Agent OS 按三段式组织：

```text
Context Management → Workflow Orchestration → Knowledge Feedback
```

### Context Management

负责维护团队上下文路由，而不是保存具体业务结论。

- `Context Registry / Index`：登记正式知识源、Owner、过期规则、读取方式和写回策略。
- `Always-On Context`：`[AI]` Planning Pack、`[One Page]`、核心模板、Review Standard。
- `On-Demand Context`：Style Context、Data Insights、Personal Log、实验报告、个人/团队日志。

### Workflow Orchestration

负责把一次需求推进成有状态的 Agent Loop。

```text
Load Context → Execute Skill → Judge Result → Ask Human if Needed → Update State → Continue / Stop
```

工作模式：

- `Clarify`：把模糊需求变成结构化问题/需求。
- `Explore`：机会分析、方案对比、价值判断。
- `Create`：生成 PRD、方案、评审材料。
- `Learn`：从需求、评审、实验中抽取知识。

### Knowledge Feedback

负责把一次需求的产物和反馈信号沉淀成团队资产。

- `Output`：PRD v1.0、产品策略建议、评审包、执行决策。
- `Feedback Signals`：Libra Report、Review Comments、Project Review、上线复盘。
- `Patch Proposal`：One Page、Personal Log、Review Standard、Judge Criteria 的增量更新建议。
- `Skill Improvement Backlog`：把失败案例反哺到 Skill 迭代。

## 3. 当前目录

```text
pm-ai-portfolio/
├── skills/                 # 当前维护的 Skill 源码，Skill 名称保持稳定
│   ├── feishu-doc-understanding/
│   ├── pm-knowledge-distiller/
│   ├── mcs-context-loader/
│   ├── mcs-prd-review-judge/
│   ├── music-agent-prd/
│   ├── one-page-maintainer/
│   ├── pm-signal-inbox/
│   └── product-research-cross-analysis/
├── agents/                 # AgentBuddy Agent tab 的入口定义
│   ├── pm-agent.md
│   └── pm-agent.contract.yaml
├── schemas/                # 产品级数据契约，可映射到飞书/Markdown/数据库
├── templates/              # 文档型数据库模板，可直接复制到飞书
├── examples/               # Music Agent / CapCut Sound FX 示例
├── docs/                   # 团队说明和产品架构文档
├── scripts/                # 仓库级校验和本地工作区生成脚本
└── dist/                   # 上传到 AgentBuddy 的 Skill / Agent zip 包
    ├── skills/
    └── agents/
```

Desktop 工作稿：

- `/Users/bytedance/Desktop/domain-one-page-music-agent.md`
- `/Users/bytedance/Desktop/style-context-wangbaotai.md`
- `/Users/bytedance/Desktop/style-context-yangwenyu.md`
- `/Users/bytedance/Desktop/style-context-heguangshun.md`
- `/Users/bytedance/Desktop/pm-agent-workflow.md`

这些 Desktop 文件只是离线编辑稿或临时快照。正式运行时不能把它们当作知识源；除非用户明确指定“用这个本地文件作为输入材料”，否则一律读取 Context Registry / 飞书 Context Index 指向的最新文档。

## 4. 核心文件

| 文件 | 用途 |
| --- | --- |
| `docs/00-start-here.md` | 团队 PM 的一页式入口 |
| `docs/product-architecture.md` | PM Agent OS 产品架构、模块边界、接入方式 |
| `docs/pm-agent-os-user-guide.md` | 给团队 PM 的使用说明 |
| `agents/pm-agent.md` | AgentBuddy Agent tab 的 PM Agent 入口定义 |
| `agents/pm-agent.contract.yaml` | PM Agent 硬约束契约：阶段、Skill 路由、Human Gate、输出和写回规则 |
| `scripts/validate_pm_agent_os.py` | 仓库级工程校验脚本，不属于 `pm-agent` Agent 包 |
| `schemas/context-registry.schema.json` | Context Registry 数据契约 |
| `schemas/workflow-state.schema.json` | 需求状态机数据契约 |
| `schemas/review-queue.schema.json` | 人工确认队列数据契约 |
| `schemas/knowledge-feedback.schema.json` | 知识回流数据契约 |
| `templates/context-registry.md` | Context Registry 飞书/Markdown 模板 |
| `templates/workflow-state.md` | 单需求 Workflow State 模板 |
| `templates/review-queue.md` | Review Queue 模板 |
| `templates/knowledge-feedback.md` | Knowledge Feedback 模板 |
| `examples/capcut-sound-fx-workflow-state.md` | CapCut Sound FX 示例状态表 |
| `examples/golden-cases/` | PM Agent OS 回归测试样例，验证 contract 是否约束真实工作流 |

## 5. Skill 分层

每个 Skill 都必须可以脱离 `pm-agent` 独立使用。`pm-agent` 只负责把它们编排成完整工作流，不替代 Skill 自身的清晰能力边界。

| Skill | 什么时候单独用 | 差异化价值 | 核心产物 |
| --- | --- | --- | --- |
| `pm-signal-inbox` | 扫群聊、`@我`、项目讨论，生成每日简报 | 把消息流水提炼成 PM 信号，不是罗列聊天记录 | PM Daily Brief、Insights、Todos、Knowledge Candidates |
| `mcs-context-loader` | 一句话需求来了，不知道该读哪些资料 | 上下文路由器，先决定读什么再调用其他 Skill | Context Loading Plan、缺失上下文、下一步 Skill |
| `feishu-doc-understanding` | 读取或写回飞书富文档 | 保留正文、表格、图片、画板、comments 和多模态理解 | Doc Understanding Pack、extraction gaps、飞书文档 |
| `product-research-cross-analysis` | 判断机会是否值得做、竞品怎么做、方案怎么选 | 横轴竞品/用户 x 纵轴技术/商业的机会判断 | Research Brief、Opportunity Map、PRD 输入建议 |
| `music-agent-prd` | 写 Music Agent 领域 PRD 或 P0 问题 | 领域 Writer，覆盖场景、评测、治理、XFN、能力复用 | PRD v0.x/v1.0、P0 Questions、Review Queue Items |
| `mcs-prd-review-judge` | 判断 PRD 能不能进入正式评审 | 独立 Checker，区分格式完整和信息可评审 | Reviewability Verdict、P0/P1 阻断项、Owner 追问 |
| `pm-knowledge-distiller` | 从 PRD/实验/复盘中沉淀知识 | 把项目经验拆成稳定结论、过程记录、风格和评审标准 | Knowledge Feedback Log、Patch Proposals、Skill Backlog |
| `one-page-maintainer` | 新建 One Page 或确认后写回知识库 | 安全写回器，保护人的编辑和源文档事实 | Write-back Confirmation、局部更新、Read-back Result |

`product-research-cross-analysis` 是横向调研 Skill，源码位于 `skills/product-research-cross-analysis/`，发布包位于 `dist/skills/product-research-cross-analysis.zip`。

`pm-agent` 不属于 Skill tab。它是 AgentBuddy Agent tab 的团队入口，源码是 `agents/pm-agent.md`，负责把上面的原子 Skill 编排成完整工作流。

## 6. Feishu-first 运行原则

- Feishu / Context Registry 是动态知识事实源。
- Skill 保存方法，不保存会变化的业务事实。
- 每次运行先读 Context Registry / Context Index，再加载 `[AI]` Planning Pack、`[One Page]`、Template、Review Standard、Personal Log 等最新文档。
- 所有飞书源文档都通过 `feishu-doc-understanding` 理解；不能用纯文本抓取替代，因为表格、图片、画板、嵌入表和引用关系会丢失。
- Maker 和 Checker 分离：写 PRD 的 Skill 不负责判断自己是否可评审。
- 写回知识库前默认先给 patch proposal，除明确授权的低风险格式类任务外不直接覆盖。
- 本地 README、Skill、脚本、Markdown、历史对话和 memory 如果与飞书冲突，以飞书为准，并在输出中标记冲突。

## 7. 团队最短接入路径

1. 复制 `templates/context-registry.md` 到飞书，填好团队的 Context Registry。
2. 复制 `templates/review-queue.md` 到飞书或表格，作为人工确认队列。
3. 为第一个模块维护 One Page，命名为 `[One Page] Domain Name`，例如 `[One Page] Music Agent`。
4. 安装 AgentBuddy Skill。
5. 用一个真实需求创建 `Requirement Workflow State`。
6. 让 `pm-agent` 按 Agent Loop 推进：Intake → Clarify → Explore → Create → Judge → Learn。
7. 评审或实验结束后，用 Knowledge Feedback 模板生成 One Page Patch Proposal。

## 8. AgentBuddy 使用

### 8.1 内部 PM 本地安装

目标：内部 PM 不需要 clone 本仓库，只从 AgentBuddy 安装 Skill 和 Agent，就可以在本地 AI 工具里使用。

前置检查：

```bash
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest whoami --region cn
which lark-cli
python3 --version
```

如果 `whoami` 失败，先登录：

```bash
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest login --region cn
```

安装整个空间下的 Skill 和 PM Agent：

```bash
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest skill add skills.byted.org/mcs/pm -g -y
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest agent add skills.byted.org/mcs/pm -g -y
```

当前 AgentBuddy target 兼容性：

| 资产 | OpenClaw | Trae / Claude Code |
| --- | --- | --- |
| Skill tab | 支持，`skill add` 会安装到 OpenClaw | 支持 |
| Agent tab `pm-agent` | 暂不支持直接 target，需要桥接 `pm-agent.md` | 支持 |

OpenClaw bridge：

1. 先执行上面的 `skill add`，确保 8 个 Skill 安装到 OpenClaw。
2. 用 AgentBuddy 把 `pm-agent.md` 安装到受支持 target，例如 Claude Code：

```bash
npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest agent add skills.byted.org/mcs/pm -a claude-code --agent pm-agent -y
```

3. 将生成的 `pm-agent.md` 作为 OpenClaw 的 Agent / System 指令使用，例如复制到你的 OpenClaw agent 配置或在 OpenClaw 的项目 `AGENTS.md` 中引用。不要把 `pm-agent` 发布或安装成 Skill。

安装后，Skill 通常位于：

```bash
$HOME/.agents/skills
```

OpenClaw 这类本地 AI 工具如果不能直接读取 AgentBuddy 的全局目录，可以把 `$HOME/.agents/skills` 配置为技能目录，或把需要的目录复制到工具自己的 skill path，例如：

```bash
$HOME/.openclaw/skills
$HOME/.openclaw/workspace/skills
```

运行依赖：

| 能力 | 需要什么 | 缺失时行为 |
| --- | --- | --- |
| 读写飞书文档 | `lark-cli` 或本地工具内置飞书连接器；账号有目标文档权限 | 明确提示飞书登录/权限缺失，不宣称已读完整 |
| 理解图片、画板、comment 图片 | `MODELHUB_API_KEY` 或 `MODELHUB_API_KEY_FILE` | 明确提示 key 缺失，输出 degraded / blocked 和 extraction gaps |
| 扫群聊 / `@我` | Feishu/Lark 消息权限和对应会话权限 | 明确提示 chat/message 权限缺失 |
| 创建飞书简报 | 目标目录 token 或默认写入权限 | 明确提示写入目标缺失，改为返回 Feishu-ready Markdown |

建议把 ModelHub key 放在本地文件，并用环境变量引用，不要写进 Skill、飞书文档或聊天记录：

```bash
export MODELHUB_API_KEY_FILE="$HOME/.pm-agent-os/modelhub_api_key"
```

### 8.2 安装、查看与发布

安装整个空间下的 Skill：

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

本仓库里 `agents/pm-agent.md` 是 AgentBuddy Agent tab 的入口定义，负责说明如何编排这些 Skills。不要把 `pm-agent` 发布到 Skill tab。

发布或更新 Skill：

```bash
bytedcli agentbuddy skill publish --path ./skills/<skill-name> --namespace skills.byted.org/mcs/pm
```

发布或更新 Agent tab：

```bash
rm -f dist/agents/pm-agent.zip
(cd agents && zip -r ../dist/agents/pm-agent.zip pm-agent.md)
python3 scripts/validate_pm_agent_os.py --require-dist
JWT=$(npm_config_registry="https://bnpm.byted.org" npx -y agentbuddy@latest get-jwt --region cn | tail -n 1 | tr -d '\r')
curl --location --request PUT "https://skills.byted.org/api/v4/agents/upload/skills.byted.org/mcs/pm/pm-agent" \
  --header "x-jwt-token: ${JWT}" \
  --header "user-agent: agentbuddy-cli/1.1.3" \
  --form "file=@dist/agents/pm-agent.zip;type=application/zip"
```

注意：npm 版 `agentbuddy` 当前只暴露 Agent 安装/搜索命令；Agent 发布需要使用上面的 artifact API。不要把 `pm-agent` 发布到 Skill tab。

AgentBuddy Agent 包当前只允许包含一个 `.md` 文件，因此 `pm-agent.contract.yaml` 不进入 Agent zip。contract 是仓库级质量门禁，由 `scripts/validate_pm_agent_os.py` 检查；关键规则需要同步反映在 `pm-agent.md`。

## 9. 本地工具

验证项目结构：

```bash
python3 scripts/validate_pm_agent_os.py
```

发布前连本地 `dist/` 打包产物一起验证：

```bash
python3 scripts/validate_pm_agent_os.py --require-dist
```

这个脚本是仓库级质量门禁，不属于 `pm-agent` 运行时本体。它会检查：

- 8 个 Skill、Agent 入口、contract、schema、template 和 golden cases 是否齐全；
- README / contract 是否引用当前 Skill；
- Skill 源码结构是否可发布；指定 `--require-dist` 时额外检查本地 AgentBuddy zip 包；
- 是否残留旧命名或本地系统垃圾文件。

为一个新需求生成文档型状态包：

```bash
python3 scripts/new_requirement_workspace.py \
  --id REQ-20260621-001 \
  --title "CapCut Sound FX Tab 接入 AI 歌单能力" \
  --requester "PM" \
  --module "Music Agent" \
  --scenario "CapCut Sound FX" \
  --source-url "https://example.com"
```

生成结果默认位于 `workspace/requirements/<Requirement ID>/`，包括：

- `01-requirement-intake.md`
- `02-workflow-state.md`
- `03-review-queue.md`
- `04-knowledge-feedback.md`

## 10. 当前已知问题

- 当前 Workflow Engine 是文档型 MVP：用 `Workflow State` 和 `Review Queue` 文档代替数据库，尚未实现独立后台服务。
- 当前 Context Registry 的真实内容仍由飞书文档维护，仓库只保存 schema、模板和示例。
- 本地工作稿和飞书正式文档可能存在时间差；运行时必须以飞书 Context Index 和目标飞书文档为准。
