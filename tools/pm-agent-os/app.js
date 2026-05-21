const outputTabs = [
  { id: "prd", label: "PRD 草稿" },
  { id: "stories", label: "用户故事" },
  { id: "competitors", label: "竞品假设" },
  { id: "metrics", label: "指标树" },
  { id: "experiment", label: "实验设计" },
  { id: "risks", label: "风险清单" },
  { id: "tech", label: "技术评审" },
  { id: "upward", label: "向上汇报" },
  { id: "rd", label: "给研发" },
  { id: "boss", label: "给老板" },
];

const questions = [
  {
    id: "problem",
    title: "这个需求首先解决的是用户问题、业务问题，还是组织问题？",
    hint: "不要只选分类，写一句为什么；如果三者都有，排一个优先级。",
  },
  {
    id: "evidence",
    title: "你现在有什么证据能证明它值得做？",
    hint: "可以是用户反馈、数据异常、竞品动作、内部流程损耗，或者一个尚未验证的强假设。",
  },
  {
    id: "twenty",
    title: "如果只能做 20%，你会砍掉什么？",
    hint: "保留最小闭环，砍掉看起来聪明但不影响验证的部分。",
  },
  {
    id: "tradeoff",
    title: "指标涨了但体验变差，你怎么判断？",
    hint: "写清楚护栏指标、观察周期、用户分层，以及触发回滚的线。",
  },
  {
    id: "failure",
    title: "最可能失败在哪里？",
    hint: "从用户不买账、研发不可落地、数据不可观测、风险不可控四个角度挑最痛的一处。",
  },
];

const sample = {
  idea:
    "做一个 PM Agent OS：输入一段需求想法后，自动生成 PRD 草稿、用户故事、指标树、实验设计、风险清单、技术评审问题，以及给研发、老板和上级看的不同版本。重点不是生成文档，而是通过强制追问模拟 PM 思考过程。",
  audience: "希望把 AI 产品方法论沉淀成作品集的产品经理",
  metric: "高质量 PRD 一稿通过率",
  constraint: "先做本地静态网页原型，不接后端；后续再接入模型能力",
};

const state = {
  activeTab: "prd",
  generated: false,
  problemType: "用户问题",
  answers: Object.fromEntries(questions.map((question) => [question.id, ""])),
};

const $ = (selector) => document.querySelector(selector);

const fields = {
  idea: $("#ideaInput"),
  audience: $("#audienceInput"),
  metric: $("#metricInput"),
  constraint: $("#constraintInput"),
  mode: $("#workMode"),
  questionList: $("#questionList"),
  outputTabs: $("#outputTabs"),
  documentPreview: $("#documentPreview"),
  statusLine: $("#statusLine"),
  answerProgress: $("#answerProgress"),
  toast: $("#toast"),
};

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function inlineMarkdown(markdown) {
  return escapeHtml(markdown)
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "<code>$1</code>");
}

function markdownToHtml(markdown) {
  const lines = markdown.trim().split("\n");
  let html = "";
  let inList = false;
  let inTable = false;

  const closeList = () => {
    if (inList) {
      html += "</ul>";
      inList = false;
    }
  };

  const closeTable = () => {
    if (inTable) {
      html += "</tbody></table>";
      inTable = false;
    }
  };

  lines.forEach((line) => {
    const trimmed = line.trim();

    if (!trimmed) {
      closeList();
      closeTable();
      return;
    }

    if (/^\|(.+)\|$/.test(trimmed)) {
      closeList();
      const cells = trimmed
        .slice(1, -1)
        .split("|")
        .map((cell) => cell.trim());

      if (cells.every((cell) => /^:?-{3,}:?$/.test(cell))) {
        return;
      }

      if (!inTable) {
        html += "<table><tbody>";
        inTable = true;
      }

      const tag = html.endsWith("<tbody>") ? "th" : "td";
      html += `<tr>${cells.map((cell) => `<${tag}>${inlineMarkdown(cell)}</${tag}>`).join("")}</tr>`;
      return;
    }

    closeTable();

    if (trimmed.startsWith("## ")) {
      closeList();
      html += `<h2>${inlineMarkdown(trimmed.slice(3))}</h2>`;
      return;
    }

    if (trimmed.startsWith("### ")) {
      closeList();
      html += `<h3>${inlineMarkdown(trimmed.slice(4))}</h3>`;
      return;
    }

    if (trimmed.startsWith("- ")) {
      if (!inList) {
        html += "<ul>";
        inList = true;
      }
      html += `<li>${inlineMarkdown(trimmed.slice(2))}</li>`;
      return;
    }

    closeList();
    html += `<p>${inlineMarkdown(trimmed)}</p>`;
  });

  closeList();
  closeTable();
  return html;
}

