#!/usr/bin/env python3
"""
pm-knowledge-distiller — Distill domain knowledge from structured Doc Understanding Packs.

Full 3-step pipeline:
  Step 1: feishu2structured --multimodal → Doc Understanding Pack
  Step 2: pm-knowledge-distiller (this script)
          → 蒸馏报告 + Style Context patch
          → ★ Human Review Gate ★
  Step 3: structured2feishu → 更新飞书 One Page + Style Context

Usage:
  # Full pipeline: distill a PRD → update existing Feishu docs
  python pm-knowledge-distiller.py \
    --pack prd-pack.json \
    --domain-one-page domain.md \
    --style-context style.md \
    --author "王保泰" \
    --feishu-doc "DOMAIN_DOC_TOKEN" \
    --style-doc "STYLE_DOC_TOKEN"

  # Output Markdown for review (before Step 3)
  python pm-knowledge-distiller.py \
    --pack prd-pack.json \
    --domain-one-page domain.md \
    --style-context style.md \
    --output-md ./distilled-review.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Optional


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Distill PM domain knowledge from Doc Packs.")
    p.add_argument("--pack", type=Path, required=True, help="Doc Understanding Pack JSON.")
    p.add_argument("--domain-one-page", type=Path, help="Existing One Page Markdown snapshot. Kept for backward compatibility.")
    p.add_argument("--style-context", type=Path, help="Existing Style Context (Markdown).")
    p.add_argument("--experiment-results", type=Path, help="Experiment conclusion Pack (optional).")
    p.add_argument("--author", help="Author name for style extraction.")
    p.add_argument("--output-md", type=Path, help="Output distillation report as Markdown (for review).")
    p.add_argument("--feishu-doc", help="Feishu One Page token to update.")
    p.add_argument("--style-doc", help="Feishu Style Context token to update.")
    p.add_argument("--feishu-title", help="Title for new Feishu doc (if no existing doc).")
    return p.parse_args()


# ---------------------------------------------------------------------------
# Core distillation
# ---------------------------------------------------------------------------
def load_pack(path: Path) -> dict:
    """Load a Doc Understanding Pack JSON."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("blocks", data if isinstance(data, list) else [])


def load_domain_one_page(path: Path) -> str:
    """Load One Page content (Markdown snapshot)."""
    return path.read_text(encoding="utf-8")


def extract_all_text(blocks: list[dict]) -> str:
    """Extract all text from blocks."""
    text = ""
    for b in blocks:
        if b.get("type") in ("paragraph", "heading"):
            text += b.get("text", "") + "\n"
        elif b.get("type") in ("unordered_list", "ordered_list"):
            for item in b.get("items", []):
                text += str(item) + "\n"
        elif b.get("type") == "table":
            if b.get("headers"):
                text += " | ".join(h.get("text", "") if isinstance(h, dict) else str(h) for h in b["headers"]) + "\n"
            for row in b.get("rows", []):
                text += " | ".join(c.get("text", "") if isinstance(c, dict) else str(c) for c in row) + "\n"
    return text


def extract_glossary_terms(blocks: list[dict]) -> list[dict]:
    """Extract new domain terms, filtering out generic acronyms."""
    text = extract_all_text(blocks)
    terms = []

    # Generic acronyms to skip (not domain-specific)
    generic = {'TBD', 'POC', 'RD', 'SQL', 'API', 'MVP', 'OKR', 'DAU', 'GMV',
               'UGC', 'PGC', 'ROW', 'WIP', 'GSB', 'AB', 'PRD', 'P0', 'P1', 'P2',
               'SLA', 'RAG', 'LLM', 'MLLM', 'NPS', 'SFX', 'BGM', 'FE', 'QA', 'DS'}

    # English acronyms in Chinese text - filter generics
    acronyms = re.findall(r'[A-Z]{2,}(?:\s*[（(][^）)]+[）)])?', text)
    for a in set(acronyms):
        term = a.strip()
        # Keep if: longer than 3 chars, NOT in generic list, or has Chinese definition
        if len(term) > 3 and term not in generic:
            terms.append({"term": term, "source": "acronym"})
        elif term in generic:
            pass  # skip
        elif len(term) <= 3 and term not in generic:
            terms.append({"term": term, "source": "acronym"})

    # Key concepts in quotes
    quoted = re.findall(r'[「「]([^」」]+)[」」]', text)
    for q in set(quoted):
        if len(q) > 1:
            terms.append({"term": q, "source": "quote"})

    # Architecture-level concepts (capitalized multi-word)
    arch_terms = re.findall(r'(Music\s*Agent|SmartClip|AutoCut|Editor\s*Pro|MAE|MusicLLM|Sound\s*Harbor|Orchestrat\w+\s*Agent)', text, re.IGNORECASE)
    for a in set(arch_terms):
        terms.append({"term": a, "source": "architecture"})

    return terms[:20]


