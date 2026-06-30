#!/usr/bin/env python3
"""Validate the PM Agent OS repository structure.

This validator is intentionally lightweight and dependency-free. It checks the
product-level contract files, skill folders, skill metadata, and optional dist
packages. It does not call Feishu, AgentBuddy, or any internal network service.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_SKILLS = [
    "feishu-doc-understanding",
    "pm-knowledge-distiller",
    "mcs-context-loader",
    "mcs-prd-review-judge",
    "product-research-cross-analysis",
    "music-agent-prd",
    "one-page-maintainer",
    "pm-signal-inbox",
]

REQUIRED_SCHEMAS = [
    "context-registry.schema.json",
    "workflow-state.schema.json",
    "review-queue.schema.json",
    "knowledge-feedback.schema.json",
]

REQUIRED_TEMPLATES = [
    "context-registry.md",
    "workflow-state.md",
    "review-queue.md",
    "knowledge-feedback.md",
    "requirement-intake.md",
]

REQUIRED_DOCS = [
    "00-start-here.md",
    "product-architecture.md",
    "pm-agent-os-user-guide.md",
    "team-rollout-guide.md",
]

REQUIRED_AGENTS = [
    "pm-agent.md",
]

REQUIRED_CONTRACTS = [
    "pm-agent.contract.yaml",
]

REQUIRED_GOLDEN_CASES = [
    "README.md",
    "01-signal-daily-brief.md",
    "02-music-agent-prd.md",
    "03-review-knowledge-feedback.md",
    "04-missing-api-key.md",
]

REQUIRED_CONTRACT_STAGES = [
    "intake",
    "context_loading",
    "clarify",
    "explore",
    "create",
    "judge",
    "human_review",
    "knowledge_feedback",
    "done",
    "blocked",
]

REQUIRED_HARD_RULE_IDS = [
    "FEISHU_SOURCE_OF_TRUTH",
    "PM_AGENT_NOT_SKILL",
    "MAKER_CHECKER_SEPARATION",
    "NO_EARLY_PRD_WRITING",
    "HUMAN_CONFIRM_WRITEBACK",
    "KNOWLEDGE_FEEDBACK_WRITEBACK_SPLIT",
    "NO_FULL_DOC_OVERWRITE_BY_DEFAULT",
    "COMMENTS_AND_VISUALS_ARE_CONTEXT",
    "SIGNAL_BRIEF_READER_FIRST",
    "MISSING_CREDENTIALS_MUST_BE_DISCLOSED",
    "AGENTBUDDY_CLONE_SELF_CONTAINED",
]

REQUIRED_CLONE_READY_PHRASES = [
    "AgentBuddy clone",
    "运行时依赖检查",
    "MODELHUB_API_KEY",
    "Trae",
    "Codex",
]

FORBIDDEN_PATHS = [
    ".DS_Store",
    "dist/.DS_Store",
    "agents/pm-agent.md.zip",
]

LEGACY_PATTERNS = [
    ("Domain One Page", r"\bDomain One Page\b"),
    ("PRD Casebook", r"\bPRD Casebook\b"),
    ("domain-prd-writer", r"(?<![\w-])domain-prd-writer(?![\w-])"),
    ("pm-context-loader", r"(?<![\w-])pm-context-loader(?![\w-])"),
    ("prd-review-judge", r"(?<!mcs-)(?<![\w-])prd-review-judge(?![\w-])"),
    ("rich-doc-understanding", r"(?<![\w-])rich-doc-understanding(?![\w-])"),
    ("mcs-planning-context-loader", r"(?<![\w-])mcs-planning-context-loader(?![\w-])"),
    ("music-agent-domain", r"(?<![\w-])music-agent-domain(?![\w-])"),
]


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    meta: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"')
    return meta


def validate_openai_yaml(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    for key in ["interface:", "display_name:", "short_description:", "default_prompt:"]:
        if key not in text:
            errors.append(f"{path}: missing {key}")
    return errors


def extract_yaml_list(text: str, key: str) -> list[str]:
    """Extract a simple top-level YAML list without adding a YAML dependency."""
    match = re.search(rf"^{re.escape(key)}:\n((?:  - .+\n)+)", text, re.MULTILINE)
    if not match:
        return []
    items: list[str] = []
    for line in match.group(1).splitlines():
        item = line.strip()
        if not item.startswith("- "):
            continue
        items.append(item[2:].strip().strip('"').strip("'"))
    return items


def extract_stage_names(text: str) -> list[str]:
    return re.findall(r'^\s+- name:\s+"?([A-Za-z0-9_-]+)"?', text, re.MULTILINE)


def validate_pm_agent_contract(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return [f"missing pm-agent contract: {path}"]

    text = path.read_text(encoding="utf-8")
    for required in [
        'agent: "pm-agent"',
        'validation_script: "scripts/validate_pm_agent_os.py"',
        'distribution: "AgentBuddy Agent tab"',
        "source_of_truth:",
        "hard_rules:",
        "human_gates:",
        "context_budget:",
        "output_contracts:",
        "golden_cases:",
    ]:
        if required not in text:
            errors.append(f"{path}: contract missing {required}")

    contract_skills = set(extract_yaml_list(text, "required_skills"))
    for skill in REQUIRED_SKILLS:
        if skill not in contract_skills:
            errors.append(f"{path}: required_skills missing {skill}")

    contract_schemas = set(extract_yaml_list(text, "required_schemas"))
    for schema in REQUIRED_SCHEMAS:
        if schema not in contract_schemas:
            errors.append(f"{path}: required_schemas missing {schema}")

    contract_templates = set(extract_yaml_list(text, "required_templates"))
    for template in REQUIRED_TEMPLATES:
        if template not in contract_templates:
            errors.append(f"{path}: required_templates missing {template}")

    contract_stages = set(extract_stage_names(text))
    for stage in REQUIRED_CONTRACT_STAGES:
        if stage not in contract_stages:
            errors.append(f"{path}: stages missing {stage}")

    for rule_id in REQUIRED_HARD_RULE_IDS:
        if f'id: "{rule_id}"' not in text:
            errors.append(f"{path}: hard_rules missing {rule_id}")

    for output in ["workflow_state_update", "review_queue_items", "knowledge_feedback"]:
        if output not in text:
            errors.append(f"{path}: output_contracts missing {output}")

    for required_case in REQUIRED_GOLDEN_CASES[1:]:
        if required_case not in text:
            errors.append(f"{path}: golden_cases missing {required_case}")

    return errors


def is_git_ignored(path: Path) -> bool:
    git_dir = ROOT / ".git"
    if not git_dir.exists():
        return False
    result = subprocess.run(
        ["git", "check-ignore", "-q", str(path.relative_to(ROOT))],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate PM Agent OS repository structure.")
    parser.add_argument(
        "--require-dist",
        action="store_true",
        help="Require and validate AgentBuddy dist zip packages. Use before publishing.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    errors: list[str] = []

    for doc in REQUIRED_DOCS:
        path = ROOT / "docs" / doc
        if not path.exists():
            errors.append(f"missing doc: {path}")

    for agent in REQUIRED_AGENTS:
        path = ROOT / "agents" / agent
        if not path.exists():
            errors.append(f"missing AgentBuddy agent entry: {path}")
            continue
        agent_text = path.read_text(encoding="utf-8")
        for phrase in REQUIRED_CLONE_READY_PHRASES:
            if phrase not in agent_text:
                errors.append(f"{path}: missing clone-ready runtime phrase {phrase!r}")

    for contract in REQUIRED_CONTRACTS:
        path = ROOT / "agents" / contract
        errors.extend(validate_pm_agent_contract(path))

    agent_zip = ROOT / "dist" / "agents" / "pm-agent.zip"
    if agent_zip.exists():
        try:
            with zipfile.ZipFile(agent_zip) as zf:
                names = set(zf.namelist())
                md_files = [name for name in names if name.endswith(".md")]
                if names != {"pm-agent.md"}:
                    errors.append(f"{agent_zip}: AgentBuddy agent package must contain only pm-agent.md; got {sorted(names)}")
                if len(md_files) != 1:
                    errors.append(f"{agent_zip}: AgentBuddy agent package must contain exactly one .md file")
                for agent in REQUIRED_AGENTS:
                    if agent not in names:
                        errors.append(f"{agent_zip}: missing {agent}")
        except zipfile.BadZipFile:
            errors.append(f"{agent_zip}: invalid zip")
    elif args.require_dist:
        errors.append(f"missing AgentBuddy agent package: {agent_zip}")

    for forbidden in FORBIDDEN_PATHS:
        path = ROOT / forbidden
        if path.exists():
            errors.append(f"remove generated/system artifact: {path}")

    for schema in REQUIRED_SCHEMAS:
        path = ROOT / "schemas" / schema
        if not path.exists():
            errors.append(f"missing schema: {path}")
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"invalid json schema {path}: {exc}")

    for template in REQUIRED_TEMPLATES:
        path = ROOT / "templates" / template
        if not path.exists():
            errors.append(f"missing template: {path}")

    golden_dir = ROOT / "examples" / "golden-cases"
    for golden_case in REQUIRED_GOLDEN_CASES:
        path = golden_dir / golden_case
        if not path.exists():
            errors.append(f"missing golden case: {path}")
            continue
        if golden_case != "README.md":
            text = path.read_text(encoding="utf-8")
            for section in ["## Input", "## Expected Workflow", "## Required Assertions", "## Failure Cases"]:
                if section not in text:
                    errors.append(f"{path}: missing golden case section {section}")

    for skill in REQUIRED_SKILLS:
        skill_dir = ROOT / "skills" / skill
        skill_md = skill_dir / "SKILL.md"
        if is_git_ignored(skill_md):
            errors.append(f"{skill_md}: required skill is git-ignored; it will be missing from a clean clone")
        if not skill_md.exists():
            errors.append(f"missing skill: {skill_md}")
            continue
        meta = frontmatter(skill_md.read_text(encoding="utf-8"))
        if meta.get("name") != skill:
            errors.append(f"{skill_md}: frontmatter name must be {skill!r}, got {meta.get('name')!r}")
        if not meta.get("description"):
            errors.append(f"{skill_md}: missing description")
        if "## 独立使用契约" not in skill_md.read_text(encoding="utf-8"):
            errors.append(f"{skill_md}: missing 独立使用契约 section")

        readme = skill_dir / "README.md"
        if readme.exists():
            errors.append(f"{readme}: remove README.md from skill package; keep core instructions in SKILL.md")

        agent_yaml = skill_dir / "agents" / "openai.yaml"
        if not agent_yaml.exists():
            errors.append(f"missing AgentBuddy metadata: {agent_yaml}")
        else:
            errors.extend(validate_openai_yaml(agent_yaml))

        dist_zip = ROOT / "dist" / "skills" / f"{skill}.zip"
        if dist_zip.exists():
            try:
                with zipfile.ZipFile(dist_zip) as zf:
                    names = set(zf.namelist())
                    if not any(name.endswith("SKILL.md") for name in names):
                        errors.append(f"{dist_zip}: no SKILL.md inside zip")
            except zipfile.BadZipFile:
                errors.append(f"{dist_zip}: invalid zip")
        elif args.require_dist:
            errors.append(f"missing AgentBuddy skill package: {dist_zip}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for required_phrase in [
        "Context Management",
        "Workflow Orchestration",
        "Knowledge Feedback",
        "Review Queue",
        "Workflow State",
    ]:
        if not re.search(re.escape(required_phrase), readme):
            errors.append(f"README.md missing product phrase: {required_phrase}")

    for skill in REQUIRED_SKILLS:
        if skill not in readme:
            errors.append(f"README.md missing required skill reference: {skill}")

    for agent in REQUIRED_AGENTS:
        if agent not in readme:
            errors.append(f"README.md missing required agent reference: {agent}")

    for contract in REQUIRED_CONTRACTS:
        if contract not in readme:
            errors.append(f"README.md missing required contract reference: {contract}")

    scan_paths = [
        ROOT / "README.md",
        ROOT / "agents",
        ROOT / "docs",
        ROOT / "templates",
        ROOT / "skills",
        ROOT / "examples",
    ]
    for base in scan_paths:
        files = [base] if base.is_file() else list(base.rglob("*.md")) + list(base.rglob("*.yaml"))
        for path in files:
            rel = path.relative_to(ROOT)
            text = path.read_text(encoding="utf-8")
            for term, pattern in LEGACY_PATTERNS:
                if re.search(pattern, text):
                    errors.append(f"{rel}: legacy term should be removed or explicitly marked as deprecated: {term}")

    if errors:
        print("PM Agent OS validation failed:\n")
        for err in errors:
            print(f"- {err}")
        return 1

    print("PM Agent OS validation passed.")
    print(
        f"Checked {len(REQUIRED_SKILLS)} skills, "
        f"{len(REQUIRED_AGENTS)} agent, "
        f"{len(REQUIRED_CONTRACTS)} contract, "
        f"{len(REQUIRED_SCHEMAS)} schemas, "
        f"{len(REQUIRED_TEMPLATES)} templates, "
        f"{len(REQUIRED_GOLDEN_CASES) - 1} golden cases, "
        f"dist packages {'required' if args.require_dist else 'optional'}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
