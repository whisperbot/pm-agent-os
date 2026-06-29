---
name: feishu-doc-understanding
description: "Feishu document adapter for PM Agent OS. READ parses Feishu docs/wiki/docx into AI-readable JSON with blocks, tables, comments, comment replies, comment image attachments, multimodal image understanding, whiteboards, citations, resumable extraction gaps, and needs_retry items. WRITE creates or locally updates richly formatted Feishu docs from confirmed JSON/Markdown while preserving field names and human edits; existing docs must be read as the merge base and full-document overwrite requires explicit confirmation."
---

# Feishu Doc Understanding v3.6

## 在 PM Agent OS 中的定位

本 Skill 是当前 MCS 版本的 **Document Adapter**。它负责把飞书文档、表格、图片、画板、嵌入表和引用关系转成 LLM 可读结构，也负责在外层 Agent 获得确认后把结构化内容写回飞书。

产品抽象上，它对应 `Document Understanding` 能力；飞书只是当前实现。未来如果团队使用 Markdown、DingTalk、Notion、Confluence 或 Google Docs，可以替换 Document Adapter，但 PM Agent OS 的 Context Registry、Workflow State、Review Queue 和 Knowledge Feedback 契约不变。

本 Skill 不做三件事：

- 不决定应该加载哪些上下文；
- 不判断需求或 PRD 是否可评审；
- 不决定是否可以写回知识库。

这些由 `pm-agent`、`mcs-context-loader`、`mcs-prd-review-judge` 和 `one-page-maintainer` 编排。

## 核心功能 // Core Functions

| 功能 | 说明 | 产物 |
|------|------|------|
| 富文档读取 | 读取飞书 wiki/docx/doc/sheet 中的正文、标题、列表、表格、图片、白板、引用关系 | `Doc Understanding Pack` |
| 评论读取 | 读取未解决和已解决 comments，保留 quote、reply、reaction、Owner 讨论和图片附件 | `comments.items[]` |
| 多模态理解 | 对正文图片、白板截图和 comment 图片逐张理解，抽取 UI、后台配置、表格、ID、指标、风险 | `multimodal_understanding` |
| 白板双通道理解 | 白板先读 raw nodes；如果文字链为空或文本密度低，自动导出整图 PNG 走图像级理解 | `whiteboard.structure` + `multimodal_understanding` |
| 大文档稳态摄取 | ModelHub 直连 HTTP，支持连接/读取超时；单图失败进入 `needs_retry`，不拖垮整篇文档 | `needs_retry` / `extraction_gaps` |
| 缺口审计 | 图片下载失败、模型失败、权限失败、评论缺失都写入结构化错误，并标注影响等级 | `needs_retry` / `extraction_gaps` / `retry_manifest` |
| CLI 兼容适配 | 自动检测 `lark-cli` JSON 输出能力，兼容 `--json`、`--format json`、空 stdout 和 stderr JSON | `runtime.lark_cli` / stable errors |
| 飞书写回 | 在外层 Agent 确认后，把 Markdown/JSON/XML blocks 写成飞书文档或局部更新已有文档 | 飞书 URL |
| 阅读体验优化 | 用 callout、grid、whiteboard、checkbox、divider、bookmark 等 block 替代连续长文本和大表 | Rich Feishu Doc |

一句话：这个 Skill 只解决“飞书富内容如何被 Agent 忠实读取和写回”，不负责写 PRD、不做价值判断、不决定知识是否写回。

## 独立使用契约