def extract_metrics(blocks: list[dict]) -> list[dict]:
    """Extract metric-related data from blocks."""
    text = extract_all_text(blocks)
    metrics = []

    # Find percentage patterns
    pcts = re.findall(r'(\d+\.?\d*%)', text)
    for p in set(pcts):
        metrics.append({"value": p, "type": "percentage"})

    # Find growth patterns
    growths = re.findall(r'([+-]\d+\.?\d*%)', text)
    for g in set(growths):
        metrics.append({"value": g, "type": "growth"})

    return metrics


def extract_decisions(blocks: list[dict]) -> list[str]:
    """Extract decision-related content."""
    text = extract_all_text(blocks)
    decisions = []

    # Find decision markers
    for pattern in [r'✅.*', r'方案[一二三].*', r'建议.*', r'结论.*']:
        matches = re.findall(pattern, text)
        decisions.extend(matches)

    return decisions[:10]


def detect_conflicts(new_blocks: list[dict], domain_text: str) -> list[dict]:
    """Detect conflicts between new doc and existing One Page."""
    new_text = extract_all_text(new_blocks)
    conflicts = []

    # Check metric contradictions
    new_metrics = set(re.findall(r'通过率.*?(\d+\.?\d*%)', new_text))
    old_metrics = set(re.findall(r'通过率.*?(\d+\.?\d*%)', domain_text))

    for nm in new_metrics:
        if any(abs(float(nm.strip('%')) - float(om.strip('%'))) > 15 for om in old_metrics):
            conflicts.append({
                "type": "metric_shift",
                "new_value": nm,
                "old_values": list(old_metrics),
                "note": "通过率出现显著变化"
            })

    # Check terminology consistency
    return conflicts


def extract_style(blocks: list[dict]) -> dict:
    """Extract writing style beyond formatting metrics."""
    paragraphs = [b for b in blocks if b.get("type") == "paragraph"]
    tables = [b for b in blocks if b.get("type") == "table"]
    headings = [b for b in blocks if b.get("type") == "heading"]

    p_lengths = [len(b.get("text", "")) for b in paragraphs if b.get("text")]
    bold_count = sum(1 for b in paragraphs if b.get("has_bold"))
    all_text = extract_all_text(blocks)
    cjk = sum(1 for ch in all_text if '一' <= ch <= '鿿')
    total = max(len(all_text.strip()), 1)

    # Detect narrative structure
    h2_texts = [h.get("text", "") for h in headings if h.get("level") == 2]
    has_problem_section = any("背景" in h or "问题" in h or "Background" in h for h in h2_texts)
    has_solution_compare = any("方案" in h or "对比" in h or "选型" in h or "评估" in h for h in h2_texts)
    has_feature_list = any("功能" in h or "清单" in h or "Feature" in h for h in h2_texts)
    has_error_handling = any("异常" in h or "兜底" in h or "fail" in h.lower() for h in h2_texts)
    has_sla = bool(re.search(r'[Ll]atenc[yc].*?\d+[sm]|timeout|超时|SLA', all_text))

    # Detect decision style
    decision_style = "undetermined"
    if has_solution_compare:
        decision_style = "comparison-driven"  # 方案对比型 - 王保泰
    elif has_error_handling or has_sla:
        decision_style = "engineering-driven"  # 工程驱动型 - 杨雯榆
    elif has_feature_list:
        decision_style = "feature-driven"  # 功能驱动型

    # Detect language pattern
    ascii_chars = sum(1 for ch in all_text if ch.isascii() and ch.isalpha())
    is_bilingual = ascii_chars / max(total, 1) > 0.3 and cjk / max(total, 1) > 0.2

    return {
        "avg_paragraph_chars": round(sum(p_lengths) / len(p_lengths), 1) if p_lengths else 0,
        "bold_ratio": round(bold_count / len(paragraphs), 2) if paragraphs else 0,
        "table_count": len(tables),
        "heading_depth": max((h["level"] for h in headings), default=2),
        "cjk_ratio": round(cjk / total, 2),
        "is_bilingual": is_bilingual,
        "narrative_structure": {
            "has_problem_section": has_problem_section,
            "has_solution_compare": has_solution_compare,
            "has_feature_list": has_feature_list,
            "has_error_handling": has_error_handling,
            "has_sla_requirements": has_sla,
        },
        "decision_style": decision_style,
        "h2_sections": h2_texts[:8],
    }


