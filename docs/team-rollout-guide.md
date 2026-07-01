# Team Rollout Guide

## 1. 适合谁使用

适合任何希望把需求工作流 AI 化的产品团队，尤其是：

- 历史 PRD 和业务知识很多，但复用率低；
- 新 PM 上手需要大量口口相传；
- 评审前经常返工；
- PRD 中数据、Owner、实验、合规信息经常缺失；
- 需要把评审和实验结果沉淀回长期规划。

## 2. 30 分钟接入路径

### Step 1：建立 Context Registry

复制 `templates/context-registry.md` 到团队文档系统，填入：

- Planning Pack；
- `[One Page] Domain Name`；
- PRD Template；
- Review Standard；
- Personal Log；
- Style Context；
- Data / Experiment links。

### Step 2：建立 Review Queue

复制 `templates/review-queue.md`，作为所有人工确认事项的统一入口。

团队可以先用飞书表格或文档表格，不需要开发系统。

### Step 3：选择第一个模块

选择一个边界清晰、资料足够的模块作为 showcase。

建议条件：

- 有至少 3-5 篇历史 PRD；
- 有明确 PM Owner；
- 有当前 Planning / OKR 关系；
- 有数据或实验结果可引用；
- 有一个即将发生的新需求。

### Step 4：跑第一个需求

用下面话术启动：

```text
这是一个 <模块> 相关需求：<一句话诉求>
业务文档：<链接>
请按 PM Agent OS 流程推进：
1. 读取 Context Registry；
2. 创建 Workflow State；
3. 执行 Clarify Gate，输出 P0 待确认问题；
4. Clarify Gate 通过后生成 PRD；
5. 调用 Judge 判断是否可评审；
6. 评审后生成 Knowledge Feedback。
```

### Step 5：沉淀知识

评审结束、实验结束或上线复盘后，使用：

```text
请基于这次需求的 PRD、Review Comments、实验报告和复盘文档，
生成 Knowledge Feedback Log 和 One Page Patch Proposal。
不要直接写回，先让我确认。
```

## 3. 团队角色分工

| 角色 | 负责什么 |
| --- | --- |
| PM Agent OS Owner | Context Registry、Review Queue、核心 Skill 版本 |
| Team Lead / PM Lead | Planning Pack、Review Standard、价值判断原则 |
| Module PM Owner | `[One Page] Domain Name`、Personal Log、领域结论 |
| PM / 需求提出者 | 用户故事、截图、主观判断、需求取舍 |
| Data Owner | 指标口径、实验方案、数据链接 |
| OP / Legal / RD / QA | 运营配置、合规、实现可行性、质量和发布 |

## 4. 一次需求的理想闭环

```text
Intake
  → Context Loading
  → Clarify
  → Explore
  → Create
  → Judge
  → Human Review
  → Execution Decision
  → Knowledge Feedback
```

每一步都应该更新 `Workflow State`。

如果出现 P0 缺口，就进入 `Review Queue`，不要把缺口藏在聊天记录里。

## 5. 判断是否跑通

一个团队完成首次接入后，应该能回答：

- 当前正式 Context Registry 在哪里？
- 每个核心知识文档 Owner 是谁？
- 一个需求当前在哪个 Stage？
- 当前有哪些 P0 问题需要谁回答？
- PRD 是否被 Judge 判定为可评审？
- 这次需求用了哪些 Context？
- 评审/实验后，有哪些知识要回写？

如果这些问题不能回答，说明 PM Agent OS 还没有真正产品化，只是调用了几个 Skill。
