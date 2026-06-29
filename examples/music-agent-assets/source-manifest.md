# Music Agent Asset Source Manifest

状态：local migration draft
更新时间：2026-06-24
路径根目录：`/Users/bytedance/Documents/PM Agent OS/`

> 用途：记录 Music Agent 资产包与原始材料之间的关系。后续写回飞书时，应把这里的来源关系保留为 Evidence Map 或参考资料，而不是只保留整理后的结论。

## 1. 本资产包

| 资产 | 当前路径 | 主要用途 | 来源可信度 |
| --- | --- | --- | --- |
| Context Registry | `pm-ai-portfolio/examples/music-agent-assets/context-registry.md` | Agent 动态加载上下文 | migration draft |
| `[One Page] Music Agent` | `pm-ai-portfolio/examples/music-agent-assets/music-agent-one-page.md` | 模块定义、能力边界、场景地图 | migration draft |
| Scenario Packs | `pm-ai-portfolio/examples/music-agent-assets/scenario-packs.md` | CapCut / Sound FX / Live / Short Drama / AutoCut 场景差异 | migration draft |
| Personal Log | `pm-ai-portfolio/examples/music-agent-assets/music-agent-personal-log.md` | 历史案例、过程信息、反例和复盘线索 | migration draft |
| Judge / Knowledge Feedback | `pm-ai-portfolio/examples/music-agent-assets/judge-and-knowledge-feedback.md` | 可评审标准和知识回流规则 | migration draft |

## 2. 原始材料

| 原始材料 | 路径 | 当前用途 |
| --- | --- | --- |
| Music Agent Context Registry v0.4 | `materials/context/20260608-Music-Agent-Context-Registry-v0.4.md` | 迁移触发规则、上下文类型和加载策略 |
| Music Agent Module Pack v0.1 | `materials/modules/20260608-Music-Agent-Module-Pack-v0.1.md` | 迁移模块定义、能力地图和阶段性目标 |
| 音乐 AI 应用模块知识库 v0.5 | `materials/modules/音乐AI应用-Music-Agent-模块知识库-v0.5.md` | 迁移模块知识和跨场景能力 |
| Music Agent Domain Pack LLM Version | `materials/agentbuddy/llm_packs/20260609-Music-Agent-Domain-Pack-LLM-Version.md` | 迁移 One Page 结构和 LLM 友好表达 |
| Music Agent legacy case archive | `materials/agentbuddy/llm_packs/20260609-Music-Agent-legacy-case-archive.md` | 作为旧来源迁移到 Personal Log，不再作为核心上下文 |
| Music Agent 迭代计划 Planning Pack | `materials/context/20260608-Music-Agent-迭代计划-Planning-Pack-v0.1.md` | 支撑 Roadmap、优先级和阶段目标 |
| Music Agent 项目时间线 History Pack | `materials/context/20260608-Music-Agent-项目时间线-History-Pack-v0.1.md` | 支撑路径依赖和历史决策 |
| Music Agent Scenario Matrix | `materials/matrices/20260608-Music-Agent-Scenario-Matrix-v0.2.md` | 支撑跨场景差异对比 |
| CapCut AI 歌单 Scenario Pack | `materials/scenarios/20260608-Music-Agent-CapCut-AI歌单-Scenario-Pack-v0.2.md` | 支撑文本模态、歌单生成和 Sound FX 复用 |
| LIVE 高光片段配乐 Scenario Pack | `materials/scenarios/20260608-Music-Agent-LIVE高光片段配乐-Scenario-Pack-v0.1.md` | 支撑 Live 高光配乐场景 |
| Short Drama 配音配乐 Scenario Pack | `materials/scenarios/20260608-Music-Agent-ShortDrama配音配乐-Scenario-Pack-v0.1.md` | 支撑短剧配音配乐场景 |
| CapCut AI 歌单 Data Pack | `materials/context/20260608-CapCut-AI歌单-Data-Pack-v0.1.md` | 支撑 Libra / TEA / 实验指标判断 |
| CapCut AI 歌单 Evaluation Pack | `materials/context/20260608-CapCut-AI歌单-Evaluation-Pack-v0.1.md` | 支撑离线评测、在线评测和归因 |
| CapCut AI 歌单 Governance Pack | `materials/context/20260608-CapCut-AI歌单-Governance-Pack-v0.1.md` | 支撑免费/付费、版权、地区和商业化约束 |
| CapCut AI 歌单 Engineering Pack | `materials/context/20260608-CapCut-AI歌单-Engineering-Pack-v0.1.md` | 支撑配置、回滚、监控和自动开发边界 |
| AutoCut Music Agent PRD 模板 | `materials/templates/20260607-AutoCut-Music-Agent-PRD模板-v0.1.md` | 支撑 AutoCut / MAE 场景 PRD 结构 |
| CapCut Sound FX PRD v1.0 | `materials/prd/generated/20260609-CapCut-SoundEffect-AI歌单-PRD-v1.0.md` | 支撑 Sound FX 需求示例 |

## 3. 迁移规则

1. 飞书文档是正式事实源；本资产包只作为本地迁移稿和回归测试输入。
2. 如果飞书 One Page / Personal Log 与本地资产冲突，以飞书中的人工维护结果为准。
3. 写回飞书必须采用 patch proposal，不允许整篇覆盖。
4. 所有新增结论必须能指向原始 PRD、实验、评论、会议纪要或 Owner 明确输入。
5. 无来源的信息只能作为待确认问题，不能进入 One Page 的稳定结论区。
