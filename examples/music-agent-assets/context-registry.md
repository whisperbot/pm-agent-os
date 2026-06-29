# Music Agent Context Registry

状态：local migration draft
更新时间：2026-06-24
服务 Skill：`mcs-context-loader`
来源路径说明：本文中的旧材料路径均相对于 `/Users/bytedance/Documents/PM Agent OS/`。

> 运行原则：本 Registry 是本地迁移稿。正式 PM Agent 运行时，应优先读取飞书 Context Index 中登记的 URL；如果飞书和本地草案冲突，以飞书为准。

## 1. Registry Meta

| 字段 | 内容 |
| --- | --- |
| Registry ID | `music-agent-context-registry-local-draft` |
| Module | 音乐 AI 应用 / Music Agent |
| Owner | Music Agent PM Owner / 杨雯榆 |
| Maintainer | PM Agent OS Owner + Music Agent PM Owner |
| Document Adapter | Feishu-first，本地 Markdown 为迁移快照 |
| Update Cadence | Owner update + per PRD review / experiment / launch retrospective |

## 2. Always-On Context

| Context ID | 类型 | 名称 | 当前本地路径 | Owner | 适用场景 | 状态 | 写回策略 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `music-agent-one-page` | One Page | `[One Page] Music Agent` | `examples/music-agent-assets/music-agent-one-page.md` | Music Agent PM Owner | all Music Agent | draft | confirmed_patch |
| `music-agent-personal-log` | Personal Log | Music Agent Personal Log | `examples/music-agent-assets/music-agent-personal-log.md` | Music Agent PM Owner | 历史案例、反例、复盘线索 | draft | confirmed_patch |
| `music-agent-scenario-packs` | Scenario Packs | Music Agent Scenario Packs | `examples/music-agent-assets/scenario-packs.md` | Scenario PM Owners | scenario-specific | draft | confirmed_patch |
| `music-agent-judge-feedback` | Judge / Feedback | Judge Criteria and Knowledge Feedback | `examples/music-agent-assets/judge-and-knowledge-feedback.md` | Team Lead / PM Owner | judge / learn | draft | owner_only |
| `music-agent-source-manifest` | Evidence Map | Music Agent Source Manifest | `examples/music-agent-assets/source-manifest.md` | PM Agent OS Owner + Music Agent PM Owner | migration / writeback / audit | draft | confirmed_patch |
| `mcs-planning-pack` | Planning Pack | MCS Q OKR / 重点方向 | Feishu Context Index 指向 | Team Lead | all | external | owner_only |
| `mcs-prd-template` | PRD Template | PRD Template LLM Version | Feishu Context Index 指向 | Team PM Owner | all | external | owner_only |
| `mcs-review-standard` | Review Standard | MCS PRD Review Standard | Feishu Context Index 指向 | Team Lead | all | external | owner_only |

## 3. On-Demand Context

| Context ID | 类型 | 名称 | 当前本地路径 | 触发条件 | 状态 |
| --- | --- | --- | --- | --- | --- |
| `music-agent-planning` | Planning Pack | Music Agent 迭代计划 | `materials/context/20260608-Music-Agent-迭代计划-Planning-Pack-v0.1.md` | 模块规划、视频配音配乐、AIGC、评测、Playground | source snapshot |
| `music-agent-history` | History Pack | Music Agent 项目时间线 | `materials/context/20260608-Music-Agent-项目时间线-History-Pack-v0.1.md` | Roadmap、路径依赖、优先级、长期能力建设 | source snapshot |
| `music-agent-scenario-matrix` | Scenario Matrix | Music Agent 场景矩阵 | `materials/matrices/20260608-Music-Agent-Scenario-Matrix-v0.2.md` | 跨场景对比、场景识别、能力复用判断 | source snapshot |
| `capcut-ai-playlist-data` | Data Pack | CapCut AI 歌单 Data Pack | `materials/context/20260608-CapCut-AI歌单-Data-Pack-v0.1.md` | Libra / TEA / 实验 / 指标判断 | source snapshot |
| `capcut-ai-playlist-evaluation` | Evaluation Pack | CapCut AI 歌单 Evaluation Pack | `materials/context/20260608-CapCut-AI歌单-Evaluation-Pack-v0.1.md` | 离线、在线、行为归因和上线判断 | source snapshot |
| `capcut-ai-playlist-governance` | Governance Pack | CapCut AI 歌单 Governance Pack | `materials/context/20260608-CapCut-AI歌单-Governance-Pack-v0.1.md` | 免费/付费、版权、地区、商业化、XFN | source snapshot |
| `capcut-ai-playlist-engineering` | Engineering Pack | CapCut AI 歌单 Engineering Pack | `materials/context/20260608-CapCut-AI歌单-Engineering-Pack-v0.1.md` | 配置、TCC、回滚、监控、自动开发边界 | source snapshot |
| `autocut-prd-template` | PRD Template | AutoCut Music Agent PRD 模板 | `materials/templates/20260607-AutoCut-Music-Agent-PRD模板-v0.1.md` | AutoCut / MAE / 视频配乐 / 选段 / 卡点 | source snapshot |
| `capcut-soundfx-prd-v1` | Generated PRD | CapCut Sound FX PRD v1.0 | `materials/prd/generated/20260609-CapCut-SoundEffect-AI歌单-PRD-v1.0.md` | Sound FX Tab 复用 AI 歌单能力 | generated snapshot |

## 4. Trigger Rules

| 触发条件 | 必加载 | 追加加载 |
| --- | --- | --- |
| `Music Agent` / 音乐 AI / 配音配乐 | One Page、Scenario Packs | Planning、History、Personal Log |
| `CapCut` + AI 歌单 / 歌单召回 / TT 热度 / 本地化 | CapCut Scenario | Data、Evaluation、Governance、Engineering、Personal Log |
| `Sound FX` / 音效 Tab / 音效供给 | CapCut Scenario、Sound FX Case | Governance、Engineering、Data |
| `AutoCut` / MAE / 智能配乐 / 选段 / 卡点 | One Page、AutoCut Template、AutoCut Case | Evaluation、Audio Supply、Engineering |
| `Live` / 高光片段 / 发布 VV / UniQA | Live Scenario | Planning、Evaluation、Governance |
| `Short Drama` / 短剧 / Content Provider / SmartClip | Short Drama Scenario | Audio Supply、Evaluation、Governance、XFN |
| `AIGC` / Video2Audio / non-vocal / AIGC Prompt | Planning、History、One Page | Governance、Audio Supply、Cost |
| `评测` / LLM judge / GSB / NPS / badcase | One Page、Personal Log | Evaluation Pack / Data Pack |
| `上线` / 回滚 / 配置 / 自动开发 | Scenario Pack、Engineering Pack | Review Standard、Judge Criteria |

## 5. Context Health

| 检查项 | 当前状态 | 说明 |
| --- | --- | --- |
| Owner | partial | 领域 Owner 已知，但 Data/Eval/Governance/Audio Supply/XFN Owner 待补 |
| Feishu source | partial | 新项目示例中有 Feishu URL，但本地旧材料需要由 Owner 确认是否同步回飞书 |
| Scenario coverage | partial | CapCut / AutoCut / Live / Short Drama 已覆盖；Edit Pro / Web Creation / AIGC 供给待补 |
| Data/Eval/Governance | partial | CapCut 完整度较高，模块级统一包仍缺 |
| Write policy | ready | 默认 patch proposal + Owner 确认，不直接覆盖 |