function getInputContext() {
  const idea = fields.idea.value.trim();
  const audience = fields.audience.value.trim() || "目标用户";
  const metric = fields.metric.value.trim() || "核心成功指标";
  const constraint = fields.constraint.value.trim() || "资源、时间与技术约束待补充";
  const shortIdea = idea || "待补充需求想法";
  const title = deriveTitle(shortIdea);
  const answers = questions.reduce((collection, question) => {
    collection[question.id] = state.answers[question.id]?.trim() || "待补充";
    return collection;
  }, {});

  return {
    idea: shortIdea,
    title,
    audience,
    metric,
    constraint,
    mode: fields.mode.value,
    problemType: state.problemType,
    answers,
  };
}

function deriveTitle(idea) {
  if (/PM\s*Agent\s*OS/i.test(idea)) {
    return "PM Agent OS";
  }

  const namedIdea = idea.match(/^(?:做一个|打造|建设|实现)?\s*([^：:\n]{2,28})[：:]/);
  if (namedIdea) {
    return namedIdea[1].trim();
  }

  const firstLine = idea.split(/[。！？\n]/).find(Boolean) || idea;
  return firstLine
    .replace(/^做一个/, "")
    .replace(/^打造/, "")
    .replace(/^建设/, "")
    .replace(/^实现/, "")
    .slice(0, 30);
}

function modeLabel(mode) {
  return {
    explore: "探索",
    review: "评审",
    report: "汇报",
  }[mode];
}

