# Requirement Intake

> 用途：当用户从 Bot、飞书、CLI 或 AgentBuddy 提需求时，先形成最小需求卡片。

## 1. 一句话需求

`<用一句话描述业务诉求>`

## 2. 来源材料

| 类型 | 链接 | 说明 |
| --- | --- | --- |
| 业务文档 / MRD | `<source-url>` |  |
| 数据 / 看板 | `<url>` |  |
| 相关 PRD / 实验 | `<url>` |  |

## 3. 初始判断

| 字段 | 内容 |
| --- | --- |
| 领域 / 模块 | `<module-or-unknown>` |
| 场景 | `<scenario>` |
| 需求类型 | `clarify / explore / create / judge / learn` |
| 当前最可能 Owner | `<owner>` |
| 是否需要数据上下文 | `<yes/no/unknown>` |
| 是否涉及合规 / 法务 | `<yes/no/unknown>` |

## 4. 启动动作

1. 调用 `mcs-context-loader` 读取 Context Registry / Index。
2. 调用 `feishu-doc-understanding` 读取来源材料。
3. 创建 `Requirement Workflow State`。
4. 输出 P0 待确认问题或进入 PRD 生成。
