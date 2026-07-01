#!/usr/bin/env python3
"""Collect Feishu chat/@me messages and emit a PM Signal Inbox report."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from html import escape
from pathlib import Path
from typing import Any

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None


DEFAULT_CONFIG: dict[str, Any] = {
    "timezone": "Asia/Shanghai",
    "schedules": {
        "chat_digest": ["22:00"],
        "at_me_digest": ["10:00", "22:00"],
    },
    "defaults": {
        "lookback_hours": 24,
        "at_me_lookback_hours": 12,
        "page_limit": 5,
        "page_size": 50,
        "expand_threads": True,
    },
    "delivery": {
        "primary": "feishu_doc",
        "feishu_doc": {
            "parent_position": "my_library",
            "title_prefix": "PM Daily Brief",
        },
        "mail": {
            "enabled": False,
        },
    },
    "watch_chats": [
        {
            "name": "AI Music小群",
            "chat_id": "oc_8c0787fff30411c3013a209148b58bee",
            "enabled": True,
            "tags": ["ai-music", "modelhub", "infra"],
        },
        {
            "name": "PM-Metadata",
            "chat_id": "oc_f217a10ae123c5ecad196ae9ec91becd",
            "enabled": True,
            "tags": ["metadata", "pm", "mcs"],
        },
        {
            "name": "[SH数据需求评审] 上游学习源数据打通",
            "chat_id": "oc_0c5260716b3d99919b45d5a2f564b545",
            "enabled": True,
            "tags": ["sound-harbor", "data", "upstream-learning-source", "review"],
        },
    ],
    "strategy": {
        "demote_broadcasts": True,
        "ignore_deleted": True,
        "output_focus": ["insights", "conclusions", "module_relevance", "todos", "open_questions", "evidence"],
        "noise_keywords": ["@all", "@everyone", "活动", "招募", "产品功能更新"],
        "action_keywords": ["辛苦", "麻烦", "帮忙", "看一下", "确认", "处理", "更新", "提交", "DDL", "阻塞", "风险", "尽快", "是不是", "要不要", "如何", "怎么"],
        "requirement_keywords": ["需求", "PRD", "希望", "支持", "新增", "能力", "接入", "优化", "提个需求"],
        "knowledge_keywords": ["结论", "目前", "后续", "因此", "口径", "成本", "计费", "账单", "PSM", "服务树", "节点", "推账", "modelhub", "实验", "上线", "数据"],
    },
}

BRIEF_SECTION_LIMIT = 5


TOPIC_RULES: list[dict[str, Any]] = [
    {
        "id": "ai_music_market_intel",
        "title": "AI Music 行业与商业化情报",
        "module": "音乐 AI 应用 / Strategy",
        "target_context": "[AI] Planning Pack / [One Page] Music Agent / 行业观察",
        "keywords": ["Suno", "Billboard", "AI音乐", "商业化", "ARR", "付费用户", "版权纠纷", "资讯简报", "文章摘要"],
        "insight": "AI 音乐商业化、版权和用户增长仍是外部环境的重要变量，但这类信息默认进入观察和规划材料，不应自动变成 P0 待办。",
        "candidate_conclusion": "AI 音乐商业化增长、版权争议和内容平台突破属于外部环境信号，应沉淀到行业观察或 Planning Pack；只有当它和当前 OKR、竞品判断或版权策略直接相关时，才升级为待办。",
        "knowledge_value": "行业观察，待关联规划",
        "todo": "只在与当前 OKR、竞品判断或版权策略直接相关时沉淀到 Planning Pack。",
    },
    {
        "id": "sound_harbor_data_pipeline",
        "title": "Sound Harbor 上游学习源数据链路",
        "module": "Sound Harbor / 数据链路 / 上游学习源",
        "target_context": "Sound Harbor One Page / 数据链路监控",
        "keywords": ["soundharbor", "上游学习源", "musicverse", "ods_mysql", "数据需求", "报警", "库表", "dataleap", "学习源"],
        "insight": "上游学习源链路已经出现数据质量或稳定性信号，适合从群聊提醒升级为可跟踪的数据链路问题。",
        "candidate_conclusion": "Sound Harbor 上游学习源链路的库表报警应进入数据链路监控或 Review Queue；在确认影响范围、Owner 和处理动作后，再沉淀到 One Page 的数据链路章节。",
        "knowledge_value": "需跟进后沉淀",
        "todo": "确认报警影响范围、责任 Owner 和是否需要进入 Review Queue 或数据看板监控。",
    },
    {
        "id": "modelhub_cost_ownership",
        "title": "ModelHub 成本与服务树归属",
        "module": "音乐 AI 应用 / 基础设施成本治理",
        "target_context": "Planning Pack / 相关 One Page 的成本归属规则",
        "keywords": ["modelhub", "计费", "账单", "成本", "服务树", "旧服务树", "推账", "音乐计算", "merlin", "TCE", "babi", "挂在", "移出去"],
        "insight": "ModelHub 成本归属和服务树挂载口径仍在讨论中，可能影响后续成本治理、推账和服务归属判断。",
        "candidate_conclusion": "ModelHub 成本治理需要明确新接入能力的服务树归属、旧 MUSIC 服务树保留范围和账单量级校验口径；这些规则应沉淀为基础设施成本归属规则。",
        "knowledge_value": "可沉淀",
        "todo": "明确 ModelHub 新接入能力应挂载到哪个服务树，哪些旧服务仍保留在 MUSIC 旧服务树，并沉淀为成本归属规则。",
    },
    {
        "id": "metadata_eval_caliber",
        "title": "Metadata / 合规召回评测口径",
        "module": "音频识别 / 音乐合规 / 元数据管理",
        "target_context": "Metadata One Page / 合规评测口径 / PRD Review Standard",
        "keywords": ["召回", "准确率", "阈值", "指纹", "翻唱", "sim group", "Seedance", "合规", "SO接口", "模型", "物料", "拉数", "取数"],
        "insight": "召回率和准确率结论受取数方式、接口链路、阈值配置影响；如果不先统一评测口径，后续 PRD 或评审容易基于不可比数据做判断。",
        "candidate_conclusion": "Metadata / 合规召回相关评测需要把取数链路、模型/物料版本、指纹阈值、翻唱阈值、sim group 聚合召回范围分开记录，避免把不可比的召回率和准确率直接用于评审判断。",
        "knowledge_value": "可沉淀",
        "todo": "把翻唱识别、指纹分、sim group 聚合召回的评测口径和适用范围写清楚，并确认当前 case 的最终对齐结果。",
    },
]


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = json.loads(json.dumps(base, ensure_ascii=False))
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(path: str | None) -> dict[str, Any]:
    if not path:
        return DEFAULT_CONFIG
    with open(path, "r", encoding="utf-8") as f:
        return deep_merge(DEFAULT_CONFIG, json.load(f))


def tzinfo(name: str) -> dt.tzinfo:
    if ZoneInfo is None:
        return dt.timezone(dt.timedelta(hours=8))
    return ZoneInfo(name)


def iso_with_colon(value: dt.datetime) -> str:
    text = value.isoformat(timespec="seconds")
    return text


def time_window(args: argparse.Namespace, config: dict[str, Any], at_me: bool = False) -> tuple[str, str]:
    zone = tzinfo(config.get("timezone", "Asia/Shanghai"))
    if args.start and args.end:
        return args.start, args.end
    lookback = args.lookback_hours
    if lookback is None:
        key = "at_me_lookback_hours" if at_me else "lookback_hours"
        lookback = int(config["defaults"].get(key, 24))
    end = dt.datetime.now(zone)
    start = end - dt.timedelta(hours=int(lookback))
    return iso_with_colon(start), iso_with_colon(end)


def run_json(cmd: list[str], dry_run: bool = False) -> dict[str, Any]:
    if dry_run:
        return {"ok": True, "dry_run": True, "cmd": cmd}
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr}")
    return json.loads(proc.stdout)


def clean_content(content: str) -> str:
    text = content or ""
    text = re.sub(r"<at user_id=\"all\"></at>|@_all|@everyone", "@all", text)
    text = re.sub(r"</?p>", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def contains_any(text: str, keywords: list[str]) -> bool:
    lowered = text.lower()
    return any(k.lower() in lowered for k in keywords)


def strip_urls(text: str) -> str:
    return re.sub(r"https?://\S+", "", text or "")


def trim(text: str, limit: int = 120) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    return text[:limit] + ("..." if len(text) > limit else "")


def stable_slug(text: str) -> str:
    ascii_part = re.sub(r"[^A-Za-z0-9]+", "-", text or "").strip("-").lower()
    if ascii_part:
        return ascii_part[:32]
    checksum = sum(ord(ch) for ch in text or "")
    return f"zh{checksum}"


def classify(message: dict[str, Any], strategy: dict[str, Any]) -> dict[str, Any]:
    thread_text = " ".join(item.get("content_clean", "") for item in message.get("thread_context", []))
    content = clean_content(message.get("content", ""))
    scoring_text = f"{content} {thread_text}".strip()
    deleted = bool(message.get("deleted", False))
    broadcast = "@all" in scoring_text or "@everyone" in scoring_text
    market_report = contains_any(scoring_text, ["资讯简报", "文章摘要", "vol."])
    question_text = strip_urls(scoring_text)
    action = contains_any(scoring_text, strategy.get("action_keywords", [])) or "?" in question_text or "？" in question_text
    requirement = contains_any(scoring_text, strategy.get("requirement_keywords", []))
    knowledge = market_report or contains_any(scoring_text, strategy.get("knowledge_keywords", []))

    if deleted and strategy.get("ignore_deleted", True):
        category = "noise"
        priority = "P3"
        workflow = "ignore"
    elif market_report:
        category = "knowledge"
        priority = "P2"
        workflow = "learn"
    elif action:
        category = "action"
        priority = "P1"
        workflow = "review_queue"
    elif requirement:
        category = "requirement"
        priority = "P2"
        workflow = "clarify"
    elif knowledge:
        category = "knowledge"
        priority = "P2"
        workflow = "learn"
    elif broadcast and strategy.get("demote_broadcasts", True):
        category = "noise"
        priority = "P3"
        workflow = "ignore"
    else:
        category = "noise"
        priority = "P3"
        workflow = "ignore"

    if contains_any(scoring_text, ["今天", "明天", "DDL", "阻塞", "风险", "尽快", "urgent", "blocker"]):
        priority = "P0" if category == "action" else "P1"

    summary = trim(content)
    return {
        "category": category,
        "priority": priority,
        "summary": summary,
        "suggested_workflow": workflow,
        "content_clean": content,
    }


def normalize_message(raw: dict[str, Any], source_type: str, source_name: str | None = None) -> dict[str, Any]:
    sender = raw.get("sender") or {}
    return {
        "source_type": source_type,
        "source_name": source_name or raw.get("chat_name") or ("p2p" if raw.get("chat_type") == "p2p" else ""),
        "chat_id": raw.get("chat_id", ""),
        "message_id": raw.get("message_id", ""),
        "thread_id": raw.get("thread_id", ""),
        "time": raw.get("create_time", ""),
        "sender": sender.get("name") or sender.get("id") or "",
        "msg_type": raw.get("msg_type", ""),
        "content": raw.get("content", ""),
        "evidence_link": raw.get("message_app_link", ""),
        "deleted": raw.get("deleted", False),
    }


def collect_at_me(args: argparse.Namespace, config: dict[str, Any]) -> list[dict[str, Any]]:
    start, end = time_window(args, config, at_me=True)
    cmd = [
        "lark-cli", "im", "+messages-search",
        "--as", "user",
        "--query", "",
        "--is-at-me",
        "--start", start,
        "--end", end,
        "--page-size", str(args.page_size or config["defaults"].get("page_size", 50)),
        "--page-limit", str(args.page_limit or config["defaults"].get("page_limit", 5)),
        "--format", "json",
    ]
    data = run_json(cmd, args.dry_run)
    if args.dry_run:
        return [{"source_type": "at_me", "source_name": "@me", "dry_run_cmd": " ".join(cmd)}]
    return [normalize_message(m, "at_me") for m in data.get("data", {}).get("messages", [])]


def collect_chat(args: argparse.Namespace, config: dict[str, Any], chat: dict[str, Any]) -> list[dict[str, Any]]:
    start, end = time_window(args, config, at_me=False)
    page_size = str(args.page_size or config["defaults"].get("page_size", 50))
    messages: list[dict[str, Any]] = []
    page_token = ""
    pages = 0
    max_pages = int(args.page_limit or config["defaults"].get("page_limit", 5))
    while pages < max_pages:
        cmd = [
            "lark-cli", "im", "+chat-messages-list",
            "--as", "user",
            "--chat-id", chat["chat_id"],
            "--start", start,
            "--end", end,
            "--order", "asc",
            "--page-size", page_size,
            "--format", "json",
        ]
        if page_token:
            cmd += ["--page-token", page_token]
        data = run_json(cmd, args.dry_run)
        if args.dry_run:
            return [{"source_type": "chat", "source_name": chat.get("name", chat["chat_id"]), "dry_run_cmd": " ".join(cmd)}]
        payload = data.get("data", {})
        messages.extend(normalize_message(m, "chat", chat.get("name")) for m in payload.get("messages", []))
        pages += 1
        if not payload.get("has_more"):
            break
        page_token = payload.get("page_token") or ""
        if not page_token:
            break
    return messages


def collect_messages(args: argparse.Namespace, config: dict[str, Any]) -> list[dict[str, Any]]:
    messages: list[dict[str, Any]] = []
    if args.mode in ("at-me", "all"):
        messages.extend(collect_at_me(args, config))
    if args.mode in ("chat", "all"):
        chats = []
        if args.chat_id:
            chats.append({"chat_id": args.chat_id, "name": args.chat_name or args.chat_id, "enabled": True})
        chats.extend(c for c in config.get("watch_chats", []) if c.get("enabled", True))
        seen = set()
        for chat in chats:
            chat_id = chat.get("chat_id")
            if not chat_id or chat_id in seen:
                continue
            seen.add(chat_id)
            messages.extend(collect_chat(args, config, chat))
    return messages


def fetch_thread_context(thread_id: str, args: argparse.Namespace) -> list[dict[str, Any]]:
    cmd = [
        "lark-cli", "im", "+threads-messages-list",
        "--as", "user",
        "--thread", thread_id,
        "--order", "asc",
        "--page-size", "50",
        "--format", "json",
    ]
    data = run_json(cmd, args.dry_run)
    if args.dry_run:
        return [{"content_clean": "DRY RUN: " + " ".join(cmd)}]
    items = []
    for raw in data.get("data", {}).get("messages", []):
        sender = raw.get("sender") or {}
        items.append(
            {
                "time": raw.get("create_time", ""),
                "sender": sender.get("name") or sender.get("id") or "",
                "message_id": raw.get("message_id", ""),
                "content_clean": clean_content(raw.get("content", "")),
            }
        )
    return items


def enrich_thread_context(messages: list[dict[str, Any]], args: argparse.Namespace, config: dict[str, Any]) -> list[dict[str, Any]]:
    if args.expand_threads is False:
        return messages
    if args.expand_threads is None and not config["defaults"].get("expand_threads", True):
        return messages
    cache: dict[str, list[dict[str, Any]]] = {}
    for message in messages:
        thread_id = message.get("thread_id")
        if not thread_id:
            continue
        if thread_id not in cache:
            cache[thread_id] = fetch_thread_context(thread_id, args)
        message["thread_context"] = cache[thread_id]
    return messages


def build_signals(messages: list[dict[str, Any]], config: dict[str, Any]) -> list[dict[str, Any]]:
    signals = []
    strategy = config.get("strategy", {})
    for idx, message in enumerate(messages, start=1):
        if message.get("dry_run_cmd"):
            signals.append(
                {
                    "signal_id": f"dry-run-{idx:03d}",
                    "category": "noise",
                    "priority": "P3",
                    "source_type": message.get("source_type", ""),
                    "source_name": message.get("source_name", ""),
                    "time": "",
                    "sender": "",
                    "summary": message["dry_run_cmd"],
                    "suggested_workflow": "ignore",
                    "evidence_link": "",
                    "target_context": "None",
                    "write_policy": "no_write",
                }
            )
            continue
        cls = classify(message, strategy)
        signal = {
            "signal_id": f"sig-{idx:03d}",
            **message,
            **cls,
            "suggested_owner": "Unknown",
            "target_context": {
                "action": "Review Queue",
                "requirement": "Requirement Intake",
                "knowledge": "Knowledge Feedback",
                "noise": "None",
            }.get(cls["category"], "None"),
            "write_policy": "proposal_only" if cls["category"] in ("action", "requirement", "knowledge") else "no_write",
        }
        signals.append(signal)
    return signals


def signal_text(signal: dict[str, Any]) -> str:
    thread_text = " ".join(item.get("content_clean", "") for item in signal.get("thread_context", []))
    return f"{signal.get('source_name', '')} {signal.get('summary', '')} {signal.get('content_clean', '')} {thread_text}"


def dynamic_topic_rule(signal: dict[str, Any]) -> dict[str, Any]:
    source = signal.get("source_name") or signal.get("source_type") or "Unknown Source"
    category = signal.get("category") or "signal"
    summary = trim(strip_urls(signal.get("summary") or signal.get("content_clean") or ""), 42)
    category_label = {
        "action": "待确认事项",
        "requirement": "需求讨论",
        "knowledge": "知识线索",
    }.get(category, "PM 信号")
    topic_text = summary or category_label
    target_context = {
        "action": "Review Queue",
        "requirement": "Requirement Intake / Workflow State",
        "knowledge": "Knowledge Feedback",
    }.get(category, "Review Queue")
    knowledge_value = "可沉淀" if category == "knowledge" else "待确认"
    return {
        "id": f"dynamic_{stable_slug(source)}_{category}_{stable_slug(topic_text)}",
        "title": topic_text,
        "module": source,
        "target_context": target_context,
        "keywords": [],
        "insight": f"{source} 出现需要 PM 判断的议题，核心讨论是「{topic_text}」。",
        "candidate_conclusion": f"「{topic_text}」需要明确 Owner、结论口径和下一步动作；只有形成稳定判断后才进入知识沉淀。",
        "knowledge_value": knowledge_value,
        "todo": f"确认「{topic_text}」的 Owner、结论口径和下一步动作；必要时进入 Review Queue。",
    }


def topic_rule(signal: dict[str, Any]) -> dict[str, Any]:
    text = signal_text(signal).lower()
    for rule in TOPIC_RULES:
        if any(keyword.lower() in text for keyword in rule["keywords"]):
            return rule
    if signal.get("category") in ("action", "requirement", "knowledge"):
        return dynamic_topic_rule(signal)
    return {
        "id": "other",
        "title": "其他 PM 信号",
        "module": "待判断",
        "target_context": "Review Queue",
        "keywords": [],
        "insight": "存在零散 PM 信号，但需要人工判断是否和当前模块或 OKR 相关。",
        "candidate_conclusion": "零散信号只有在能映射到模块、OKR、项目或明确 Owner 时才进入 Review Queue；否则只保留在短期证据中。",
        "knowledge_value": "待判断",
        "todo": "只保留和当前模块、OKR 或正在推进的需求相关的信号。",
    }


def evidence(signal: dict[str, Any]) -> str:
    if signal.get("evidence_link"):
        return f"[{signal.get('source_name') or 'source'} {signal.get('time') or ''}]({signal['evidence_link']})"
    return signal.get("message_id", "")


def topic_score(signals: list[dict[str, Any]]) -> float:
    weights = {"action": 3.0, "requirement": 3.0, "knowledge": 2.0, "noise": 0.3}
    return sum(weights.get(s.get("category"), 0.0) for s in signals)


def signal_importance(signal: dict[str, Any]) -> tuple[int, int]:
    category_weight = {"action": 4, "requirement": 4, "knowledge": 3, "noise": 0}
    priority_weight = {"P0": 4, "P1": 3, "P2": 2, "P3": 0}
    return (
        category_weight.get(signal.get("category"), 0),
        priority_weight.get(signal.get("priority"), 0),
    )


def has_question(signal: dict[str, Any]) -> bool:
    text = strip_urls(signal_text(signal))
    sender = signal.get("sender", "")
    if sender.startswith("cli_") or contains_any(text, ["资讯简报", "文章摘要", "vol.", "报警形式"]):
        return False
    return any(mark in text for mark in ["?", "？", "是不是", "要不要", "如何", "怎么", "多少", "是否"])


def build_topics(signals: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Any]] = {}
    for signal in signals:
        rule = topic_rule(signal)
        if rule["id"] == "other" and signal.get("category") not in ("action", "requirement"):
            continue
        bucket = grouped.setdefault(rule["id"], {"rule": rule, "signals": []})
        bucket["signals"].append(signal)

    topics = []
    for bucket in grouped.values():
        items = bucket["signals"]
        if not items:
            continue
        rule = bucket["rule"]
        ranked_items = sorted(items, key=signal_importance, reverse=True)
        counts = {c: len([s for s in ranked_items if s.get("category") == c]) for c in ["action", "requirement", "knowledge", "noise"]}
        evidence_items = [evidence(s) for s in ranked_items if evidence(s)]
        primary_evidence_items = [evidence(s) for s in ranked_items if evidence(s) and s.get("category") != "noise"]
        if primary_evidence_items:
            evidence_items = primary_evidence_items
        question_items = [s for s in ranked_items if has_question(s)]
        knowledge_items = [s for s in ranked_items if s.get("category") == "knowledge" or contains_any(signal_text(s), ["结论", "口径", "目前", "准确率", "账单", "成本", "阈值", "是的"])]
        action_items = [s for s in ranked_items if s.get("category") in ("action", "requirement") or question_items]
        topics.append(
            {
                "id": rule["id"],
                "title": rule["title"],
                "module": rule["module"],
                "target_context": rule["target_context"],
                "insight": rule["insight"],
                "candidate_conclusion": rule.get("candidate_conclusion", rule["insight"]),
                "knowledge_value": rule.get("knowledge_value"),
                "todo": rule["todo"],
                "counts": counts,
                "score": topic_score(items),
                "signals": ranked_items,
                "questions": question_items[:3],
                "knowledge": knowledge_items[:4],
                "actions": action_items[:4],
                "evidence": evidence_items[:4],
            }
        )
    return sorted(topics, key=lambda t: t["score"], reverse=True)


def md_escape(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\n", " ")


def xml_escape(text: str) -> str:
    return escape(text or "", quote=False)


def xml_attr(text: str) -> str:
    return escape(text or "", quote=True)


def compact_evidence(items: list[str]) -> str:
    return "<br/>".join(items[:3]) if items else ""


def render_topic_table(topics: list[dict[str, Any]]) -> str:
    if not topics:
        return "_None._\n"
    rows = ["| Topic | Insight | Related Module | Knowledge Value | Evidence |", "| --- | --- | --- | --- | --- |"]
    for topic in topics:
        knowledge_value = topic.get("knowledge_value") or ("可沉淀" if topic["knowledge"] else ("需跟进后沉淀" if topic["actions"] else "观察"))
        rows.append(
            "| {topic} | {insight} | {module} | {value} | {evidence} |".format(
                topic=md_escape(topic["title"]),
                insight=md_escape(topic["insight"]),
                module=md_escape(topic["module"]),
                value=knowledge_value,
                evidence=compact_evidence(topic["evidence"]),
            )
        )
    return "\n".join(rows) + "\n"


def render_conclusions(topics: list[dict[str, Any]]) -> str:
    rows = ["| Topic | Candidate Conclusion | Target Context | Evidence |", "| --- | --- | --- | --- |"]
    found = False
    for topic in topics:
        if topic["id"] == "other":
            continue
        if not (topic["knowledge"] or topic["actions"]):
            continue
        found = True
        rows.append(
            "| {topic} | {summary} | {target} | {evidence} |".format(
                topic=md_escape(topic["title"]),
                summary=md_escape(topic.get("candidate_conclusion", topic["insight"])),
                target=md_escape(topic["target_context"]),
                evidence=compact_evidence(topic["evidence"]),
            )
        )
    return ("\n".join(rows) + "\n") if found else "_None._\n"


def render_todos(topics: list[dict[str, Any]]) -> str:
    rows = ["| Priority | Todo | Suggested Owner | Related Module | Evidence |", "| --- | --- | --- | --- | --- |"]
    found = False
    for topic in topics:
        if not topic["actions"]:
            continue
        found = True
        priority = "P1" if topic["counts"]["action"] or topic["counts"]["requirement"] else "P2"
        rows.append(
            "| {priority} | {todo} | {owner} | {module} | {evidence} |".format(
                priority=priority,
                todo=md_escape(topic["todo"]),
                owner="PM / Module Owner",
                module=md_escape(topic["module"]),
                evidence=compact_evidence(topic["evidence"]),
            )
        )
    return ("\n".join(rows) + "\n") if found else "_None._\n"


def render_open_questions(topics: list[dict[str, Any]]) -> str:
    rows = ["| Topic | Question / Missing Context | Suggested Route | Evidence |", "| --- | --- | --- | --- |"]
    found = False
    for topic in topics:
        for signal in topic["questions"][:3]:
            found = True
            rows.append(
                "| {topic} | {question} | {route} | {evidence} |".format(
                    topic=md_escape(topic["title"]),
                    question=md_escape(trim(signal.get("summary", ""), 180)),
                    route="Review Queue / Clarify",
                    evidence=evidence(signal),
                )
            )
    return ("\n".join(rows) + "\n") if found else "_None._\n"


def render_evidence_appendix(topics: list[dict[str, Any]]) -> str:
    rows = ["| Topic | Category | Source | Time | Sender | Summary | Evidence |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for topic in topics:
        for signal in topic["signals"][:5]:
            rows.append(
                "| {topic} | {category} | {source} | {time} | {sender} | {summary} | {evidence} |".format(
                    topic=md_escape(topic["title"]),
                    category=signal.get("category", ""),
                    source=md_escape(signal.get("source_name", "")),
                    time=signal.get("time", ""),
                    sender=md_escape(signal.get("sender", "")),
                    summary=md_escape(trim(signal.get("summary", ""), 140)),
                    evidence=evidence(signal),
                )
            )
    return "\n".join(rows) + "\n" if len(rows) > 2 else "_None._\n"


def summarize_sources(signals: list[dict[str, Any]]) -> str:
    sources = []
    for signal in signals:
        source = signal.get("source_name") or signal.get("source_type")
        if source and source not in sources:
            sources.append(source)
    return "、".join(sources) if sources else "Unknown"


def summarize_source_counts(signals: list[dict[str, Any]]) -> str:
    if not signals:
        return "未读取到消息"
    counts: dict[str, int] = {}
    for signal in signals:
        source = signal.get("source_name") or signal.get("source_type") or "Unknown"
        counts[source] = counts.get(source, 0) + 1
    return "；".join(f"{source} {count} 条" for source, count in counts.items())


def summarize_time_window(signals: list[dict[str, Any]]) -> str:
    times = sorted(t for t in (signal.get("time") for signal in signals) if t)
    if not times:
        return "Unknown"
    return f"{times[0]} - {times[-1]}"


def markdown_table(signals: list[dict[str, Any]], category: str) -> str:
    rows = [s for s in signals if s.get("category") == category]
    if not rows:
        return "_None._\n"
    out = ["| Priority | Source | Time | Sender | Signal | Workflow | Evidence |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for s in rows:
        evidence = f"[link]({s.get('evidence_link')})" if s.get("evidence_link") else s.get("message_id", "")
        out.append(
            "| {priority} | {source} | {time} | {sender} | {summary} | {workflow} | {evidence} |".format(
                priority=s.get("priority", ""),
                source=(s.get("source_name") or s.get("source_type") or "").replace("|", "\\|"),
                time=s.get("time", ""),
                sender=(s.get("sender") or "").replace("|", "\\|"),
                summary=(s.get("summary") or "").replace("|", "\\|"),
                workflow=s.get("suggested_workflow", ""),
                evidence=evidence,
            )
        )
    return "\n".join(out) + "\n"


def brief_sources(topic: dict[str, Any], limit: int = 1) -> str:
    return "；".join(topic.get("evidence", [])[:limit]) or "No source"


def topic_sources(topic: dict[str, Any], limit: int = 2) -> str:
    sources = []
    for signal in topic.get("signals", []):
        source = signal.get("source_name") or signal.get("source_type")
        if source and source not in sources:
            sources.append(source)
    shown = sources[:limit]
    suffix = f" 等 {len(sources)} 个来源" if len(sources) > limit else ""
    return "、".join(shown) + suffix if shown else "Unknown"


def topic_discussion(topic: dict[str, Any], limit: int = 2) -> str:
    summaries = []
    for signal in topic.get("signals", []):
        summary = trim(strip_urls(signal.get("summary") or signal.get("content_clean") or ""), 64)
        if summary and summary not in summaries:
            summaries.append(summary)
        if len(summaries) >= limit:
            break
    return " / ".join(summaries) if summaries else topic.get("title", "")


def discussion_overview(topics: list[dict[str, Any]], limit: int = 5) -> str:
    if not topics:
        return "未识别到可推进议题"
    rows = []
    for topic in topics[:limit]:
        rows.append(f"{topic_sources(topic, 1)}：{topic['title']}（{len(topic.get('signals', []))}条）")
    if len(topics) > limit:
        rows.append(f"另有 {len(topics) - limit} 个议题在 JSON 详情中")
    return "；".join(rows)


def brief_context(topic: dict[str, Any]) -> str:
    return f"来源：{topic_sources(topic)}；讨论：{topic_discussion(topic)}"


def evidence_xml(item: str) -> str:
    match = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", item.strip())
    if not match:
        return xml_escape(item)
    label, href = match.groups()
    return f'<a href="{xml_attr(href)}">{xml_escape(label)}</a>'


def brief_sources_xml(topic: dict[str, Any], limit: int = 1) -> str:
    items = topic.get("evidence", [])[:limit]
    return "；".join(evidence_xml(item) for item in items) or "No source"


def render_brief_items(topics: list[dict[str, Any]]) -> str:
    if not topics:
        return "- 无明确信号。\n"
    rows = []
    visible_topics = topics[: BRIEF_SECTION_LIMIT - 1] if len(topics) > BRIEF_SECTION_LIMIT else topics[:BRIEF_SECTION_LIMIT]
    for topic in visible_topics:
        rows.append(
            "- **{topic}**：{conclusion}（{context}；证据：{sources}）".format(
                topic=md_escape(topic["title"]),
                conclusion=md_escape(trim(topic.get("candidate_conclusion") or topic["insight"], 110)),
                context=md_escape(brief_context(topic)),
                sources=brief_sources(topic),
            )
        )
    if len(topics) > BRIEF_SECTION_LIMIT:
        rows.append(f"- 另有 {len(topics) - len(visible_topics)} 个低优先级 topic，保留在 JSON 详情中。")
    return "\n".join(rows) + "\n"


def render_brief_todos(topics: list[dict[str, Any]]) -> str:
    todo_topics = [topic for topic in topics if topic["actions"]]
    if not todo_topics:
        return "- 无需要你关注的 TODO。\n"
    rows = []
    visible_topics = todo_topics[: BRIEF_SECTION_LIMIT - 1] if len(todo_topics) > BRIEF_SECTION_LIMIT else todo_topics[:BRIEF_SECTION_LIMIT]
    for topic in visible_topics:
        priority = "P1" if topic["counts"]["action"] or topic["counts"]["requirement"] else "P2"
        rows.append(
            "- **{priority}｜{topic}**：{todo}（{context}；证据：{sources}）".format(
                priority=priority,
                topic=md_escape(topic["title"]),
                todo=md_escape(trim(topic["todo"], 110)),
                context=md_escape(brief_context(topic)),
                sources=brief_sources(topic),
            )
        )
    if len(todo_topics) > BRIEF_SECTION_LIMIT:
        rows.append(f"- 另有 {len(todo_topics) - len(visible_topics)} 个 TODO，保留在 JSON 详情中。")
    return "\n".join(rows) + "\n"


def render_brief_knowledge(topics: list[dict[str, Any]]) -> str:
    knowledge_topics = [
        topic
        for topic in topics
        if topic["id"] != "other"
        and (
            topic.get("counts", {}).get("knowledge", 0) > 0
            or topic.get("knowledge_value") in ("可沉淀", "需跟进后沉淀", "行业观察，待关联规划")
        )
    ]
    if not knowledge_topics:
        return "- 暂无可补充到知识库的内容。\n"
    rows = []
    visible_topics = knowledge_topics[: BRIEF_SECTION_LIMIT - 1] if len(knowledge_topics) > BRIEF_SECTION_LIMIT else knowledge_topics[:BRIEF_SECTION_LIMIT]
    for topic in visible_topics:
        rows.append(
            "- **{target}**：{conclusion}（议题：{topic}；{context}；证据：{sources}）".format(
                target=md_escape(topic["target_context"]),
                topic=md_escape(topic["title"]),
                conclusion=md_escape(trim(topic.get("candidate_conclusion") or topic["insight"], 110)),
                context=md_escape(brief_context(topic)),
                sources=brief_sources(topic),
            )
        )
    if len(knowledge_topics) > BRIEF_SECTION_LIMIT:
        rows.append(f"- 另有 {len(knowledge_topics) - len(visible_topics)} 条知识候选，保留在 JSON 详情中。")
    return "\n".join(rows) + "\n"


def render_daily_brief(signals: list[dict[str, Any]]) -> str:
    topics = build_topics(signals)
    todo_count = len([topic for topic in topics if topic["actions"]])
    lines = [
        "# PM Daily Brief",
        "",
        f"时间：{summarize_time_window(signals)}  ",
        f"阅读范围：{summarize_source_counts(signals)}  ",
        f"讨论主题：{discussion_overview(topics)}  ",
        f"概览：{len(signals)} 条消息 -> {len(topics)} 个重点信号，{todo_count} 个 TODO",
        "",
        "## 1. 需要关注的结论 / Insights",
        "",
        render_brief_items(topics),
        "## 2. 需要你关注的 TODO",
        "",
        render_brief_todos(topics),
        "## 3. 可以补充到知识库的内容",
        "",
        render_brief_knowledge(topics),
        "> 详细原始信号、分类、证据列表保留在 JSON 详情中；每日简报默认只展示 PM 需要扫一眼的信息。",
        "",
    ]
    return "\n".join(lines)


def render_markdown(signals: list[dict[str, Any]]) -> str:
    return render_daily_brief(signals)


def render_xml_list(items: list[str]) -> str:
    if not items:
        return "<p>无明确信号。</p>"
    return "<ul>" + "".join(f"<li>{item}</li>" for item in items) + "</ul>"


def render_feishu_doc_xml(signals: list[dict[str, Any]], title: str | None = None, title_prefix: str = "PM Daily Brief") -> str:
    topics = build_topics(signals)
    todo_topics = [topic for topic in topics if topic["actions"]]
    knowledge_topics = [
        topic
        for topic in topics
        if topic["id"] != "other"
        and (
            topic.get("counts", {}).get("knowledge", 0) > 0
            or topic.get("knowledge_value") in ("可沉淀", "需跟进后沉淀", "行业观察，待关联规划")
        )
    ]
    if not title:
        today = dt.datetime.now(tzinfo(DEFAULT_CONFIG["timezone"])).strftime("%Y-%m-%d")
        title = f"{title_prefix} - {today}"

    visible_topics = topics[: BRIEF_SECTION_LIMIT - 1] if len(topics) > BRIEF_SECTION_LIMIT else topics[:BRIEF_SECTION_LIMIT]
    visible_todo_topics = todo_topics[: BRIEF_SECTION_LIMIT - 1] if len(todo_topics) > BRIEF_SECTION_LIMIT else todo_topics[:BRIEF_SECTION_LIMIT]
    visible_knowledge_topics = (
        knowledge_topics[: BRIEF_SECTION_LIMIT - 1] if len(knowledge_topics) > BRIEF_SECTION_LIMIT else knowledge_topics[:BRIEF_SECTION_LIMIT]
    )

    insight_items = [
        "<b>{topic}</b>：{conclusion}（来源：{source_name}；讨论：{discussion}；证据：{source}）".format(
            topic=xml_escape(topic["title"]),
            conclusion=xml_escape(trim(topic.get("candidate_conclusion") or topic["insight"], 110)),
            source_name=xml_escape(topic_sources(topic)),
            discussion=xml_escape(topic_discussion(topic)),
            source=brief_sources_xml(topic),
        )
        for topic in visible_topics
    ]
    if len(topics) > BRIEF_SECTION_LIMIT:
        insight_items.append(f"另有 {len(topics) - len(visible_topics)} 个低优先级 topic，保留在 JSON 详情中。")
    todo_items = [
        "<b>{priority}｜{topic}</b>：{todo}（来源：{source_name}；讨论：{discussion}；证据：{source}）".format(
            priority="P1" if topic["counts"]["action"] or topic["counts"]["requirement"] else "P2",
            topic=xml_escape(topic["title"]),
            todo=xml_escape(trim(topic["todo"], 110)),
            source_name=xml_escape(topic_sources(topic)),
            discussion=xml_escape(topic_discussion(topic)),
            source=brief_sources_xml(topic),
        )
        for topic in visible_todo_topics
    ]
    if len(todo_topics) > BRIEF_SECTION_LIMIT:
        todo_items.append(f"另有 {len(todo_topics) - len(visible_todo_topics)} 个 TODO，保留在 JSON 详情中。")
    knowledge_items = [
        "<b>{target}</b>：{conclusion}（议题：{topic}；来源：{source_name}；讨论：{discussion}；证据：{source}）".format(
            target=xml_escape(topic["target_context"]),
            topic=xml_escape(topic["title"]),
            conclusion=xml_escape(trim(topic.get("candidate_conclusion") or topic["insight"], 110)),
            source_name=xml_escape(topic_sources(topic)),
            discussion=xml_escape(topic_discussion(topic)),
            source=brief_sources_xml(topic),
        )
        for topic in visible_knowledge_topics
    ]
    if len(knowledge_topics) > BRIEF_SECTION_LIMIT:
        knowledge_items.append(f"另有 {len(knowledge_topics) - len(visible_knowledge_topics)} 条知识候选，保留在 JSON 详情中。")

    return "\n".join(
        [
            f"<title>{xml_escape(title)}</title>",
            '<callout emoji="📌" background-color="light-blue" border-color="blue">',
            f"<p><b>时间</b>：{xml_escape(summarize_time_window(signals))}</p>",
            f"<p><b>阅读范围</b>：{xml_escape(summarize_source_counts(signals))}</p>",
            f"<p><b>讨论主题</b>：{xml_escape(discussion_overview(topics))}</p>",
            f"<p><b>概览</b>：{len(signals)} 条消息 -> {len(topics)} 个重点信号，{len(todo_topics)} 个 TODO</p>",
            "</callout>",
            "<h2>1. 需要关注的结论 / Insights</h2>",
            render_xml_list(insight_items),
            "<h2>2. 需要你关注的 TODO</h2>",
            render_xml_list(todo_items or ["无需要你关注的 TODO。"]),
            "<h2>3. 可以补充到知识库的内容</h2>",
            render_xml_list(knowledge_items or ["暂无可补充到知识库的内容。"]),
            '<p><span text-color="gray">详细原始信号、分类、证据列表保留在 JSON 详情中；飞书文档默认只展示 PM 需要扫一眼的信息。</span></p>',
        ]
    )


def create_feishu_doc(
    xml_content: str,
    *,
    parent_token: str | None = None,
    parent_position: str | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    cmd = ["lark-cli", "docs", "+create", "--api-version", "v2", "--as", "user", "--content", xml_content, "--format", "json"]
    if parent_token:
        cmd.extend(["--parent-token", parent_token])
    elif parent_position:
        cmd.extend(["--parent-position", parent_position])
    return run_json(cmd, dry_run)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a PM Signal Inbox from Feishu chats and @me messages.")
    parser.add_argument("--mode", choices=["at-me", "chat", "all"], default="all")
    parser.add_argument("--config")
    parser.add_argument("--chat-id")
    parser.add_argument("--chat-name")
    parser.add_argument("--start")
    parser.add_argument("--end")
    parser.add_argument("--lookback-hours", type=int)
    parser.add_argument("--page-size", type=int)
    parser.add_argument("--page-limit", type=int)
    parser.add_argument("--expand-threads", dest="expand_threads", action="store_true", default=None)
    parser.add_argument("--no-expand-threads", dest="expand_threads", action="store_false")
    parser.add_argument("--output-md")
    parser.add_argument("--output-json")
    parser.add_argument("--delivery", choices=["markdown", "feishu-doc", "both"])
    parser.add_argument("--output-feishu-doc", action="store_true")
    parser.add_argument("--feishu-parent-token")
    parser.add_argument("--feishu-parent-position")
    parser.add_argument("--feishu-title")
    parser.add_argument("--output-doc-json")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--print-default-config", action="store_true")
    args = parser.parse_args()

    if args.print_default_config:
        print(json.dumps(DEFAULT_CONFIG, ensure_ascii=False, indent=2))
        return 0

    config = load_config(args.config)
    messages = collect_messages(args, config)
    messages = enrich_thread_context(messages, args, config)
    signals = build_signals(messages, config)
    topics = build_topics(signals)
    md = render_markdown(signals)
    delivery = args.delivery or config.get("delivery", {}).get("primary", "feishu_doc")
    should_create_doc = args.output_feishu_doc or delivery in ("feishu_doc", "feishu-doc", "both")
    doc_result: dict[str, Any] | None = None

    if should_create_doc:
        feishu_config = config.get("delivery", {}).get("feishu_doc", {})
        title_prefix = feishu_config.get("title_prefix", "PM Daily Brief")
        xml = render_feishu_doc_xml(signals, title=args.feishu_title, title_prefix=title_prefix)
        doc_result = create_feishu_doc(
            xml,
            parent_token=args.feishu_parent_token,
            parent_position=args.feishu_parent_position or feishu_config.get("parent_position"),
            dry_run=args.dry_run,
        )

    if args.output_json:
        Path(args.output_json).write_text(json.dumps({"signals": signals, "topics": topics, "feishu_doc": doc_result}, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.output_md:
        Path(args.output_md).write_text(md, encoding="utf-8")
    if args.output_doc_json and doc_result is not None:
        Path(args.output_doc_json).write_text(json.dumps(doc_result, ensure_ascii=False, indent=2), encoding="utf-8")
    if doc_result is not None:
        url = doc_result.get("data", {}).get("document", {}).get("url")
        print(url or json.dumps(doc_result, ensure_ascii=False))
    elif not args.output_json and not args.output_md:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