function buildDocuments(context) {
  const c = context;
  const answer = c.answers;
  return {
    prd: `## ${c.title} PRD 草稿

### 1. 背景
- 原始想法：${c.idea}
- 需求性质：优先解决 **${c.problemType}**
- 当前证据：${answer.evidence}
- 当前约束：${c.constraint}

### 2. 用户问题
- 目标用户：${c.audience}
- 关键痛点：用户需要把模糊想法转成可评审、可执行、可汇报的产品判断。
- 需要避免：只生成一堆文档，但没有逼近真实决策。

### 3. 目标与范围
- 核心指标：${c.metric}
- In Scope：输入需求想法、强制追问、生成多版本产出、支持复制与下载。
- Out of Scope：自动替代 PM 判断、直接承诺技术方案、未经验证的指标归因。
- 20% MVP：${answer.twenty}

### 4. 产品方案
- 信息架构：左侧输入需求，中间压力测试，右侧按受众切换输出。
- 核心流程：输入想法 -> 回答追问 -> 生成产出 -> 修改追问 -> 刷新产出。
- 关键体验：每个产出都暴露未回答假设，避免把不确定性包装成确定结论。

### 5. 数据与指标
- 主指标：${c.metric}
- 过程指标：追问完成率、产出复制率、二次编辑次数、评审问题命中率。
- 护栏指标：${answer.tradeoff}

### 6. 发布计划
- V0：本地静态原型，验证方法论结构。
- V1：接入模型，支持知识库模板与历史案例复用。
- V2：团队协作，沉淀评审记录、指标复盘和版本演进。

### 7. 风险与预案
- 最大失败点：${answer.failure}
- 预案：保留人工编辑入口，用追问质量评估生成质量，用护栏指标决定是否收敛范围。`,

    stories: `## 用户故事

### 核心用户
- 作为 ${c.audience}，我希望输入一个模糊想法后得到结构化追问，以便判断这个需求是否值得继续推进。
- 作为 PM，我希望同一个需求能生成研发、老板、上级不同版本，以便减少重复翻译成本。
- 作为评审参与者，我希望看到指标、风险、边界和技术问题，以便快速发现不确定性。
- 作为复盘者，我希望保留每次追问答案，以便沉淀自己的产品判断。

### 验收标准
- 输入为空时，不产生伪完整结论，而是提示补充。
- 未回答追问时，产出中保留“待补充”。
- 修改任一追问答案后，所有版本能同步刷新。
- 复制和下载结果不依赖后端服务。`,

    competitors: `## 竞品假设

| 类型 | 可能对象 | 用户为什么会用 | 我们的差异化假设 |
|---|---|---|---|
| 直接竞品 | 通用 AI 文档生成工具 | 快速生成 PRD 或汇报稿 | 我们更强调追问、边界、权衡与评审质量 |
| 间接竞品 | Notion / 飞书模板 | 模板稳定，协作方便 | 我们把模板变成动态思考流程 |
| 当前替代方案 | PM 手工整理 + 找同事评审 | 可信但慢 | 我们先降低一稿成本，再让人做关键判断 |
| 内部工具 | 需求管理系统 / 周报系统 | 已在团队流程里 | 我们可以输出适配不同系统的文本版本 |

### 需要验证的假设
- 用户愿意先回答 3-5 个尖锐问题，再看文档产出。
- 追问质量比文档字数更影响用户复用意愿。
- 多受众版本能显著降低 PM 的沟通重写成本。`,

    metrics: `## 指标树

### North Star
- ${c.metric}

### 一级指标
- 需求澄清效率：从想法到可评审草稿的时间。
- 评审通过质量：一稿通过率、补充问题数量、返工次数。
- 沟通转译效率：不同受众版本复制/下载率。

### 二级指标
- 输入完成率：想法、目标用户、核心指标、约束字段填写率。
- 追问完成率：5 个强制追问的回答完成数。
- 文档有效率：用户复制、下载、二次编辑、回访次数。
- 方法论沉淀：模板被复用次数、历史案例被引用次数。

### 护栏指标
- 体验护栏：${answer.tradeoff}
- 质量护栏：不能把“待补充”包装成确定结论。
- 成本护栏：单次生成成本与响应时间可控。`,

    experiment: `## 实验设计

### 实验假设
- 如果把 PM 模板改造成追问式模拟器，${c.audience} 的高质量草稿产出效率会提升。

### 实验对象
- 对象：近期需要写需求、复盘、汇报或作品集案例的 PM。
- 场景：从一个模糊想法开始，产出可评审的一版材料。

### 实验分组
- A 组：使用静态 PRD 模板。
- B 组：使用 PM Agent OS 追问式原型。

### 成功标准
- 主指标：${c.metric}
- 过程指标：完成时间、追问完成率、复制/下载率、用户主观评分。
- 护栏指标：体验负反馈、文档返工点、错误假设数量。

### 停止条件
- 用户只复制文档但不回答追问。
- 输出让评审误以为假设已经被验证。
- ${answer.failure}`,

    risks: `## 风险清单

| 风险 | 表现 | 影响 | 应对 |
|---|---|---|---|
| 伪思考 | 文档很完整，但关键假设没被验证 | 决策误导 | 未回答内容显式标记为待补充 |
| 过度生成 | 用户跳过判断，直接拿去评审 | 返工增加 | 把追问完成度作为输出质量信号 |
| 受众错配 | 给老板版本太细，给研发版本太虚 | 沟通失败 | 按受众拆分叙事重点和细节颗粒度 |
| 指标单点化 | 只看增长，不看体验 | 长期伤害 | ${answer.tradeoff} |
| 落地复杂 | 接模型、知识库、协作后范围膨胀 | 进度失控 | 先保持本地 MVP，验证 workflow 后再扩展 |`,

    tech: `## 技术评审问题

### 产品与数据
- 需求输入需要哪些结构化字段，哪些必须保持自由文本？
- 如何保存追问答案和每次生成版本，是否需要版本历史？
- ${c.metric} 的数据从哪里来，是否能闭环到真实评审结果？

### 模型与生成
- 哪些产出适合规则模板，哪些需要模型生成？
- 如何把“待补充”保留下来，避免模型自动脑补？
- 是否需要接入个人案例库、模板库、历史 PRD 作为检索上下文？

### 工程与安全
- MVP 是否只做本地静态版，还是需要登录、云端保存和多人协作？
- 如果接入模型，用户输入是否可能包含公司敏感信息？
- 降级策略是什么：模型不可用时是否仍能用模板生成？

### 验收
- 追问答案变化后，各版本是否同步更新？
- 复制、下载、移动端布局是否稳定？
- 是否存在长文本溢出、按钮不可点、状态不同步的问题？`,

    upward: `## 向上汇报版本

### 一句话
PM Agent OS 是一个把 PM 日常需求判断结构化的思考模拟器，目标是提升 ${c.audience} 从想法到可评审材料的效率和质量。

### 为什么现在做
- AI 生成文档已经不稀缺，稀缺的是高质量问题定义、取舍和风险判断。
- 现有作品集已有模板、案例和方法论，具备产品化基础。
- 当前可以先用本地原型验证 workflow，不需要重投入。

### 本期目标
- 验证追问式流程是否比静态模板更有帮助。
- 形成可展示、可复用、可继续扩展的个人 PM 方法论资产。

### 判断标准
- 主指标：${c.metric}
- 关键风险：${answer.failure}
- 取舍原则：${answer.twenty}`,

    rd: `## 给研发看的版本

### 本期范围
- 做一个本地静态网页工具。
- 用户输入需求想法、目标用户、核心指标、约束。
- 系统展示 5 个追问，用户回答后实时更新右侧产出。
- 支持切换 10 类输出，并复制或下载 Markdown。

### 交互状态
- 默认加载空状态，可点击示例填充。
- 追问有完成态，顶部显示完成进度。
- 未填写字段在产出中显示为待补充。
- 切换模式影响状态文案，不影响数据保存。

### 不做
- 不接登录。
- 不做云端保存。
- 不调用模型。
- 不做多人协作。

### 需要重点确认
- 长文本输入下布局是否稳定。
- Markdown 复制和下载是否可用。
- 后续接模型时，模板生成与模型生成的边界如何拆。`,

    boss: `## 给老板看的版本

### 结论
这个方向值得做成一个轻量 demo。它不是又一个 PRD 生成器，而是把 PM 的问题定义、指标判断、范围取舍和风险意识产品化。

### 价值
- 对个人：沉淀可展示的方法论资产，增强 AI 产品化作品集说服力。
- 对团队：减少一稿沟通成本，让评审更早暴露关键问题。
- 对业务：把需求讨论从“写什么功能”前移到“为什么做、怎么判断成败”。

### 本期只验证一件事
追问式 PM 工作流是否能显著提升 ${c.metric}。

### 需要的资源
- 先用静态网页完成原型。
- 找 3-5 个真实需求做手工验证。
- 根据反馈决定是否接模型与知识库。

### 最大风险
${answer.failure}`,
  };
}

