---
name: music-agent-prd
description: "Use when an MCS PM needs to clarify, draft, revise, or upgrade a Music Agent requirement across AutoCut, CapCut AI playlists, Sound FX tabs, Short Drama dubbing/music, TikTok Live highlight music, TikTok Edit Pro, or capability planning. Runs Clarify Gate first; if P0 facts are missing, outputs Requirement Brief and P0 questions instead of PRD. Loads MCS Context Index and the Feishu `[One Page] Music Agent` instead of storing changing domain facts in the skill."
---

# Music Agent PRD

## 在 PM Agent OS 中的定位

本 Skill 是 `Create` 工作模式下的 **领域 Writer**。它先执行 Clarify Gate；P0 信息不足时只输出 Requirement Brief / P0 Questions，P0 信息足够后才把 Music Agent 相关需求写成 PRD / 方案 / 评审材料。它不负责维护最终 Workflow State，也不负责判断自己是否可评审。

外层 `pm-agent` 应在调用本 Skill 前完成：

1. `mcs-context-loader` 读取 Context Registry / Index；
2. `feishu-doc-understanding` 读取业务文档和必要上下文；
3. 创建或更新 Requirement Workflow State；
4. 明确当前任务处于 `clarify / explore / create` 中的哪一阶段。

本 Skill 输出时必须给外层 Agent 提供：

- PRD 或 P0 问题；
- Review Queue Items 建议；
- Workflow State Update 建议；
- 是否需要调用 `mcs-prd-review-judge`。

## 核心功能 // Core Functions

| 功能 | 说明 | 产物 |
| --- | --- | --- |
| Clarify Gate | 写 PRD 前判断 P0 信息是否足够；不足时只输出 Requirement Brief 和 P0 问题 | Clarify Gate Verdict |
| 需求澄清 | 把一句话需求、业务文档或评审讨论变成 Music Agent 场景下的结构化问题 | 已知信息 / 合理假设 / P0 问题 |
| 领域写作 | 基于 `[One Page] Music Agent`、`[AI]` Planning Pack、PRD Template 和按需加载的 Personal Log 生成 PRD / 方案 | PRD v0.x / v1.0 |
| 场景适配 | 区分文本歌单、Sound FX、AutoCut、Short Drama、Live、Edit Pro、能力建设等不同场景 | Scenario-specific PRD |
| 价值论证 | 结合 OKR、用户价值、业务价值、运营效率和能力复用说明为什么做 | Value Section |
| 评测设计 | 设计离线评测、LLM Judge、人工评估、在线实验、badcase 和护栏指标 | Evaluation Plan |
| 缺口路由 | 当事实不足时，不硬写评审稿，而是把 P0 问题交给外层 Agent 进入 Review Queue | Review Queue Items |

一句话：这个 Skill 是 Music Agent 领域 Writer，负责“把上下文写成好 PRD”。但它必须先通过 Clarify Gate；P0 信息不足时只输出澄清产物，不伪装成 PRD。

## 独立使用契约

| 项 | 说明 |
| --- | --- |
| 独立触发 | 用户提出 Music Agent 相关需求，或给 AutoCut / CapCut AI 歌单 / Sound FX / Short Drama / Live / Edit Pro 的业务文档 |
| 最小输入 | 一句话需求或业务文档；运行时读取最新 `[One Page] Music Agent`、Planning Pack、PRD Template，历史案例只按需读 Personal Log |
| 核心产出 | 已知信息、合理假设、P0 问题、PRD v0.x/v1.0、Review Queue Items、Suggested Next Skill |
| 差异化价值 | 领域 Writer，能把 Music Agent 的场景、评测、治理、XFN 和能力复用写进 PRD，而不是通用模板填空 |
| 不依赖项 | 不要求先跑完整 `pm-agent`；只要能读取必要飞书上下文，就可以独立产出 PRD 或阻断问题 |
| 边界 | 不保存动态领域事实、不自判可评审、不直接更新 One Page；生成后建议交给 Judge 检查 |

## 中文说明

这个 Skill 用于生成、改写和升级 Music Agent 相关需求的 PRD。它由 Music Agent PM Owner 维护，负责定义 Music Agent 领域 PRD 的写作方法、必填信息、场景判断和输出结构。

它不内置完整领域知识。Music Agent 的定义、内部对齐名词、能力边界、场景矩阵、评测方法、关联文档和稳定结论都放在飞书 `[One Page] Music Agent` 中，由 PM Owner 持续维护。历史 PRD、反例和过程记录放在 Personal Log 中，只按需参考。

