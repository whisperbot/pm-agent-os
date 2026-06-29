# Music Agent Personal Log

状态：local migration draft
更新时间：2026-06-24
服务 Skill：`pm-knowledge-distiller`、`one-page-maintainer`

> 本文件由旧 Music Agent 历史案例归档转换而来。它不再作为核心上下文直接驱动 PRD 生成，而是作为 Personal Log / 历史案例日志，用于保留需求过程、历史决策、反例和复盘线索。稳定结论应沉淀到 `[One Page] Music Agent`，评审标准应沉淀到 Review Standard 或 Judge Criteria。原始材料见 `materials/prd/raw/`、`materials/prd/distilled/` 和 `materials/prd/generated/`。

## 1. Log Index

| Case ID | 场景 | 类型 | 状态 | 可复用价值 |
| --- | --- | --- | --- | --- |
| `case-capcut-ai-playlist-v1` | CapCut AI 歌单 | 文本音乐分发 | 已实验 | 验证 AI 歌单替代人工可行 |
| `case-capcut-ai-playlist-v3` | CapCut AI 歌单 | 召回 / 排序优化 | 已实验 | 验证免费结构、TT 热度、本地化排序收益 |
| `case-capcut-soundfx-tab` | Sound FX 音效 Tab | 文本音乐分发复用 | PRD v1.0 | 复用 AI 歌单能力到音效 Tab |
| `case-autocut-music-agent` | AutoCut | 视频配乐 | 多版本 PRD | 视频理解、Instruction、选段、卡点能力沉淀 |
| `case-live-highlight-bgm` | TikTok Live | 批量视频配乐 | 场景 PRD | Gate、垂类 context、多模态和 LLM judge |
| `case-short-drama-audio` | Short Drama | 生产工具配音配乐 | 场景 PRD | 分段配乐、top3 候选、版权物料库、导出包 |

## 2. CapCut AI 歌单 v1

| 维度 | 结论 |
| --- | --- |
| 问题 | 人工歌单维护更新慢、成本高、效果不可持续 |
| 目标 | 用 AI 歌单替代人工选曲，在效果不下降的前提下提效，并提升歌单点导率、歌曲点击/使用/导出 |
| 输入 | 歌单描述、标签组合、CapCut 可用曲库、免费/付费数据、clip/song 元数据、理解标签、历史使用数据 |
| 方案 | tag mapping、歌单召回、clip-summary 召回、多标签融合、相关性和热度加权 |
| 评测 | 与运营选曲歌单做 topN GSB，GSB 持平或正向后实验 |
| 结果 | 展现、试听、使用、导出链路均正向；点导率显著提升 |
| 启发 | 文本歌单召回能力可作为 Music Agent 的可复用分支 |

## 3. CapCut AI 歌单 v3

| 维度 | 结论 |
| --- | --- |
| 问题 | v1/v2 后仍存在标签口径窄、付费歌占比影响导出、本地化不足、热度来源单一 |
| 目标 | 提升歌单内歌曲试听、使用和导出；离线评测从 2.23 到 2.5 |
| 方案 | 放宽标签口径、降低通用歌单付费比例、引入 TT 热度和本地化排序 |
| 实验 | v0 对照、v1 降付费比例、v2 本地化/TT 热度、v3 完整策略 |
| 结果 | v3 音乐使用渗透-歌单、音乐导出渗透-歌单、总音乐导出均显著正向 |
| 启发 | PRD 需要区分结构优化、排序质量、渠道挤占和大盘新增 |

## 4. CapCut Sound FX 音效 Tab

| 维度 | 结论 |
| --- | --- |
| 问题 | Sound FX Tab 靠人工维护，付费素材分发慢，用户筛选效率低 |
| 范围 | Global 方案设计，RoW 先实验，依据 RoW 结论推全 |
| 方案 | 用标签规则自动生成 Tab 音效候选，T+1 更新，过滤排序后自动发布 |
| 数据 | 展现 360w、点击 192w、导出 102w；关注 Tab 点击渗透、Tab 导出渗透、音效付费渗透 |
| 评测 | LLM 自动评估 + 人工评估 + 业务 review；准召率 85%+ |
| 治理 | CapCut OP 产出标签规则，MCS OP review；不要求逐次 OP 审核后发布，保留回滚 |
| 启发 | 文本音乐分发能力可复用到音效，但音效供给、版权地区、付费比例和回滚更关键 |

## 5. AutoCut Music Agent

| 维度 | 结论 |
| --- | --- |
| 类型 | 视频配乐 / 音效 / 选段 / 卡点 |
| 核心对象 | 视频、剪辑意图、Music Instruction、候选音乐、选段、卡点、成片 |
| 必填信息 | 视频时长、输入 context、是否需要配乐判断、候选池、选段策略、融合能力、评测方式 |
| 评测重点 | 音乐推荐可用率、音乐选段可用率、卡点评测、整体通过率 |
| 启发 | 视频配乐 PRD 不能只写召回，必须写清理解、候选、选段、融合和评测闭环 |

## 6. Live 高光片段配乐

| 维度 | 结论 |
| --- | --- |
| 类型 | 批量视频消费优化 |
| 核心问题 | 是否应该给高光片段配乐，以及如何在批量链路中保障质量 |
| 关键能力 | 业务过滤、垂类 context、多模态/抽帧理解、LLM judge、结果封装 |
| 关键风险 | 黄反过滤、已配乐过滤、失败原因、批量处理成本 |
| 启发 | Live 类需求必须有 Scenario Gate 和失败原因协议 |

## 7. Short Drama 配音配乐

| 维度 | 结论 |
| --- | --- |
| 类型 | 生产工具提效 |
| 核心问题 | 内容供应商 / 创作者需要按剧情分段获得配音配乐候选 |
| 关键能力 | 输入封装、剧情分段、top3 音频候选、版权物料库、导出包 |
| 关键风险 | 长视频全局一致性、版权库可用性、CP 使用链路、展示方式 |
| 启发 | 生产工具类 PRD 必须写清输入协议、输出包、人工选择和版权物料边界 |

## 8. 通用反例

| 反例 | 为什么不好 | 应改成 |
| --- | --- | --- |
| 只有“提升音乐推荐质量” | 没有场景、用户、指标、评测和供给边界 | 明确场景、用户链路、目标指标、评测和候选池 |
| 只写“接入 Music Agent 能力” | 不说明复用哪个能力、输入输出和业务链路 | 指明复用 Context Runtime / Instruction / Retrieval / Evaluation 等能力 |
| 只写“LLM 自动评估” | 不说明样本、阈值、人工校验和 badcase | 补充样本集、阈值、人工抽检、badcase 分类和准入标准 |
| 只写“版权待确认” | 不说明是否阻断上线、哪些地区受影响、Owner 是谁 | 明确地区、曲库、使用边界、Legal/版权 Owner 和是否 P0 |
| 每个章节都套同样表格 | 文档像模板填空，不像可评审 PRD | 关键方案用流程/列表，数据和责任用表格 |

## 9. Personal Log 更新规则

| 触发 | 更新内容 |
| --- | --- |
| 新 PRD 正式评审 | 增加 case summary、可复用结构、P0 阻断项 |
| 实验上线或推全 | 更新结果、指标、护栏和可复用结论 |
| 评审失败 | 增加反例和 Judge 回归样本 |
| 新场景接入 | 增加 Scenario Pack 和 Case Index |