function renderQuestions() {
  fields.questionList.innerHTML = questions
    .map((question, index) => {
      const value = state.answers[question.id] || "";
      const complete = value.trim().length > 0;
      return `<section class="question-card ${complete ? "complete" : ""}">
        <header>
          <h3>${escapeHtml(question.title)}</h3>
          <span class="question-index">${index + 1}</span>
        </header>
        <p>${escapeHtml(question.hint)}</p>
        <textarea data-answer="${question.id}" rows="3" placeholder="写下你的判断...">${escapeHtml(value)}</textarea>
      </section>`;
    })
    .join("");

  fields.questionList.querySelectorAll("[data-answer]").forEach((textarea) => {
    textarea.addEventListener("input", (event) => {
      state.answers[event.target.dataset.answer] = event.target.value;
      renderProgress();
      if (state.generated) {
        renderDocument();
      }
    });
  });
}

function renderProgress() {
  const completed = questions.filter((question) => state.answers[question.id]?.trim()).length;
  fields.answerProgress.textContent = `${completed}/${questions.length}`;
}

function renderTabs() {
  fields.outputTabs.innerHTML = outputTabs
    .map((tab) => {
      const selected = tab.id === state.activeTab;
      return `<button class="tab-button ${selected ? "active" : ""}" type="button" role="tab" aria-selected="${selected}" data-tab="${tab.id}">${tab.label}</button>`;
    })
    .join("");

  fields.outputTabs.querySelectorAll("[data-tab]").forEach((button) => {
    button.addEventListener("click", () => {
      state.activeTab = button.dataset.tab;
      renderTabs();
      renderDocument();
    });
  });
}

