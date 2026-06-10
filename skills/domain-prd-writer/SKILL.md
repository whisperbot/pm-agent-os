---
name: domain-prd-writer
description: "Use when a PM needs to draft, revise, or upgrade a review-ready PRD for a domain-specific AI product requirement. Loads the team's Context Index, Planning Pack, module One Page, PRD Casebook, and PRD Template instead of storing changing domain facts in the skill."
---

# Domain PRD Writer

## 中文说明

这个 Skill 用于生成、改写和升级某个领域内的 PRD。它由对应领域 PM Owner 维护，负责定义该领域 PRD 的写作方法、必填信息、场景判断和输出结构。

它不内置完整领域知识。领域定义、内部对齐名词、能力边界、历史 PRD、场景矩阵、评测方法、关联文档和案例沉淀都应放在团队 One Page / 相关知识文档中，由 PM Owner 持续维护。

### One Page 事实源规则

- 领域 One Page 是动态知识的事实源。
- Skill、references、历史对话、memory、本地样例和生成结果都不能覆盖 One Page。
- 运行时涉及领域定义、名词、能力边界、场景、指标、评测、Owner、结论和缺口时，必须读取最新 One Page。
- One Page 标题和章节可能变化，加载时以固定 URL / Context Index 指向为准，不以旧标题或旧章节名为准。
- 如果 One Page 与 Skill 内说明或历史上下文冲突，以 One Page 为准，并在输出中标记冲突。
- 如果 PM Owner 删除或改名了 Evidence Map、当前结论、当前缺口、能力地图等章节，不要自动补回或沿用旧结构。
- 本 Skill 生成或修改 PRD，不默认写入 One Page；如发现领域知识需要沉淀，应调用 `one-page-maintainer` 生成增量更新建议。

### 固定依赖

运行前应先通过 `pm-context-loader` 读取：

- Context Index: `<TEAM_CONTEXT_INDEX_URL>`
- Planning Pack: `<PLANNING_PACK_URL>`
- Module One Page: `<MODULE_ONE_PAGE_URL>`
- PRD Casebook: `<PRD_CASEBOOK_URL>`
- PRD Template: `<PRD_TEMPLATE_URL>`

如输入是富内容文档，先使用 `rich-doc-understanding` 得到 `Doc Understanding Pack`。

### 适用场景

- AI 内容生成、推荐、搜索、审核、运营工具等产品需求；
- 需要结合 One Page、指标、评测、合规和跨团队协作的复杂需求；
- 需要从一句话需求迭代到可评审 PRD 的场景；
- 需要将历史 PRD case 转化为可复用写作模式的场景。

### 工作流程

1. **识别需求类型**
   - 用户体验型需求；
   - 算法 / 模型能力型需求；
   - 运营平台 / 工作台型需求；
   - 数据 / 实验 / 评测型需求；
   - 合规 / 治理 / 权限型需求。

2. **加载团队文档**
   - Planning Pack 用于价值和 OKR 判断；
   - Module One Page 用于定义、内部名词、能力边界、关联文档和必填信息；
   - Casebook 用于学习典型 PRD 和反例；
   - Template 用于输出结构。

3. **做信息完整性判断**
   - 先输出 `已知信息 / 合理假设 / P0 待确认问题`；
   - P0 缺口未补齐时，不要生成“可评审 PRD”；
   - 每个 P0 问题必须能改变 PRD 结论。

4. **完成价值论证**
   - 用户价值；
   - 业务价值；
   - 运营效率；
   - 能力复用；
   - OKR / 业务重点对齐。

5. **输出 PRD**
   - 参考团队 PRD Template；
   - 正文聚焦业务问题、用户链路、产品方案、数据、评测、安全、发版和 XFN；
   - 不要把 One Page 原样复制进 PRD。

6. **调用 Judge**
   - 生成后建议使用 `prd-review-judge` 自检；
   - 如果不可评审，输出 P0 缺口和补齐动作。

### 领域 PRD 必检

| 类型 | 必检项 |
| --- | --- |
| 用户 / 场景 | 用户角色、当前链路、目标链路、用户故事、体验截图或证据 |
| 数据 | 基线、主指标、过程指标、护栏指标、口径、看板或实验计划 |
| 方案 | 输入、处理、输出、配置、异常、权限、回滚 |
| 评测 | 离线评测、人工评估、在线实验、badcase、验收阈值 |
| 治理 | 合规、安全、隐私、版权、地区、AIGC、商业化影响 |
| XFN | PM、业务方、RD、算法、DS、OP、QA、Legal |

### 输出模式

| 状态 | 输出 |
| --- | --- |
| 信息不足 | 已知信息 / 合理假设 / P0 待确认问题 |
| 可形成方向稿 | PRD v0.x，明确不可评审项 |
| 可评审 | PRD v1.0 / 评审稿 + 自检结果 |
| 改稿 | 按用户指定版本局部修改，并说明改动点 |

### 禁止事项

- 不要编造 DAU、实验结果、Owner、上线时间或合规结论；
- 不要把所有领域场景套同一个模板；
- 不要忽略富文档里的图片、表格、嵌入 Sheet 和画板；
- 不要在 P0 缺口未补齐时宣称可正式评审；
- 不要把 One Page 全文复制进 PRD 正文。

## English

This skill drafts, revises, and upgrades PRDs for domain-specific AI product requirements. It does not store changing domain facts. It loads the team's Context Index, Planning Pack, module One Page, PRD Casebook, and PRD Template.

The module One Page is the source of truth for domain definitions, internal terminology, capability boundaries, scenarios, metrics, evaluation, owners, conclusions, and gaps. Skills, local references, examples, memory, and generated outputs must not override it. Titles and sections may change; load by URL or Context Index. If One Page content conflicts with this skill or prior context, use the One Page and flag the conflict.

Use it when a requirement must become a review-ready PRD with clear value, scope, data, product design, evaluation, governance, launch plan, and XFN ownership.

If required facts are missing, ask blocking questions first. Do not fabricate a review-ready PRD.