def aggregate_learnings(blocks: list[dict], domain_text: str) -> dict:
    """Aggregate learnings: judge criteria, principles, examples."""
    text = extract_all_text(blocks)

    # Judge criteria candidates — recurring quality issues
    quality_signals = {
        "付费": "检查付费歌曲比例是否影响用户体验",
        "标签": "检查标签口径是否场景化适配",
        "通过率": "检查通过率是否达到场景最低要求",
        "库存": "检查特定风格曲库库存是否充足",
        "本地化": "检查多语言/多地区内容覆盖",
        "热度": "检查热度信号是否引入多源数据",
    }
    judge_criteria = []
    for kw, rule in quality_signals.items():
        if kw in text:
            judge_criteria.append({"keyword": kw, "rule": rule, "frequency": text.count(kw)})
    judge_criteria.sort(key=lambda x: -x["frequency"])

    # Principle candidates
    principle_patterns = [
        (r"多维.*优于|完整.*优于", "多维组合优化优于单维度优化"),
        (r"能力.*应用|场景.*无关", "核心能力与业务场景解耦"),
        (r"评测.*实验|GSB.*AB", "效果验证：离线评测→在线实验"),
    ]
    principles = []
    for pattern, desc in principle_patterns:
        if re.search(pattern, text):
            principles.append({"description": desc})

    return {
        "judge_criteria_candidates": judge_criteria,
        "principle_candidates": principles,
    }


