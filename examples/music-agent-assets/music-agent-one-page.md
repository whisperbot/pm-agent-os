# [One Page] Music Agent

状态：local migration draft
更新时间：2026-06-24
服务 Skill：`music-agent-prd`、`mcs-prd-review-judge`、`pm-knowledge-distiller`

> 事实源规则：本文件整理自旧本地材料。后续正式使用时，应以飞书 `[One Page] Music Agent` 的最新人工编辑版本为准。本文件可作为写回 proposal 或回归测试输入。

## 1. 一句话定义

Music Agent 是面向 TikTok、CapCut、Live、Short Drama、AutoCut 等创作和分发场景的音乐智能应用能力。它不是单点推荐能力，而是围绕视频/文本理解、音乐/音效召回或生成、排序、选段、音视频融合、质量评测、场景治理和结果封装的一组可复用能力。

## 2. 模块边界

### In Scope

| 范围 | 说明 |
| --- | --- |
| 文本音乐分发 | 基于歌单描述、标签、地区、热度、免费/付费策略生成和更新音乐/音效列表 |
| 视频配音配乐 | 基于视频、剧情、分镜、垂类、地区等上下文生成 Music Instruction，并返回配乐/音效候选 |
| 成片链路能力 | 配乐、音效、选段、卡点、融合、结果包装 |
| 质量评测 | LLM judge、底线评测、人工评测、GSB、NPS、线上实验和 badcase 闭环 |
| 场景治理 | 版权、地区、黄反、AIGC、商业化、一个视频多个音乐音效组合风险 |
| 知识沉淀 | 从 PRD、实验、复盘和评审中更新 One Page / Personal Log / Judge Criteria |

### Out of Scope

| 范围 | 原因 |
| --- | --- |
| 法务最终审批 | Agent 只能暴露问题和 Owner，不能替代 Legal 决策 |
| 算法训练细节 | PRD 只定义产品目标、输入输出、评测和边界 |
| 业务战略最终裁决 | Agent 可以辅助价值论证，但老板/业务负责人仍做最终判断 |
| 研发排期承诺 | Agent 可以判断信息是否足够和自动开发边界，不决定排期 |

## 3. 场景地图

| 场景 | 核心模态 | Music Agent 角色 | 当前状态 |
| --- | --- | --- | --- |
| AutoCut Agent 配乐 / 音效 | 视频创作上下文 + 文本 instruction | 编排、候选池、推荐、选段、卡点、结果包装 | 已有多篇 PRD 蒸馏和模板 |
| CapCut AI 歌单 | 文本 / 标签 / 配置 | 文本歌单召回、排序、质量校验、运营配置和实验支持 | 已有 v1/v3/回溯蒸馏，最完整 showcase |
| Sound FX 音效 Tab | 文本 / 标签 / 音效供给 | 将 AI 歌单能力复用到音效 Tab 自动更新 | 已跑通 PRD case |
| TikTok Live 高光配乐 | 视频/抽帧 + 垂类 context | 过滤、视频理解、Instruction、配乐搜推、LLM judge | 已有 Scenario Pack |
| Short Drama 配音配乐 | 完整视频 + 分镜文本 + 剧情 context | 输入封装、分段理解、top3 候选、物料库、导出包 | 已有 Scenario Pack |
| TikTok Edit Pro 配音配乐 | 编辑器上下文 + 用户操作 | 待抽象 | 待补 PRD 样本 |
| Web Creation / Playground | 上传视频 + 检索/生成音频 | 体验、对比、反馈、质量评测 | 已在规划中出现，待独立 Pack |
| AIGC 音乐/音效供给 | Video Caption -> AIGC Prompt | 扩充供给、补足长尾、探索生成式推荐 | 规划中，合规边界待确认 |

## 4. 能力地图

| 能力域 | 说明 | 相关场景 |
| --- | --- | --- |
| Context Runtime | 动态加载视频、文本、垂类、地区、剧情、运营策略、用户和历史上下文 | 全部 |
| Scenario Gate | 判断是否进入 Music Agent 链路，过滤已配乐、黄反、版权不可用、低价值内容 | AutoCut / Live / Short Drama |
| Multimodal Comprehension | 理解画面、节奏、情绪、剧情、台词和垂类，生成 Summary | AutoCut / Live / Short Drama |
| Text / Playlist Understanding | 将自然语义描述、标签组合、地区、热度转为召回条件 | CapCut / Sound FX |
| Music Instruction Generation | 将视频或文本上下文转成音乐检索/生成指令 | AutoCut / Live / Short Drama |
| Audio Supply | 管理版权音乐、copyright-free、hot 曲库、AIGC non-vocal、音效供给 | 全部 |
| Retrieval & Ranking | MusicRec、文本召回、tag mapping、热度排序、相关性排序 | 全部 |
| Segment & Timing | 处理选段、卡点、多段配乐和起止时间 | AutoCut / Short Drama |
| Audio / Video Fusion | 音频剪辑、响度、混音、淡入淡出、音画对齐、导出 | AutoCut / Short Drama / Web Creation |
| Quality Evaluation | LLM judge、底线评测、主观评测、线上实验、NPS、GSB | 全部 |
| Output Protocol | clip_id、MusicInfo、Segment、top3、导出包、失败原因 | 全部 |
| Governance | 版权、地区、黄反、AIGC、商业化、多个音乐音效组合风险 | 全部 |
| Observability & Badcase | 监控链路质量、失败原因、用户采纳和 badcase | 全部 |