| 项 | 说明 |
| --- | --- |
| 独立触发 | 用户给飞书 URL / token，要求读取、理解、导出、保留评论/图片/画板，或把确认后的内容写回飞书 |
| 最小输入 | READ: 飞书 URL / token；WRITE: Markdown / JSON blocks / XML + 目标文档或新文档标题 |
| 核心产出 | Doc Understanding Pack、extraction_gaps、needs_retry、飞书写回 URL、read-back 结果 |
| 差异化价值 | 忠实保留飞书富内容和多模态上下文，是文档适配器，不是纯 Markdown 转换器 |
| 不依赖项 | 不要求存在 PM Agent、PRD 或 One Page；可作为通用飞书富文档读取/写回工具独立运行 |
| 边界 | 不做 PM 判断、不决定上下文路由、不决定是否允许写回知识库 |

## 输入输出 // I/O

| 方向 | 输入 | 输出 | 谁调用 |
|------|------|------|--------|
| **READ** | 飞书文档 URL / token | Doc Understanding Pack（JSON） | Agent / pm-knowledge-distiller |
| **WRITE** | Markdown / JSON blocks / 飞书 XML | 飞书文档 URL | Agent / pm-knowledge-distiller |
| **READ → WRITE** | 同上，分两步 | 同上，分两步 | Agent 编排两步之间的上下文加载和蒸馏 |

READ 输出应尽量保留可追溯字段，供 Workflow State 和 Evidence Map 使用：

- source URL / token；
- document title；
- revision / fetch time（如果可得）；
- block id；
- citation source；
- comments / replies / reactions；
- comment image attachment tokens；
- inaccessible references；
- multimodal summary provenance。

"既读又写"不是本 Skill 的新能力。它是 Agent 先调 READ 拿到 Pack，加载上下文（One Page / Style Context），做蒸馏或生成，再调 WRITE 写出。编排逻辑在 Agent，不在管道。

## Feishu-first 角色

本 Skill 是 PM Agent OS 读取和写入飞书文档的默认入口。

- 任何飞书 doc/wiki/docx/sheet/白板输入，都优先通过 READ 生成 Doc Understanding Pack。
- 不要用纯文本 fetch 代替 READ，除非用户明确说明文档是纯文本；否则表格、图片、画板、嵌入表、comments 和引用关系会丢失。
- Comments 是一等上下文。评审建议、Owner 决策、指标口径、ID 映射、未解决问题经常只存在于 comments 中，不能忽略。
- READ 只负责把飞书内容忠实转换成 LLM 友好结构，不做 PM 结论、不改写知识。
- WRITE 只负责把确认后的内容写成飞书文档，不决定是否应该写回。
- 对 Owner 维护的知识库文档，WRITE 只能在外层 Agent 获得确认后做局部写入；不要整篇覆盖。
- 人的飞书编辑优先级高于 AI 草稿、本地 Markdown、历史对话和旧 snapshot。更新已有文档前必须先读取当前版本，除非用户明确要求创建新文档。
- 如果 WRITE 会改变人已编辑过的内容，调用方必须提供确认或变更记录；本 Skill 不应静默覆盖。

## 能力边界 // Capability Boundaries

本 Skill 是**纯管道**。它只做两件事，分别独立可用：

| 方向 | 入口 | 做什么 | 不做什么 |
|------|------|------|---------|
| **READ** | `feishu2structured.py` | 飞书文档 → 结构化 JSON | 不做蒸馏、不做决策、不加载上下文 |
| **WRITE** | `structured2feishu.py` | 结构化 JSON/Markdown → 飞书文档 | 不做内容生成、不做排版设计 |

**Agent 负责编排**。读和写之间如果需要加载上下文（One Page、Style Context、Judge Criteria）、蒸馏知识、生成内容——这些都由外层 Agent 调用对应的 Skill（pm-knowledge-distiller、mcs-context-loader 等）来完成。

```
场景 1: 我只读
  feishu2structured → Doc Pack → Agent 自己用

场景 2: 我只写
  Agent 给 Markdown/JSON → structured2feishu → 飞书文档

场景 3: 先读后写
  feishu2structured → Doc Pack
      ↓
  Agent 加载上下文（context-loader / distiller / 其他 Skill）
      ↓
  Agent 生成新内容
      ↓
  structured2feishu → 飞书文档
```

