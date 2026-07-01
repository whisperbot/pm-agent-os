# Music Agent Assets for PM Agent OS

状态：local migration draft
更新时间：2026-06-24
用途：把旧 `materials/` 中的 Music Agent 材料整理成当前 PM Agent 技能链路可加载的资产包。
来源路径说明：本文中的旧材料路径均相对于 `/Users/bytedance/Documents/PM Agent OS/`，不是相对于本目录。

> 重要：本目录是本地整理稿，不是最终事实源。正式运行时仍应优先读取飞书 Context Index / `[One Page] Music Agent` / Personal Log 的最新版本。本目录用于迁移、对齐结构、回归测试和准备写回 proposal。

## 1. 为什么需要这个资产包

旧资料已经覆盖 Music Agent 能力建设，以及 CapCut、Short Drama、Live、AutoCut 等场景，但它们分散在 `materials/` 目录里，和新版 PM Agent OS 的 Skill 边界没有完全对齐。

本资产包按当前 PM Agent 的工作方式重组：

```text
mcs-context-loader
  -> music-agent-one-page
  -> scenario-packs
  -> music-agent-personal-log
  -> music-agent-prd
  -> mcs-prd-review-judge
  -> pm-knowledge-distiller / one-page-maintainer
```

## 2. 资产清单

| 资产 | 文件 | 服务的 Skill / 阶段 | 用途 |
| --- | --- | --- | --- |
| Context Registry | `context-registry.md` | `mcs-context-loader` | 根据需求类型决定加载哪些 Music Agent 上下文 |
| One Page | `music-agent-one-page.md` | `music-agent-prd`, `mcs-prd-review-judge` | 定义 Music Agent、能力地图、场景地图、必填信息和缺口 |
| Scenario Packs | `scenario-packs.md` | `mcs-context-loader`, `music-agent-prd` | CapCut、Live、Short Drama、AutoCut 的场景差异 |
| Personal Log | `music-agent-personal-log.md` | `pm-knowledge-distiller`, `one-page-maintainer` | 历史案例、过程信息、反例、复盘线索；稳定结论应回写 One Page |
| Judge / Feedback | `judge-and-knowledge-feedback.md` | `mcs-prd-review-judge`, `pm-knowledge-distiller`, `one-page-maintainer` | 可评审标准、知识沉淀目标和写回计划 |
| Source Manifest | `source-manifest.md` | all | 记录本资产包和原始材料之间的映射，防止知识无来源 |

## 3. 推荐加载顺序

### 写 Music Agent PRD

1. 读取 `context-registry.md`，识别任务模式、场景和必加载上下文。
2. 读取 `music-agent-one-page.md`，获得模块定义、能力边界和必填信息。
3. 按场景读取 `scenario-packs.md` 的对应章节。
4. 按需读取 `music-agent-personal-log.md`，只作为历史案例和反例参考，不作为稳定事实源。
5. 调用 `music-agent-prd` 执行 Clarify Gate；P0 信息不足时只输出 Requirement Brief / P0 问题。
6. Clarify Gate 通过后生成 PRD / 方案，再调用 `mcs-prd-review-judge` 做 Maker / Checker 分离。

### 做知识沉淀

1. 用 `feishu-doc-understanding` 读取源 PRD / 实验 / 评论 / 图片 / Sheet。
2. 用 `pm-knowledge-distiller` 对照本资产包和当前飞书 One Page，生成 patch proposal。
3. 用 `one-page-maintainer` 在 Owner 确认后写回飞书，不整篇覆盖。

## 4. 主要来源

| 来源类型 | 原始路径 |
| --- | --- |
| Module Pack | `materials/modules/20260608-Music-Agent-Module-Pack-v0.1.md` |
| Module Knowledge Base | `materials/modules/音乐AI应用-Music-Agent-模块知识库-v0.5.md` |
| Domain Pack | `materials/agentbuddy/llm_packs/20260609-Music-Agent-Domain-Pack-LLM-Version.md` |
| Legacy Casebook Source | `materials/agentbuddy/llm_packs/20260609-Music-Agent-PRD-Casebook-LLM-Version.md` |
| Context Registry | `materials/context/20260608-Music-Agent-Context-Registry-v0.4.md` |
| Planning Pack | `materials/context/20260608-Music-Agent-迭代计划-Planning-Pack-v0.1.md` |
| History Pack | `materials/context/20260608-Music-Agent-项目时间线-History-Pack-v0.1.md` |
| Scenario Matrix | `materials/matrices/20260608-Music-Agent-Scenario-Matrix-v0.2.md` |
| CapCut Scenario | `materials/scenarios/20260608-Music-Agent-CapCut-AI歌单-Scenario-Pack-v0.2.md` |
| Live Scenario | `materials/scenarios/20260608-Music-Agent-LIVE高光片段配乐-Scenario-Pack-v0.1.md` |
| Short Drama Scenario | `materials/scenarios/20260608-Music-Agent-ShortDrama配音配乐-Scenario-Pack-v0.1.md` |

## 5. 当前结论

Music Agent 资产已经可以支撑 4 类需求：

1. 文本音乐分发：CapCut AI 歌单、Sound FX 音效 Tab。
2. 视频配音配乐：AutoCut、Live 高光、Short Drama、未来 Edit Pro。
3. 模块能力建设：Evaluation、Audio Supply、Fusion、Playground、AIGC。
4. 知识反馈：从 PRD、实验和复盘中更新 One Page / Personal Log / Judge Criteria。

仍缺的不是“文档数量”，而是 5 个长期维护型资产：

- Music Agent module-level Data Pack；
- Music Agent module-level Evaluation Pack；
- Music Agent Governance Pack；
- Music Agent Audio Supply Pack；
- Music Agent XFN / RACI Pack。