## 5. PRD 必填信息

### 视频配音配乐类

| 信息 | 必填原因 |
| --- | --- |
| 场景类型和视频时长 | 1min-、1min+、Live 高光、短剧、PGC 链路不同 |
| 是否需要配乐判断 | 避免对已配乐、黄反、低价值或不适合内容误处理 |
| 业务 context 输入协议 | Music Instruction 质量高度依赖上游 context |
| 分段策略 | 长视频、短剧和多段配乐必须处理全局一致性 |
| 音频供给口径 | 版权音乐、全曲授权、copyright-free、hot、AIGC、音效口径不同 |
| 音视频融合能力 | 没有融合能力时，配乐结果不能进入真实生产链路 |
| 质量评测 | 至少包含底线评测、主观评测和线上实验中的组合 |
| 输出协议 | 返回音频、视频、候选、分段、导出包还是任务状态 |
| 合规边界 | 版权、地区、黄反、AIGC、一个视频多个音乐音效必须明确 |

### 文本音乐分发类

| 信息 | 必填原因 |
| --- | --- |
| 文本输入 | 歌单描述、Tab 内容原则、标签组合、地区和运营策略决定召回 |
| 曲库范围 | 需要明确可用曲库、clip/song 粒度、免费/付费池 |
| 召回和排序目标 | 需要说明相关性、热度、导出、商业化、本地化之间的取舍 |
| 业务配置 | bytemusic/TCC/运营后台配置、优先级和人工干预 |
| 评测闭环 | 离线评分 / GSB / 准召 + 在线 AB |
| 治理边界 | 版权、地区、免费/付费、Marketing 特例、人工强插 |
| 数据归因 | 区分结构变化、排序质量、渠道挤占和大盘新增 |

## 6. 已验证结论

| 场景 | 结论 |
| --- | --- |
| CapCut AI 歌单 v1 | AI 歌单替代人工可行，展现、试听、使用、导出链路均正向 |
| CapCut AI 歌单 v3 | 免费结构优化 + TT 热度 / 本地化排序提升歌单使用、歌单导出和总音乐导出，建议推全 |
| CapCut AI 歌单回溯 | AI 托管将更新频率从 2 次/周提升到 1 次/日，支持自然语义/标签召回和强插置顶 |
| Sound FX Case | 文本音乐分发能力可复用到音效 Tab，但需要补齐标签规则、供给、评测、发布和回滚 |
| Live / Short Drama | 需求形态从文本歌单扩展到视频配音配乐，需要更强 Gate、Multimodal、Output Protocol 和 Governance |

## 7. 当前关键缺口

| 缺口 | 影响 | 建议归属 |
| --- | --- | --- |
| Module-level Data Pack | 跨场景指标口径、看板、SQL、实验结论不统一 | DS / PM Owner |
| Module-level Evaluation Pack | 不同场景离线评测、LLM judge、GSB、NPS 难以统一判断 | QA / PM Owner |
| Module-level Governance Pack | 版权、地区、黄反、AIGC、商业化规则需要统一 | Legal / PM Owner |
| Audio Supply Pack | 曲库、copyright-free、hot、全曲授权、AIGC non-vocal、音效口径分散 | OP / PM Owner |
| XFN / RACI Pack | 跨业务 PM、MCS、RD、算法、DS、QA、Legal 分工需要稳定化 | PM Owner |
| Audio / Video Fusion | 影响视频配音配乐结果进入真实生产链路 | RD / Capability Owner |
| Edit Pro Scenario Pack | 端上高级编辑器场景上下文不足 | Scenario PM |

## 8. 使用规则

当需求命中 Music Agent，PM Agent 应：

1. 先用 `mcs-context-loader` 读取 Context Registry。
2. 加载本 One Page 和对应 Scenario Pack。
3. 如果进入 PRD 生成，优先加载 PRD Template；Personal Log 只在需要历史案例或反例时按需加载。
4. 如果进入评审，加载 Review Standard、Judge Criteria 和本 One Page。
5. 如果产生新知识，使用 `pm-knowledge-distiller` 输出 patch proposal，不直接写回。
