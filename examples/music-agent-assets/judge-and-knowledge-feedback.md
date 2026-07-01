# Music Agent Judge and Knowledge Feedback

状态：local migration draft
更新时间：2026-06-24
服务 Skill：`mcs-prd-review-judge`、`pm-knowledge-distiller`、`one-page-maintainer`

## 1. Reviewability Judge

Music Agent PRD 可评审，不等于格式完整；必须能让 PM、RD、算法、DS、OP、QA、Legal 进入真实讨论。

| 检查项 | 通过标准 |
| --- | --- |
| 场景分型 | 能识别需求属于成片链路、文本分发、批量消费优化、生产工具提效或模块规划 |
| Context 完整 | 明确视频、文本、业务 context、地区、垂类、剧情、用户/运营策略 |
| Gate 清晰 | 明确哪些内容不进入 Music Agent 链路，谁负责口径 |
| Instruction 清晰 | 明确如何从输入生成 Music Instruction，是否可追踪和评测 |
| 供给清晰 | 明确版权库、AIGC、音效、地区授权和候选规模 |
| 召回/排序清晰 | 明确相关性、热度、本地化、商业化、人工干预之间的取舍 |
| 融合清晰 | 明确音频剪辑、响度、混音、淡入淡出、导出格式 |
| 评测清晰 | 至少包含离线通过率/偏好胜率/LLM judge/NPS/线上业务指标中的组合 |
| 价值清晰 | 能说明对 VV、SD、CV、发布、导出、生产效率或 NPS 的影响 |
| 合规清晰 | 版权、地区、黄反、AIGC、多个音乐音效组合风险明确 |
| Owner 清晰 | PM、业务、RD、算法、DS、QA、Legal 的职责明确 |

## 2. Scenario-specific P0 Blockers

| 场景 | P0 阻断项 |
| --- | --- |
| CapCut AI 歌单 | Libra/TEA 证据不可追溯；免费/付费/地区/Marketing 规则不清；排序目标和护栏冲突 |
| Sound FX 音效 Tab | 标签规则 Owner 不清；音效供给和版权地区过滤不清；准召评测缺样本/阈值；回滚机制缺失 |
| AutoCut | 只写召回不写选段/卡点/融合；候选池和失败原因缺失；整体通过率无法评测 |
| Live 高光 | 黄反过滤、已配乐过滤、垂类规则、批量成本、结果封装任一不清 |
| Short Drama | user prompt 协议、分段 schema、版权物料库、导出包、CP 采纳数据任一不清 |
| 模块规划 | 不对齐 Roadmap；不说明路径依赖；没有 Evaluation / Audio Supply / Fusion / Governance 的建设目标 |

## 3. Value / OKR Judge

| 价值类型 | 判断问题 |
| --- | --- |
| 用户价值 | 是否降低创作者/CP/运营筛选、剪辑、维护成本？ |
| 业务价值 | 是否提升 VV、SD、CV、发布、导出、使用、完播、NPS 等指标？ |
| 运营效率 | 是否减少人工配置、人工选曲、人工审核或外部剪辑成本？ |
| 能力复用 | 是否沉淀 Context Runtime、Instruction、Evaluation、Audio Supply、Fusion 等共用能力？ |
| 战略对齐 | 是否对齐 Music Agent Roadmap：Agentic、AIGC、Playground、SOTA、多模态模型？ |

## 4. Knowledge Feedback Targets

当 PRD、实验或复盘产生新知识时，按以下目标写回：

| 新知识类型 | 目标资产 | 写回方式 |
| --- | --- | --- |
| 模块定义、能力边界、稳定结论 | `[One Page] Music Agent` | `pm-knowledge-distiller` 生成 patch proposal，Owner 确认后 `one-page-maintainer` 写回 |
| 新场景背景、输入输出、指标、风险 | Scenario Pack | 新增或更新对应场景章节 |
| 典型 PRD / 实验 / 复盘 | Personal Log | 增加历史记录、可复用启发和反例；稳定结论再进入 One Page |
| 可评审标准变化 | Judge Criteria / Review Standard | Team Lead 确认后更新 |
| 指标、看板、实验结论 | Data / Evaluation Pack | DS/PM Owner 确认后更新 |
| 版权、地区、合规、AIGC 规则 | Governance Pack | Legal/版权 Owner 确认后更新 |
| XFN 分工 | XFN / RACI Pack | PM Owner 确认后更新 |

## 5. Missing Asset Backlog

| 缺口资产 | 优先级 | 为什么需要 | 建议 Owner |
| --- | --- | --- | --- |
| Music Agent Data Pack | P0 | 跨场景指标口径、看板、Libra/TEA/SQL 不统一，影响价值判断 | DS + PM Owner |
| Music Agent Evaluation Pack | P0 | 视频配乐主观性强，必须统一离线/主观/线上评测和 badcase | QA + PM Owner |
| Music Agent Governance Pack | P0 | 版权、地区、黄反、AIGC、商业化是上线门槛 | Legal/版权 + PM Owner |
| Music Agent Audio Supply Pack | P1 | 曲库、copyright-free、hot、全曲授权、AIGC non-vocal、音效供给分散 | OP + PM Owner |
| Music Agent XFN / RACI Pack | P1 | 跨 TikTok、CapCut、Live、Short Drama、MCS 协作复杂 | PM Owner |
| Edit Pro Scenario Pack | P1 | 端上高级编辑器场景尚无完整 PRD 范式 | Scenario PM |
| Web Creation / Playground Scenario Pack | P1 | 规划中高频出现，但缺独立资产 | PM Owner |

## 6. Write-back Policy

| 规则 | 说明 |
| --- | --- |
| Feishu first | 飞书 One Page / Personal Log / Context Index 是最终事实源 |
| Human edit priority | 人在飞书中的编辑优先级高于本地草案、旧材料和 AI 生成版本 |
| Proposal first | 默认输出 patch proposal，不直接写回 |
| Local draft role | 本目录是迁移草案，可用于准备飞书写回、回归测试和新 PM 学习 |
| Evidence required | 每条长期结论必须能追溯到原始 PRD、实验、复盘或 Owner 确认 |
| No full overwrite | 写回时只能局部增量更新，不整篇覆盖 Owner 文档 |

## 7. Suggested Next Patches

| Target | Patch | Evidence |
| --- | --- | --- |
| `[One Page] Music Agent` | 补齐场景地图、能力地图、PRD 必填信息、当前缺口 | Module Pack、Domain Pack、模块知识库 v0.5 |
| Music Agent Personal Log | 纳入 CapCut、Sound FX、AutoCut、Live、Short Drama 六个历史 case | Legacy case archive |
| Context Index | 登记 Scenario Packs、Data/Eval/Governance/Engineering Packs 和缺口资产 | Context Registry v0.4 |
| Review Standard | 增加 Music Agent 场景化 Judge 增量 | Domain Pack、Personal Log、Scenario Packs |