### Feishu One Page 事实源规则

- 飞书 `[One Page] Music Agent` 是 Music Agent 动态知识的事实源。
- Skill、references、历史对话、memory、本地样例和生成结果都不能覆盖 One Page。
- 运行时涉及 Music Agent 定义、名词、能力边界、场景、指标、评测、Owner、结论和缺口时，必须读取最新 One Page。
- 读取任何飞书 URL / wiki / docx / sheet / 白板时，优先调用 `feishu-doc-understanding`，不要用纯文本抓取替代富内容理解。
- One Page 标题和章节可能变化，加载时以固定 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 如果 One Page 与 Skill 内说明或历史上下文冲突，以 One Page 为准，并在输出中标记冲突。
- 如果 PM Owner 删除或改名了 Evidence Map、当前结论、当前缺口、能力地图等章节，不要自动补回或沿用旧结构。
- 本 Skill 生成或修改 PRD，不默认写入 One Page；如发现领域知识需要沉淀，应调用 `one-page-maintainer` 生成增量更新建议。

### 固定依赖

运行前应先通过 `mcs-context-loader` 读取：

- MCS Context Index: https://www.feishu.cn/docx/Gwtodr1zLoDJwjx8f18mCCzYyxg
- `[AI]` MCS Planning Pack: https://www.feishu.cn/docx/FzoydIJMao9Z10xmVaCmRlV1yRQ
- `[One Page] Music Agent`: https://www.feishu.cn/docx/GtW4dfeVUoyUakxLtmemHZqYyVd
- Music Agent Personal Log: https://www.feishu.cn/docx/Kotzd2FkOo5O06x6juDmfhMqyaf
- PRD Template LLM Version: https://www.feishu.cn/docx/Lu1sd7nDqoKpQ3xVm0QmijsLyDb

如输入是飞书富内容文档，先使用 `feishu-doc-understanding` 得到 `Doc Understanding Pack`。读取 Pack 时必须检查 `comments` 和 `extraction_gaps`：comments 里的评审建议、Owner 判断、ID 映射、指标口径和截图附件会直接影响 PRD 方案，不应只读正文。

### 适用场景

- AutoCut Agent 中的配乐 / 音效；
- CapCut AI 歌单、商用歌单、Sound FX 音效 Tab；
- Short Drama 平台中的配音配乐；
- TikTok Live 高光片段配乐；
- TikTok Edit Pro 中的配音配乐；
- Music Agent 能力规划、评测、Playground、AIGC 供给。

### 工作流程

1. **识别需求类型**
   - 文本音乐分发：CapCut AI 歌单、商用歌单、Sound FX Tab；
   - 视频配音配乐：AutoCut、Short Drama、Live 高光、Edit Pro；
   - 模块能力建设：Music Agent 规划、评测、Playground、AIGC 供给；
   - 数据 / 实验分析：Libra、TEA、看板、badcase、质量评测。

2. **加载飞书文档**
   - `[AI]` Planning Pack 用于价值和 OKR 判断；
   - `[One Page] Music Agent` 用于定义、内部名词、能力边界、关联文档和必填信息；
   - Personal Log 只在需要历史 PRD、反例和复盘线索时按需读取；
   - Template 用于输出结构。

3. **做 Clarify Gate / 信息完整性判断**
   - 先输出 `已知信息 / 合理假设 / P0 待确认问题`；
   - P0 缺口未补齐时，不要生成 `PRD v0.x`、`PRD v1.0` 或“可评审 PRD”；
   - 不要用 PRD 标题包装不完整信息；此时产物命名为 `Requirement Brief` / `Clarification Brief`；
   - 每个 P0 问题必须能改变 PRD 结论。

### Clarify Gate 硬规则

以下任一 P0 信息缺失时，本 Skill 必须停留在 `clarify`，只输出 Requirement Brief、P0 Questions 和 Review Queue，不进入 PRD 写作：

| P0 信息 | 说明 |
| --- | --- |
| 用户故事 / 体验链路 | 面向用户体验的需求必须有目标用户、入口、关键操作路径；如果缺截图或界面说明，向 PM 索取 |
| 范围边界 | 国家 / region、业务线、Tab / 场景、一期范围、不做范围 |
| 价值论证 | 用户价值、业务价值、效率价值、能力复用、OKR / 策略关联 |
| 数据与评测 | 现状数据、目标指标、实验方案、离线评测 / 人工评估 / LLM Judge 口径 |
| XFN Owner | PM、业务方、RD、算法、DS、OP、QA、Legal / 合规的责任边界 |
| 风险与回滚 | 版权、地区、模型、内容安全、发布灰度、回滚策略 |