---

# 一、READ：feishu2structured

把飞书文档转成 AI 可以直接推理的**结构化 Doc Understanding Pack**。

## 输入

飞书文档 URL / token / wiki 链接。

## 做什么

| 步骤 | 说明 |
|------|------|
| 1. 获取 XML | `lark-cli docs +fetch --detail with-ids` |
| 2. 块级解析 | 递归解析 callout、table、grid、whiteboard、image、code_block、citation、checkbox 等 |
| 3. 白板双通道 | `lark-cli whiteboard +query --output_as raw` 提取节点；如果 `text_chain` 为空或文本密度低，自动 `--output_as image` 导出整图 PNG 并多模态理解 |
| 4. 多模态图片 | 启动前先做 key / endpoint / model health check；正文图片下载 → 压缩 → base64 → ModelHub/OpenAI/custom 多模态 LLM |
| 5. 评论读取 | 通过 Drive comments API 读取 open/solved comments、quote、reply、reaction |
| 6. 评论图片 | 下载 comment 图片附件并逐张多模态理解；失败写入 `needs_retry` |
| 7. 引用追踪 | 默认自动追踪 `<cite type="doc">`（depth=1，403 跳过，缓存去重） |
| 8. 行内元素 | 递归扫描 paragraph/table 内的 image 和 citation |

## 使用

```bash
# 基础
python scripts/feishu2structured.py --doc "URL" --output pack.json

# 含多模态
python scripts/feishu2structured.py --doc "URL" --multimodal --output pack.json

# 大文档 / 图片很多时：限制单次模型等待，失败项进入 needs_retry
python scripts/feishu2structured.py \
  --doc "URL" \
  --multimodal \
  --connect-timeout 10 \
  --read-timeout 180 \
  --output pack.json

# 如果已确认环境可用，但健康检查误报，可跳过前置检查
python scripts/feishu2structured.py \
  --doc "URL" \
  --multimodal \
  --skip-multimodal-health-check \
  --output pack.json

# 跳过 comments（只在用户明确要求时使用）
python scripts/feishu2structured.py --doc "URL" --no-comments --output pack.json
```

## 输出

`Doc Understanding Pack` JSON：
- `document_meta`：来源 URL、token
- `summary`：stats + outline
- `blocks[]`：每个 block 的 type + 语义字段
- `cited_documents[]`：引用文档的 Pack（深度 1，403 标记 inaccessible）
- `comments`：open/solved comments、replies、reactions、comment images、comment image understanding
- `evidence_map`：block/comment 级证据清单，供下游 claim-level evidence 继续加工
- `extraction_gaps`：权限、图片、模型、comments 读取失败等可审计缺口，含 `impact_level`
- `retry_manifest`：可补跑的失败项清单

---

# 二、WRITE：structured2feishu

把结构化内容转成**排版精良的飞书文档**。

## 输入

- 结构化 JSON blocks（`blocks[]`）
- Markdown（best-effort 转换）
- 飞书 XML（passthrough）

## 做什么

| 步骤 | 说明 |
|------|------|
| 1. 块转换 | paragraph/heading/table/callout/grid/code_block → 飞书 XML |
| 2. 格式规范化 | 括号空格、@mention 查找、重要数字 `<em><u>` |
| 3. 白板保留 | `overwrite` 前 snapshot 已有白板，更新后恢复 |
| 4. 发布 | `lark-cli docs +create/+update`，通过 adapter 兼容不同 CLI JSON 行为 |

## 使用

```bash
# 从 Markdown 创建
python scripts/structured2feishu.py --input doc.md --title "标题" --from-markdown

# 更新已有文档
python scripts/structured2feishu.py --input doc.md --doc "TOKEN" --from-markdown

# Dry-run 自动化模式：生成 XML 文件，stdout 只输出摘要
python scripts/structured2feishu.py \
  --input doc.md \
  --title "标题" \
  --from-markdown \
  --dry-run \
  --quiet \
  --output-xml preview.xml
```