function renderDocument() {
  if (!state.generated && !fields.idea.value.trim()) {
    fields.documentPreview.innerHTML = `<div class="empty-state"><div><strong>先放进一个想法</strong><span>右侧会生成可复制的 PM 工作稿。</span></div></div>`;
    fields.statusLine.textContent = "等待输入";
    return;
  }

  const context = getInputContext();
  const docs = buildDocuments(context);
  fields.documentPreview.innerHTML = markdownToHtml(docs[state.activeTab]);
  fields.statusLine.textContent = `${modeLabel(context.mode)}模式 · ${context.problemType}`;
}

function getCurrentMarkdown() {
  const context = getInputContext();
  const docs = buildDocuments(context);
  const tabLabel = outputTabs.find((tab) => tab.id === state.activeTab)?.label || "PM 产出";
  return `# ${tabLabel}\n\n${docs[state.activeTab]}`;
}

async function copyCurrent() {
  const text = getCurrentMarkdown();
  let copied = false;

  try {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
      copied = true;
    }
  } catch {
    copied = false;
  }

  if (!copied) {
    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.opacity = "0";
    document.body.appendChild(textarea);
    textarea.select();
    try {
      copied = document.execCommand("copy");
    } catch {
      copied = false;
    }
    textarea.remove();
  }

  showToast(copied ? "已复制当前版本" : "复制受限，可下载 Markdown");
}

function downloadCurrent() {
  const text = getCurrentMarkdown();
  const filename = `${state.activeTab}-${new Date().toISOString().slice(0, 10)}.md`;
  const blob = new Blob([text], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
  showToast("Markdown 已下载");
}

function showToast(message) {
  fields.toast.textContent = message;
  fields.toast.classList.add("show");
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => {
    fields.toast.classList.remove("show");
  }, 1800);
}

function loadSample() {
  fields.idea.value = sample.idea;
  fields.audience.value = sample.audience;
  fields.metric.value = sample.metric;
  fields.constraint.value = sample.constraint;
  state.answers.problem = "首先是用户问题：PM 面对模糊想法时缺少高质量追问，容易直接进入写文档。其次是组织问题：不同受众反复重写同一需求。";
  state.answers.evidence = "仓库里已经有 PRD 模板、AI 功能评审 Checklist、周报工作流和 AI 产品案例，说明方法论素材已经存在，只差交互化。";
  state.answers.twenty = "只保留输入、5 个追问、10 类 Markdown 产出和复制下载；砍掉登录、云端保存、模型调用、多人协作。";
  state.answers.tradeoff = "如果复制率上升但追问完成率下降，说明用户在跳过思考，需要把未回答假设更明显地暴露出来。";
  state.answers.failure = "变成普通文档生成器：输出看似完整，但没有帮助 PM 做取舍和验证。";
  state.generated = true;
  renderQuestions();
  renderProgress();
  renderDocument();
  showToast("已载入示例");
}

function bindEvents() {
  $("#generateBtn").addEventListener("click", () => {
    state.generated = true;
    renderDocument();
    showToast("思考板已刷新");
  });

  $("#loadSample").addEventListener("click", loadSample);
  $("#copyCurrent").addEventListener("click", copyCurrent);
  $("#downloadCurrent").addEventListener("click", downloadCurrent);

  fields.mode.addEventListener("change", () => {
    if (state.generated) {
      renderDocument();
    }
  });

  document.querySelectorAll("[data-problem-type]").forEach((button) => {
    button.addEventListener("click", () => {
      state.problemType = button.dataset.problemType;
      document.querySelectorAll("[data-problem-type]").forEach((item) => {
        item.classList.toggle("active", item === button);
      });
      if (state.generated) {
        renderDocument();
      }
    });
  });

  [fields.idea, fields.audience, fields.metric, fields.constraint].forEach((field) => {
    field.addEventListener("input", () => {
      if (state.generated) {
        renderDocument();
      }
    });
  });
}

renderQuestions();
renderProgress();
renderTabs();
renderDocument();
bindEvents();
