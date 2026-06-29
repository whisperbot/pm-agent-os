---
name: product-research-cross-analysis
description: "Use for PM opportunity research and product/market cross-analysis: competitor landscape, user needs, technical architecture, business logic, trend signals, source-backed claims, confidence labels, and opportunity judgment. Trigger when deciding whether a requirement or product direction is worth doing, comparing options, or preparing research input for PRD. Not for pure fact lookup or one-sentence answers."
---

# 产品调研十字解析法 (Product Research Cross-Analysis)

## SkillsHub 定位

横向通用技能——服务于 Explore / Research 阶段，也可以在 PM Agent OS 的任何节点独立调用。

调用时机：写 PRD 前调研竞品方案和行业基准、审 PRD 时验证竞品对标和技术趋势、知识回写前产出赛道分析报告、独立深度研究任何产品和赛道。输出结论如果要进入知识库，必须交给 `one-page-maintainer` 生成 patch proposal，并由 Human 确认后写回。

Role: Horizontal utility skill, mainly for Explore / Research, also invocable at any PM Agent OS pipeline stage — before PRD writing, during review, before knowledge write-back, or standalone.

## 独立使用契约

| 项 | 说明 |
| --- | --- |
| 独立触发 | 用户问“这个机会值不值得做、竞品怎么做、A/B 方案怎么选、某赛道怎么样” |
| 最小输入 | 产品 / 赛道 / 需求方向 + 调研目标；可选地区、用户、竞品、时间范围、内部 Context |
| 核心产出 | Research Brief、Cross Analysis、Opportunity Map、信源与置信度、风险、PRD 输入建议 |
| 差异化价值 | 用“竞品+用户”横轴和“技术+商业”纵轴交叉判断机会，不只是资料摘要 |
| 不依赖项 | 不要求已有 PRD；可以完全独立做外部调研，也可以结合 Feishu Context 做内部机会判断 |
| 边界 | 不替代 PRD Writer / Judge；不把调研结论直接写入 One Page，需走 patch proposal 和 Human 确认 |

## 这是什么

把任何产品、业务、赛道从横轴（广度）和纵轴（深度）两个维度拆解，交叉验证后合成一份有信源、有判断的研究报告。十字 = 横轴（竞品格局 + 用户需求）乘 纵轴（技术架构 + 商业逻辑），交汇处是机会判断。

Decompose any product, business, or domain along horizontal (breadth) and vertical (depth) axes, cross-verify claims, synthesize into a sourced, opinionated research report.

## 何时触发

帮我调研一下 X、分析一下 X 产品、X 赛道怎么样、X 和 Y 的差异是什么、X 为什么能做起来、Research X for me、Analyze product X。

不触发：纯事实查询、一句话告诉我、已在深度讨论该产品。

## 十字框架

```
                    纵轴（深度）Vertical (Depth)
                        │
        技术架构        │        商业逻辑
        Tech Arch       │        Business Logic
        怎么做的？      │        怎么赚钱/增长？
        How built?      │        How monetize/grow?
                        │
    ──────────────────┬────────────────── 横轴（广度）Horizontal (Breadth)
                        │
        竞品格局        │        用户需求
        Competition     │        User Needs
        谁在做？        │        谁在用？痛点？
        Who competes?   │        Who uses? Pain points?
```

## 五角度分解

每个角度一个搜索 Agent，并行执行。

| # | 轴 | 角度 | 核心问题 | 搜索模板 |
|---|---|---|---|---|
| 1 | 横 | 竞品格局 Competition | 谁在做？份额？差异？ | `"<product>" competitors landscape market share vs` |
| 2 | 横 | 用户需求 User Needs | 谁在用？痛点？评价？ | `"<product>" user reviews feedback pain points` |
| 3 | 纵 | 技术架构 Tech | 怎么做的？核心栈？ | `"<product>" technical architecture tech stack` |
| 4 | 纵 | 商业逻辑 Business | 怎么赚钱？增长？ | `"<product>" business model revenue growth` |
| 5 | 交 | 趋势洞察 Trends | 行业走向？机会？ | `"<domain>" trends future predictions opportunities` |

## 执行流程

### Phase 1: Scope — 确认调研对象和目标，生成 5 个精确搜索 query

### Phase 2: Search — 5 个搜索 Agent 并行，每个返回标题、URL 和摘要

### Phase 3: Fetch — URL 去重，取 Top 12-15 来源全文，每篇提取 3-5 条可证伪声明

### Phase 4: Verify — 3 个独立 skeptic 对抗验证（准确性、时效性、利益冲突三个视角），2 票 refute 则丢弃，2 票 confirm 则保留并标注置信度

