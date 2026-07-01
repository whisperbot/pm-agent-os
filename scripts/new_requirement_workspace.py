#!/usr/bin/env python3
"""Create a document-backed PM Agent OS workspace for a new requirement."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create PM Agent OS requirement docs from templates.")
    parser.add_argument("--id", required=True, help="Requirement id, e.g. REQ-20260621-001.")
    parser.add_argument("--title", required=True, help="Requirement title.")
    parser.add_argument("--requester", default="<requester>")
    parser.add_argument("--module", default="<module>")
    parser.add_argument("--scenario", default="<scenario>")
    parser.add_argument("--source-url", default="<url>")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "workspace" / "requirements")
    return parser.parse_args()


def replace_common(text: str, args: argparse.Namespace) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    replacements = {
        "REQ-YYYYMMDD-001": args.id,
        "<需求标题>": args.title,
        "<提出人>": args.requester,
        "<module>": args.module,
        "<模块>": args.module,
        "<module-or-unknown>": args.module,
        "<scenario>": args.scenario,
        "<场景>": args.scenario,
        "<source-url>": args.source_url,
        "YYYY-MM-DD HH:mm": now,
        "YYYY-MM-DD": now.split()[0],
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def main() -> int:
    args = parse_args()
    target = args.output_dir / args.id
    target.mkdir(parents=True, exist_ok=True)

    template_map = {
        "requirement-intake.md": "01-requirement-intake.md",
        "workflow-state.md": "02-workflow-state.md",
        "review-queue.md": "03-review-queue.md",
        "knowledge-feedback.md": "04-knowledge-feedback.md",
    }

    written = []
    for src, dst in template_map.items():
        text = (TEMPLATES / src).read_text(encoding="utf-8")
        text = replace_common(text, args)
        out = target / dst
        out.write_text(text, encoding="utf-8")
        written.append(out)

    print(f"Created requirement workspace: {target}")
    for path in written:
        print(f"- {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