更新已有文档的约束：

- 工具默认先读取当前飞书版本，并以当前内容作为 merge base；
- 对 Owner 维护文档，默认只写入确认后的局部 patch；
- 如果输入内容来自 AI 旧稿或本地缓存，不能直接覆盖当前文档；
- 调整人的编辑结果时，需要在上游产物中保留 diff / rationale / evidence / impact scope。
- 只有在用户明确确认覆盖且当前版本无法读取时，才允许传 `--force-overwrite`。

## Markdown 写作规范

| 规范 | 写法 | 飞书渲染 |
|------|------|---------|
| 状态标签 | `已上线` / `开发中` / `规划中` | 可带版本 `已上线 ( v2.0 )` |
| 英文括号 | `( xxx )` | 中文括号自动转换 |
| 重要数字 | `_*+19.89%*_` | `<em><u>` 斜体+下划线 |
| @mention | `@王保泰` | `<cite type="user">` 自动查 open_id |
| 双语标题 | `## 负责人 // Owner` | h2/h3 |
| Callout 高亮框 | `:::callout{color=green emoji=✅}` | 彩色 callout（color: green/blue/yellow/red/purple/grey） |
| Grid 分栏 | `<!--GRID 2col-->...<!--COL-->...<!--/GRID-->` | 多栏布局 |
| 画板 / 流程图 | `<whiteboard type="mermaid">flowchart LR ...</whiteboard>` | 飞书 whiteboard |
| Checklist | `- [ ] Owner 复核字段字典` | 飞书 checkbox |

## 富文档写作规则

- 文档开头必须用 callout front-load 核心结论，不要先放长背景。
- 能用流程图表达的主链路，不要只写代码块或长列表；优先用 `<whiteboard type="mermaid">`。
- 两列对比、角色分工、输入输出用 `grid`；只有 3 个以上维度才用 table。
- Review Queue、待确认事项和维护规则优先用 callout + checkbox。
- Evidence Map 应放到附录，不要打断主文档阅读。
- 连续纯文本不要超过 3 段；不同主题之间用 `<hr/>` 分隔。

> 已知限制：Feishu API 不接受 callout 的 `background-color`/`border-color`，颜色通过 emoji 区分。列宽不支持通过 API 设置。

字段名规则：

- `so_id`、`meta_song_id`、`first_usable_date`、`country_code` 这类 snake_case 字段必须原样保留；
- 不要把业务字段名当成 Markdown 下划线格式；
- 表名、字段名、SQL、枚举值优先用反引号包裹，提升飞书阅读稳定性。

---

## 安全规则

- 本地运行前，先确认 `lark-cli` 或当前 AI 工具内置飞书连接器可用，并且账号有目标文档权限。
- AgentBuddy 全局安装时，脚本通常位于 `$HOME/.agents/skills/feishu-doc-understanding/scripts/`；OpenClaw 等工具如使用自己的 skill 目录，需要从实际安装目录执行脚本。
- Python 依赖可在本 Skill 目录执行：`python3 -m pip install -r requirements.txt`。
- API Key 从 `MODELHUB_API_KEY` / `MODELHUB_API_KEY_FILE` 环境变量读取
- `--multimodal` 默认先做运行时健康检查，提前暴露 key / endpoint / model 问题
- 如果 `--multimodal` 需要的 key、endpoint、模型或图片下载权限不可用，必须向用户说明缺失项、影响的图片/画板/comment 范围、当前结果是否降级，以及如何补齐后重跑。
- 绝不硬编码在脚本、日志、产物中
- Skill 包不含密钥
- ModelHub 默认使用 HTTP `POST /api/modelhub/online/v2/crawl?ak=...`，脚本只在请求 URL 中临时拼接 key，不输出 key
- 批量处理图片时，失败项只写错误摘要，不把请求体或密钥写进产物