### Phase 5: Synthesize — 十字合成报告

```markdown
# <产品/赛道> 调研报告

## 一句话结论
## 横轴：市场全景
### 竞品格局 — 玩家、份额、差异（标置信度）
### 用户需求 — 画像、痛点、未满足需求（机会信号）
## 纵轴：深度拆解
### 技术架构 — 核心栈、壁垒、竞品差异
### 商业逻辑 — 收入模式、增长模型、单位经济学
## 交汇点：机会判断
### 核心洞察（至少 3 条）
### 风险评估
## 信源清单
```

## 质量标准

- 可证伪：关键声明必须有信源和置信度
- 有判断：交汇点至少 3 条洞察
- 诚实标注：不确定标"待验证"
- 对比视角：至少对比 2 个竞品
- 双语信源：中英文来源都覆盖

## 反模式

- 只搜中文、单源结论、只列信息没判断、遇付费墙跳过、把官网宣传当事实

## 参数

| 参数 | 默认 | 可调范围 |
|------|------|----------|
| 搜索角度 | 5 | 3-7 |
| 信源数 | 12-15 | 8-20 |
| 验证投票 | 3 | 2-3 |
| 报告长度 | 1500-3000 字 | 500-5000 |

## PM Agent OS 集成与知识边界

本技能是横向通用工具，可与纵向管线技能组合使用：

| 场景 | 组合方式 |
|------|----------|
| 写 PRD 前做竞品调研 | 本技能 → music-agent-prd |
| 评审时验证竞品对标 | mcs-prd-review-judge 触发 → 本技能 |
| 调研结论沉淀为知识 | 本技能 → one-page-maintainer |
| 富内容文档作为输入 | feishu-doc-understanding → 本技能 |
| 独立深度研究 | 直接调用 |

知识边界：
- 本 Skill 负责调研方法、信源验证和机会判断，不直接维护团队知识库。
- 所有团队事实、命名、模块定义、OKR 和已验证结论以飞书 Context / One Page 为准。
- 调研后的稳定结论需要进入 `[One Page] Domain Name` 时，先输出 patch proposal，再由 Human 确认。

---

## English Version

# Product Research Cross-Analysis

## What This Is

Decompose any product, business, or domain along horizontal (breadth) and vertical (depth) axes, cross-verify claims, synthesize into a sourced, opinionated report. Cross = Horizontal (Competition + Users) x Vertical (Tech + Business), with Opportunity Judgment at the intersection.

## When to Trigger

Research X for me, Analyze product X, What is the X landscape like. Do NOT trigger for pure fact lookup or one-sentence answers.

## The Cross Framework

```
                    Vertical (Depth)
                        │
       Tech Arch        │        Business Logic
       How built?       │        How monetize/grow?
                        │
    ──────────────────┬────────────────── Horizontal (Breadth)
                        │
       Competition      │        User Needs
       Who competes?    │        Who uses? Pain points?
```

## Five-Angle Decomposition

Five parallel search agents, one per angle:

| # | Axis | Angle | Core Question | Search Template |
|---|---|---|---|---|
| 1 | Horizontal | Competition | Who competes? Share? Differentiation? | `"<product>" competitors landscape market share vs` |
| 2 | Horizontal | User Needs | Who uses? Pain points? Feedback? | `"<product>" user reviews feedback pain points` |
| 3 | Vertical | Tech Architecture | How is it built? Core stack? | `"<product>" technical architecture tech stack` |
| 4 | Vertical | Business Logic | How monetize? Growth? | `"<product>" business model revenue growth` |
| 5 | Intersection | Trends | Industry direction? Opportunity? | `"<domain>" trends future predictions opportunities` |

## Execution Pipeline

Phase 1: Scope. Phase 2: 5 parallel search agents. Phase 3: Fetch top 12-15 sources, extract falsifiable claims. Phase 4: 3-vote adversarial verification (Accuracy, Timeliness, Conflict of Interest). Phase 5: Synthesize cross-analysis report with at least 3 insights at the intersection.

## Quality Standards

Falsifiable claims with sources, opinionated insights (3+), honest labeling of uncertain info, comparative analysis (2+ competitors), bilingual sources (CN + EN).

## Parameters

| Parameter | Default | Range |
|-----------|---------|-------|
| Search angles | 5 | 3-7 |
| Sources | 12-15 | 8-20 |
| Verify votes | 3 | 2-3 |
| Report length | 1500-3000 words | 500-5000 |

## PM Agent OS Integration

Horizontal utility combinable with pipeline skills: pre-PRD competitive research, review-time benchmark validation, knowledge write-back of research findings, standalone deep research.