# ---------------------------------------------------------------------------
# Output generation
# ---------------------------------------------------------------------------
def generate_markdown_patch(
    pack_blocks: list[dict],
    domain_text: str,
    learnings: dict,
    style: dict,
    conflicts: list[dict],
    decisions: list[str],
    new_terms: list[dict],
    metrics: list[dict],
) -> str:
    """Generate a Markdown patch with distilled knowledge."""
    sections = []

    # Title from document
    title = ""
    for b in pack_blocks:
        if b.get("type") == "title":
            title = b.get("text", "")
            break
    if not title:
        for b in pack_blocks:
            if b.get("type") == "heading" and b.get("level") <= 2:
                title = b.get("text", "")
                break

    sections.append(f"# 蒸馏报告 // Distillation Report\n")
    sections.append(f"**来源文档**：{title}\n")

    # New terms
    if new_terms:
        sections.append("## 新术语\n")
        for t in new_terms[:10]:
            sections.append(f"- `{t['term']}`")
        sections.append("")

    # New metrics
    if metrics:
        sections.append("## 指标数据\n")
        for m in metrics:
            sections.append(f"- {m['value']} ({m['type']})")
        sections.append("")

    # Key decisions
    if decisions:
        sections.append("## 关键决策\n")
        for d in decisions[:5]:
            sections.append(f"- {d}")
        sections.append("")

    # Conflicts with existing domain knowledge
    if conflicts:
        sections.append("## ⚠️ 冲突标记\n")
        for c in conflicts:
            sections.append(f"- **{c['type']}**：{c.get('note', '')}")
        sections.append("")

    # One Page update suggestions
    sections.append("## One Page 更新建议\n")
    sections.append("### 能力层\n")
    sections.append("*(待人工确认后填写)*\n")
    sections.append("### 应用层\n")
    sections.append("*(待人工确认后填写)*\n")
    sections.append("### 指标更新\n")
    if metrics:
        for m in metrics[:5]:
            sections.append(f"- [ ] 更新：{m['value']}")
    sections.append("")

    # Judge criteria
    jc = learnings.get("judge_criteria_candidates", [])
    if jc:
        sections.append("## 评审标准候选 // Judge Criteria Candidates\n")
        for j in jc[:5]:
            sections.append(f"- [ ] {j['rule']}")
        sections.append("")

    # Principles
    pc = learnings.get("principle_candidates", [])
    if pc:
        sections.append("## 原则候选 // Principle Candidates\n")
        for p in pc:
            sections.append(f"- [ ] {p['description']}")
        sections.append("")

    # Style update
    sections.append("## 风格更新 // Style Update\n")
    sections.append(f"- 平均段落：{style['avg_paragraph_chars']} 字符")
    sections.append(f"- 粗体率：{style['bold_ratio']}")
    sections.append(f"- 表格数：{style['table_count']}")
    sections.append(f"- CJK 占比：{style['cjk_ratio']:.0%}")
    sections.append("")

    # Open questions
    sections.append("## 待确认 // Open Questions\n")
    sections.append("*(从文档中提取的未决问题)*\n")

    return "\n".join(sections)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    args = parse_args()

    # Load
    blocks = load_pack(args.pack)
    domain_text = ""
    style_text = ""
    if args.domain_one_page and args.domain_one_page.exists():
        domain_text = load_domain_one_page(args.domain_one_page)
    if args.style_context and args.style_context.exists():
        style_text = load_domain_one_page(args.style_context)

    # Also load experiment results if provided
    if args.experiment_results and args.experiment_results.exists():
        exp_blocks = load_pack(args.experiment_results)
        blocks = blocks + exp_blocks

    # ── Step 2: Distill ──
    new_terms = extract_glossary_terms(blocks)
    metrics = extract_metrics(blocks)
    decisions = extract_decisions(blocks)
    conflicts = detect_conflicts(blocks, domain_text) if domain_text else []
    style = extract_style(blocks)
    learnings = aggregate_learnings(blocks, domain_text)

    # Generate domain patch
    domain_patch = generate_markdown_patch(
        blocks, domain_text, learnings, style, conflicts, decisions, new_terms, metrics
    )

    # Generate style patch
    style_patch = generate_style_patch(style_text, style, args.author or "unknown")
    full_report = domain_patch + "\n---\n\n## 风格更新 // Style Update\n\n" + style_patch

    # ── Step 3: Output ──
    import subprocess

    # Determine the structured2feishu script path (optional dependency)
    s2f_candidates = [
        Path(__file__).resolve().parent.parent.parent / "feishu-doc-understanding" / "scripts" / "structured2feishu.py",
        Path("feishu-doc-understanding/scripts/structured2feishu.py"),
    ]
    s2f = None
    for p in s2f_candidates:
        if p.exists():
            s2f = p
            break

    if args.output_md:
        # Standalone mode: output Markdown for human review
        # Works without feishu-doc-understanding dependency
        args.output_md.parent.mkdir(parents=True, exist_ok=True)
        args.output_md.write_text(full_report + "\n", encoding="utf-8")
        print(f"★ Review report written to {args.output_md}")
        print(f"  Review and run again with --feishu-doc/--style-doc to publish.")

    elif args.feishu_doc or args.style_doc:
        # Feishu output mode: requires feishu-doc-understanding
        if not s2f:
            print("ERROR: feishu-doc-understanding skill not found.", file=sys.stderr)
            print("  Install feishu-doc-understanding to enable Feishu doc output.", file=sys.stderr)
            print("  Or use --output-md for Markdown review output (works standalone).", file=sys.stderr)
            sys.exit(1)

        published = []

        if args.feishu_doc:
            tmp = Path(".pm-distiller-domain-tmp.md")
            tmp.write_text(domain_patch, encoding="utf-8")
            subprocess.run(
                [sys.executable, str(s2f), "--input", str(tmp), "--from-markdown", "--doc", args.feishu_doc],
                capture_output=True, text=True, timeout=60,
            )
            tmp.unlink(missing_ok=True)
            published.append("One Page")

        if args.style_doc:
            tmp = Path(".pm-distiller-style-tmp.md")
            tmp.write_text(style_patch, encoding="utf-8")
            subprocess.run(
                [sys.executable, str(s2f), "--input", str(tmp), "--from-markdown", "--doc", args.style_doc],
                capture_output=True, text=True, timeout=60,
            )
            tmp.unlink(missing_ok=True)
            published.append("Style Context")

        if published:
            print(f"✅ Updated: {', '.join(published)}")
        else:
            print(full_report)

    else:
        # Fallback: just print the report
        print(full_report)


def generate_style_patch(style_text: str, style: dict, author: str) -> str:
    """Generate a Style Context patch."""
    narrative = style.get("narrative_structure", {})
    lines = [f"# 个人风格上下文 // Personal Style Context — {author}\n"]
    lines.append(f"## 最新文档风格更新 // Latest Style Update\n")
    lines.append(f"- 平均段落：{style['avg_paragraph_chars']} 字符")
    lines.append(f"- 粗体率：{style['bold_ratio']}")
    lines.append(f"- 表格数：{style['table_count']}")
    lines.append(f"- CJK 占比：{style['cjk_ratio']:.0%}")
    lines.append(f"- 决策风格：{style.get('decision_style', 'undetermined')}")
    lines.append(f"- 是否双语：{style.get('is_bilingual', False)}")
    lines.append(f"- 含问题定义：{narrative.get('has_problem_section', False)}")
    lines.append(f"- 含方案对比：{narrative.get('has_solution_compare', False)}")
    lines.append(f"- 含功能清单：{narrative.get('has_feature_list', False)}")
    lines.append(f"- 含异常/兜底：{narrative.get('has_error_handling', False)}")
    lines.append(f"- 含 SLA/时延要求：{narrative.get('has_sla_requirements', False)}")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