如果用户明确要求“直接写 PRD”，但上述 P0 信息缺失，必须回复：当前不能生成 PRD，只能生成 Clarification Brief；并说明哪些信息会改变 PRD 结论。

4. **完成价值论证**
   - 用户价值；
   - 业务价值；
   - 运营效率；
   - 能力复用；
   - OKR / 老板关注重点对齐。

5. **输出 PRD**
   - 参考 PRD Template LLM Version；
   - 正文聚焦业务问题、用户链路、产品方案、数据、评测、安全、发版和 XFN；
   - 不要把 One Page 原样复制进 PRD。

6. **调用 Judge**
   - 生成后建议使用 `mcs-prd-review-judge` 自检；
   - 如果不可评审，输出 P0 缺口和补齐动作。

### Music Agent PRD 必检

| 类型 | 必检项 |
| --- | --- |
| 文本音乐分发 | 文本输入、曲库范围、召回、排序、免费/付费、地区、运营配置、实验归因 |
| 视频配音配乐 | 视频输入、业务 context、Gate、Music Instruction、候选池、分段、融合、输出协议 |
| 评测 | 离线评测、LLM judge、人工评估、GSB、在线实验、badcase |
| 治理 | 版权、地区、黄反、AIGC、商业化、回滚 |
| XFN | PM、CapCut / TikTok 业务方、RD、算法、DS、OP、QA、Legal |

### 输出模式

| 状态 | 输出 |
| --- | --- |
| 信息不足 | Requirement Brief / Clarification Brief + 已知信息 / 合理假设 / P0 待确认问题；不输出 PRD |
| Clarify Gate 通过但仍有 P1/P2 风险 | PRD v0.x，明确不可评审项 |
| 可评审 | PRD v1.0 / 评审稿 + 自检结果 |
| 改稿 | 按用户指定版本局部修改，并说明改动点 |

### PM Agent OS 附加输出

无论输出 PRD 还是 P0 问题，结尾都要补充：

```markdown
## Review Queue Items

| Item ID | Owner Role | Owner | P级别 | 问题 | 为什么阻断 | 更新到哪里 |
| --- | --- | --- | --- | --- | --- | --- |

## Workflow State Update

| 字段 | 内容 |
| --- | --- |
| Stage | `clarify / explore / create` |
| Status | `ready / waiting_for_human / blocked` |
| Agent Loop Verdict | `pass / iterate / blocked` |
| Next Action | `<next action>` |

## Suggested Next Skill

- `mcs-prd-review-judge` when PRD draft is ready.
- `mcs-context-loader` when required context is missing or stale.
- `pm-knowledge-distiller` only after review / experiment / launch feedback exists.
```

### 禁止事项

- 不要编造 DAU、实验结果、Owner、上线时间或合规结论；
- 不要把所有 Music Agent 场景套同一个模板；
- 不要忽略飞书图片、表格、嵌入 Sheet、画板和 comments；
- 不要在 P0 缺口未补齐时宣称可正式评审；
- 不要在 P0 信息不足时输出 PRD v0.x / v1.0，也不要把 Clarification Brief 命名为 PRD；
- 不要把飞书 One Page 全文复制进 PRD 正文。

## English

This skill drafts, revises, and upgrades PRDs for Music Agent requirements. It does not store changing domain facts. It loads MCS Context Index, `[AI]` Planning Pack, `[One Page] Music Agent`, optional Personal Log, and PRD Template from Feishu.

The Feishu `[One Page] Music Agent` is the source of truth for Music Agent definitions, internal terminology, capability boundaries, scenarios, metrics, evaluation, owners, conclusions, and gaps. Skills, local references, examples, memory, and generated outputs must not override it. Titles and sections may change; load by URL or Context Index. If One Page content conflicts with this skill or prior context, use the One Page and flag the conflict.

Use it for AutoCut music/sound effects, CapCut AI playlists, Sound FX tabs, Short Drama dubbing/music, TikTok Live highlight music, TikTok Edit Pro, and Music Agent capability planning.

If required facts are missing, ask blocking questions first. Do not fabricate a review-ready PRD.