---

## English

Feishu Doc Understanding is the document adapter for PM Agent OS.

It converts Feishu/Lark documents into AI-readable structured packs while preserving rich content: headings, paragraphs, tables, callouts, grids, images, whiteboards, citations, open/solved comments, comment replies, comment image attachments, extraction gaps, retry manifests, and evidence inventory.

READ mode uses `feishu2structured.py`. When multimodal mode is enabled, the script checks ModelHub runtime readiness before processing media. Whiteboards are handled through a dual path: raw node extraction first, then full whiteboard PNG understanding when the raw text chain is empty or sparse.

WRITE mode uses `structured2feishu.py`. It converts confirmed Markdown, JSON blocks, or Feishu XML into a readable Feishu document. When updating an existing document, it first reads the current Feishu version as the merge base. Full overwrite without a readable merge base requires explicit `--force-overwrite`.

This skill does not write PRDs, judge reviewability, choose business context, or decide whether knowledge should be written back. Those decisions belong to the outer PM Agent, context loader, judge, distiller, and human owners.

Dynamic facts live in Feishu. This skill provides the reliable read/write method.

---

## 与 pm-knowledge-distiller 的关系

| | feishu-doc-understanding | pm-knowledge-distiller |
|------|---------------------------|------------------------|
| 定位 | 通用文档管道 | PM 领域知识引擎 |
| 读 | ✅ feishu2structured | ❌ 依赖本 Skill |
| 写 | ✅ structured2feishu | ❌ 委托给本 Skill |
| 蒸馏/风格/学习 | ❌ 不包含 | ✅ 核心能力 |

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 3.6.0 | 2026-06-26 | 采纳测试反馈：白板 raw nodes + 整图 PNG 双通道理解；多模态健康检查；extraction gaps 增加影响等级和 retry manifest；WRITE 增强 lark-cli JSON/空 stdout 兼容；更新已有文档前强制读取 merge base；dry-run 支持 `--quiet` |
| 3.5.2 | 2026-06-22 | 增加 Human Edit Precedence 写入约束：更新已有文档前必须以当前飞书版本为基线，禁止静默覆盖人的编辑 |
| 3.5.1 | 2026-06-22 | WRITE 增加富文档规范：支持 Markdown 中写入 Feishu whiteboard/mermaid，明确 callout/grid/checkbox/divider 的使用规则 |
| 3.5.0 | 2026-06-22 | ModelHub 多模态升级为直连 HTTP，支持连接/读取超时；写回管道修复 snake_case 字段被误识别为下划线格式的问题；补充大文档可恢复摄取规则 |
| 3.4.0 | 2026-06-22 | Comments 升级为一等上下文：读取 open/solved comments、reply、reaction、comment 图片附件；图片失败写入 `needs_retry` / `extraction_gaps` |
| 3.3.1 | 2026-06-21 | 明确 Feishu-first 默认入口：所有飞书源文档优先 READ，多模态和富内容不能用纯文本抓取替代 |
| 3.3.0 | 2026-06-19 | `:::callout{color= emoji=}` 和 `<!--GRID-->` 富 block 语法；每图独立多模态理解；max_tokens→6000 |
| 3.2.0 | 2026-06-18 | READ 默认追踪文档引用（depth=1）；能力边界划分：READ/WRITE 独立，编排交给 Agent |
| 3.1.2 | 2026-06-18 | 修复 `--multimodal` 下载路径；`overwrite` 自动保留白板 |
| 3.1.1 | 2026-06-16 | 修复标题重复、括号空格、`&` 转义；Showcase 验证通过 |
| 3.1.0 | 2026-06-14 | 蒸馏/风格/学习模块迁移至 pm-knowledge-distiller；回归纯管道 |
| 3.0.0 | 2026-06-13 | 双向管道 + 多模态 + block schema |
