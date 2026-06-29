#!/usr/bin/env python3
"""
structured2feishu — Convert structured content (JSON or Markdown with semantic
annotations) into well-formatted Feishu documents using native XML blocks.

Supports:
  - Structured JSON with typed blocks (callout, table, grid, code_block, etc.)
  - Markdown with frontmatter annotations
  - Direct Feishu XML passthrough

Usage:
  # From structured JSON
  python structured2feishu.py --input ./doc-pack.json --title "My Doc"

  # From markdown (auto-converts to best-effort XML)
  python structured2feishu.py --input ./doc.md --title "My Doc" --from-markdown

  # Create new doc or update existing
  python structured2feishu.py --input ./doc.json --doc "existing-token"

  # Dry-run: output XML only
  python structured2feishu.py --input ./doc.json --title "My Doc" --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional
from xml.sax.saxutils import escape as xml_escape

# Cache for user ID lookups
_USER_ID_CACHE: dict[str, str] = {}
_LARK_CAPABILITIES: Optional[dict[str, Any]] = None


# ---------------------------------------------------------------------------
# lark-cli adapter
# ---------------------------------------------------------------------------
def detect_lark_cli_capabilities() -> dict[str, Any]:
    """Detect enough CLI capability to choose stable JSON flags."""
    global _LARK_CAPABILITIES
    if _LARK_CAPABILITIES is not None:
        return _LARK_CAPABILITIES

    caps: dict[str, Any] = {
        "version": "",
        "supports_json_flag": True,
        "supports_format_json": True,
    }
    try:
        version = subprocess.run(
            ["lark-cli", "--version"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        caps["version"] = (version.stdout or version.stderr).strip()
    except Exception:
        caps["version"] = "unknown"

    try:
        help_result = subprocess.run(
            ["lark-cli", "docs", "+update", "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        help_text = (help_result.stdout or "") + "\n" + (help_result.stderr or "")
        if help_text.strip():
            caps["supports_json_flag"] = "--json" in help_text
            caps["supports_format_json"] = "--format" in help_text
    except Exception:
        pass

    _LARK_CAPABILITIES = caps
    return caps


def _json_flag_variants() -> list[list[str]]:
    caps = detect_lark_cli_capabilities()
    variants: list[list[str]] = []
    if caps.get("supports_json_flag"):
        variants.append(["--json"])
    if caps.get("supports_format_json"):
        variants.append(["--format", "json"])
    variants.append([])
    deduped: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for variant in variants:
        key = tuple(variant)
        if key not in seen:
            seen.add(key)
            deduped.append(variant)
    return deduped


def parse_lark_json(text: str) -> dict[str, Any]:
    if not text.strip():
        raise json.JSONDecodeError("empty output", text, 0)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            return json.loads(text[start:end + 1])
        raise


def run_lark_json(cmd: list[str], timeout: int = 60) -> dict[str, Any]:
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    parse_errors: list[str] = []
    for stream_name, stream in (("stdout", result.stdout), ("stderr", result.stderr)):
        if not stream.strip():
            continue
        try:
            return parse_lark_json(stream)
        except Exception as exc:
            parse_errors.append(f"{stream_name}: {type(exc).__name__}: {str(exc)[:120]}")

    if result.returncode == 0:
        return {
            "ok": True,
            "data": {},
            "warnings": ["lark-cli returned exit code 0 with empty stdout/stderr"],
        }

    msg = result.stderr.strip() or result.stdout.strip() or f"Command failed: {' '.join(cmd[:4])}"
    if parse_errors:
        msg = f"{msg}\nJSON parse attempts: {'; '.join(parse_errors)}"
    raise RuntimeError(msg)


def run_lark_json_with_flag_variants(cmd_without_json_flag: list[str], timeout: int = 60) -> dict[str, Any]:
    errors: list[str] = []
    for json_flag in _json_flag_variants():
        try:
            return run_lark_json(cmd_without_json_flag + json_flag, timeout=timeout)
        except Exception as exc:
            errors.append(f"{' '.join(json_flag) or 'no-json'}: {str(exc)[:240]}")
    raise RuntimeError("All lark-cli JSON modes failed: " + " | ".join(errors))


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Generate a richly-formatted Feishu document from structured content."
    )
    p.add_argument("--input", "-i", type=Path, required=True, help="Input JSON or Markdown file.")
    p.add_argument("--title", help="Document title (required for new documents).")
    p.add_argument("--doc", help="Existing Feishu doc URL/token to update instead of creating.")
    p.add_argument("--from-markdown", action="store_true", help="Input is Markdown (best-effort conversion).")
    p.add_argument("--dry-run", action="store_true", help="Output XML to stdout instead of creating a doc.")
    p.add_argument("--output-xml", type=Path, help="Write generated XML to file.")
    p.add_argument("--strategy", default="overwrite", choices=["overwrite", "append", "skeleton"],
                   help="Write strategy: overwrite | append | skeleton (create headings only).")
    p.add_argument(
        "--force-overwrite",
        action="store_true",
        help="Allow updating an existing doc even if the current Feishu version cannot be read first.",
    )
    p.add_argument(
        "--quiet",
        action="store_true",
        help="When used with --dry-run and --output-xml, print only a compact summary.",
    )
    p.add_argument(
        "--keep-leading-h1",
        action="store_true",
        help="Keep the first Markdown H1 in the body instead of treating it as the document title.",
    )
    return p.parse_args()


# ---------------------------------------------------------------------------
# Block → Feishu XML
# ---------------------------------------------------------------------------
def _text_visual_width(text: str) -> int:
    """Estimate visual width of text: CJK chars ~14px, ASCII ~8px."""
    w = 0
    for ch in text:
        if '一' <= ch <= '鿿' or '　' <= ch <= '〿' or '＀' <= ch <= '￯':
            w += 14
        else:
            w += 8
    return w


def _resolve_user_mention(name: str) -> str:
    """Look up a user's open_id by name via lark-cli. Cached."""
    name = name.strip()
    if name in _USER_ID_CACHE:
        uid = _USER_ID_CACHE[name]
        if uid:
            return f'<cite type="user" user-id="{uid}" user-name="{name}"></cite>'
        return f'@{name}'

    try:
        result = subprocess.run(
            ['lark-cli', 'contact', '+search-user', '--query', name, '--json'],
            capture_output=True, text=True, timeout=15
        )
        data = json.loads(result.stdout)
        if data.get('ok'):
            users = data.get('data', {}).get('users', [])
            # Find exact name match (API returns localized_name, not name)
            for u in users:
                uname = u.get('localized_name') or u.get('name', '')
                oid = u.get('open_id', '')
                if uname == name or (uname and name in uname):
                    _USER_ID_CACHE[name] = oid
                    return f'<cite type="user" user-id="{oid}" user-name="{uname or name}"></cite>'
        # No match found
        _USER_ID_CACHE[name] = ''
    except Exception:
        _USER_ID_CACHE[name] = ''

    return f'@{name}'


def _md_inline_to_xml(text: str) -> str:
    """Convert Markdown inline formatting to Feishu XML tags.

    Conventions:
      **bold** → <b>, `code` → <code>, *italic* → <em>
      _*important*_ → <em><u>important</u></em> (key numbers/metrics)
      Chinese （） auto-converted to English ( ) with spaces
    """
    # Inline code: `text` → <code>text</code> (do first)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    # Important numbers: _*text*_ → <em><u>text</u></em> (before bold/italic)
    text = re.sub(r'_\*(.+?)\*_', r'<em><u>\1</u></em>', text)
    # Bold: **text** → <b>text</b>
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    # Italic: *text* → <em>text</em>. Do not treat "a * b * c" as italic.
    text = re.sub(r'(?<!\*)\*(?![\*\s])(.+?)(?<![\s\*])\*(?!\*)', r'<em>\1</em>', text)
    # Underline: _text_ → <u>text</u> (after _*_ is handled).
    # Keep snake_case field names such as so_id and meta_song_id intact.
    text = re.sub(r'(?<![\w])_(?![\s_*])([^_\n]+?)(?<![\s*])_(?![\w])', r'<u>\1</u>', text)
    # Normalize parentheses: Chinese （） → English ( ) with spaces
    text = _normalize_parens(text)
    # @mention: @王保泰 → <cite type="user">
    text = re.sub(r'@([一-鿿\w]+)', lambda m: _resolve_user_mention(m.group(1)), text)
    # Escape &, <, > in remaining text, but NOT inside XML tags
    parts = re.split(r'(<[^>]+>)', text)
    for i in range(0, len(parts), 2):
        parts[i] = xml_escape(parts[i], {'"': '&quot;'})
    return ''.join(parts)


def _normalize_parens(text: str) -> str:
    """Convert Chinese parentheses to English, add spaces inside.

    （xxx） → ( xxx )
    (xxx)  → ( xxx )
    Already spaced ( xxx ) → unchanged
    Inside XML tags — skip.
    """
    # Split on XML tags, only normalize text parts
    parts = re.split(r'(<[^>]+>)', text)
    for i in range(0, len(parts), 2):
        # Replace Chinese parens with English
        s = parts[i].replace('（', '(').replace('）', ')')
        # Add spaces: text(text) → text ( text )
        s = re.sub(r'([^\s])\(', r'\1 (', s)   # x( → x (
        s = re.sub(r'\(([^\s])', r'( \1', s)   # (x → ( x
        s = re.sub(r'([^\s])\)', r'\1 )', s)   # x) → x )
        parts[i] = s
    return ''.join(parts)


def block_to_xml(block: dict) -> str:
    """Convert a single structured block to Feishu XML."""
    t = block.get("type", "paragraph")
    text = block.get("text", "")

    if t == "heading":
        level = block.get("level", 1)
        return f"<h{level}>{_md_inline_to_xml(text)}</h{level}>"

    if t == "paragraph":
        return f"<p>{_md_inline_to_xml(text)}</p>"

    if t == "callout":
        emoji = block.get("emoji", "💡")
        bg = block.get("background_color", "light-blue")
        border = block.get("border_color", "blue")
        children_xml = "".join(block_to_xml(c) for c in block.get("children", []))
        return (
            f'<callout emoji="{emoji}" background-color="{bg}" border-color="{border}">'
            f"{children_xml}</callout>"
        )

    if t == "table":
        headers = block.get("headers", [])
        rows = block.get("rows", [])
        if not headers and not rows:
            return "<p>[empty table]</p>"

        parts = ["<table>"]
        # Feishu API does not preserve <col width>, so we omit colgroup
        # and let Feishu auto-size columns based on cell content

        if headers:
            parts.append("<thead><tr>")
            for h in headers:
                ht = h.get("text", "") if isinstance(h, dict) else str(h)
                bg = h.get("background_color", "light-gray") if isinstance(h, dict) else "light-gray"
                parts.append(f'<th background-color="{bg}"><p>{_md_inline_to_xml(ht)}</p></th>')
            parts.append("</tr></thead>")

        parts.append("<tbody>")
        for row in rows:
            parts.append("<tr>")
            for cell in row:
                ct = cell.get("text", "") if isinstance(cell, dict) else str(cell)
                parts.append(f"<td><p>{_md_inline_to_xml(ct)}</p></td>")
            parts.append("</tr>")
        parts.append("</tbody></table>")
        return "".join(parts)

    if t == "grid":
        cols = block.get("columns", [])
        parts = ["<grid>"]
        for col in cols:
            ratio = col.get("width_ratio", "1")
            children_xml = "".join(block_to_xml(c) for c in col.get("blocks", []))
            parts.append(f'<column width-ratio="{ratio}">{children_xml}</column>')
        parts.append("</grid>")
        return "".join(parts)

    if t == "code_block":
        lang = block.get("language", "")
        caption = block.get("caption", "")
        code = block.get("code", "")
        cap_attr = f' caption="{xml_escape(caption)}"' if caption else ""
        return f'<pre lang="{lang}"{cap_attr}><code>{xml_escape(code)}</code></pre>'

    if t == "unordered_list":
        items = block.get("items", [])
        lis = "".join(f"<li>{_md_inline_to_xml(i)}</li>" for i in items)
        return f"<ul>{lis}</ul>"

    if t == "ordered_list":
        items = block.get("items", [])
        lis = "".join(f'<li seq="auto">{_md_inline_to_xml(i)}</li>' for i in items)
        return f"<ol>{lis}</ol>"

    if t == "divider":
        return "<hr/>"

    if t == "image":
        src = block.get("src", "")
        caption = block.get("caption", "")
        name = block.get("name", "image.png")
        cap_attr = f' caption="{xml_escape(caption)}"' if caption else ""
        return f'<img src="{src}" name="{xml_escape(name)}"{cap_attr}/>'

    if t == "whiteboard":
        wb_type = block.get("whiteboard_type", "blank")
        source = block.get("source", "")
        if source:
            return f'<whiteboard type="{xml_escape(wb_type)}">{xml_escape(source)}</whiteboard>'
        return f'<whiteboard type="{xml_escape(wb_type)}"></whiteboard>'

    if t == "checkbox":
        done = "true" if block.get("done") else "false"
        return f'<checkbox done="{done}">{_md_inline_to_xml(text)}</checkbox>'

    if t == "bookmark":
        name = block.get("name", "")
        href = block.get("href", "")
        return f'<bookmark name="{xml_escape(name)}" href="{xml_escape(href)}"></bookmark>'

    # Default: treat as paragraph
    return f"<p>{xml_escape(str(block))}</p>"


# ---------------------------------------------------------------------------
# Markdown → structured blocks (best-effort)
# ---------------------------------------------------------------------------
def _is_checkbox(line: str) -> tuple[bool, str]:
    """Check if line is a checkbox. Returns (is_checkbox, inner_text)."""
    m = re.match(r'^[\-\*]\s+\[(x|X|\s)\]\s+(.+)', line)
    if m:
        return m.group(1).strip() != "", m.group(2).strip()
    return False, ""


def _is_special_line(line: str) -> bool:
    """Check if a line starts a special block."""
    if not line.strip():
        return True
    if re.match(r'^(#{1,5})\s+', line):
        return True
    if line.startswith("```"):
        return True
    if re.match(r'^[\-\*]\s+', line):
        return True
    if re.match(r'^\d+\.\s+', line):
        return True
    if line.strip() in ("---", "***", "___"):
        return True
    if line.startswith("> "):
        return True
    if "|" in line:
        return True
    if line.startswith(":::callout") or line.startswith(":::"):
        return True
    if line.startswith("<!--GRID") or line.startswith("<!--/GRID"):
        return True
    if line.strip() == "<!--COL-->":
        return True  # column separator, never merge
    if line.startswith("<whiteboard"):
        return True
    return False


def markdown_to_blocks(md_content: str) -> list[dict]:
    """Convert Markdown to a best-effort structured block list."""
    blocks: list[dict] = []
    lines = md_content.split("\n")
    i = 0

    # First, accumulate consecutive non-special lines into paragraphs
    merged_lines = []
    j = 0
    while j < len(lines):
        line = lines[j]
        if _is_special_line(line) and not (j > 0 and lines[j-1].strip() and not _is_special_line(lines[j-1])):
            merged_lines.append(line)
        elif not _is_special_line(line) and merged_lines and not _is_special_line(merged_lines[-1]):
            # Merge with previous non-special line
            merged_lines[-1] = merged_lines[-1] + " " + line.strip()
        else:
            merged_lines.append(line)
        j += 1

    i = 0
    while i < len(merged_lines):
        line = merged_lines[i]

        # Heading
        m = re.match(r'^(#{1,5})\s+(.+)', line)
        if m:
            blocks.append({
                "type": "heading",
                "level": len(m.group(1)),
                "text": m.group(2).strip(),
            })
            i += 1
            continue

        # Code block
        if line.startswith("```"):
            lang = line[3:].strip()
            code_lines = []
            i += 1
            while i < len(merged_lines) and not merged_lines[i].startswith("```"):
                code_lines.append(merged_lines[i])
                i += 1
            blocks.append({
                "type": "code_block",
                "language": lang or "plain",
                "code": "\n".join(code_lines),
            })
            i += 1
            continue

        # Inline Feishu whiteboard:
        # <whiteboard type="mermaid">...</whiteboard>
        # <whiteboard type="blank"></whiteboard>
        m = re.match(r'^<whiteboard(?:\s+type="([^"]+)")?\s*>\s*(.*)$', line)
        if m:
            wb_type = m.group(1) or "blank"
            first_source = m.group(2)
            source_lines: list[str] = []
            if "</whiteboard>" in first_source:
                source_lines.append(first_source.split("</whiteboard>", 1)[0])
                i += 1
            else:
                if first_source:
                    source_lines.append(first_source)
                i += 1
                while i < len(merged_lines) and "</whiteboard>" not in merged_lines[i]:
                    source_lines.append(merged_lines[i])
                    i += 1
                if i < len(merged_lines):
                    source_lines.append(merged_lines[i].split("</whiteboard>", 1)[0])
                    i += 1
            blocks.append({
                "type": "whiteboard",
                "whiteboard_type": wb_type,
                "source": "\n".join(source_lines).strip(),
            })
            continue

        # Table (must check before list — | could match list pattern)
        if "|" in line and i + 1 < len(merged_lines) and re.match(r'^[\|\s\-:]+$', merged_lines[i + 1]):
            table_lines = [line]
            i += 1
            while i < len(merged_lines) and "|" in merged_lines[i]:
                table_lines.append(merged_lines[i])
                i += 1
            headers = [h.strip() for h in table_lines[0].split("|") if h.strip()]
            rows = []
            for tl in table_lines[2:]:
                cells = [c.strip() for c in tl.split("|") if c.strip()]
                if cells:
                    rows.append(cells)
            # Pad headers if fewer than row cells
            max_cols = max((len(r) for r in rows), default=len(headers))
            while len(headers) < max_cols:
                headers.append("")
            blocks.append({
                "type": "table",
                "headers": [{"text": h, "background_color": "light-gray"} for h in headers],
                "rows": [[{"text": c} for c in row] for row in rows],
            })
            continue

        # Checkbox (must check before unordered list)
        is_cb, cb_text = _is_checkbox(line)
        if is_cb or (_is_checkbox(line)[0] is False and re.match(r'^[\-\*]\s+\[[xX\s]\]', line)):
            # Re-parse for done status
            cb_m = re.match(r'^[\-\*]\s+\[([xX\s])\]\s+(.+)', line)
            if cb_m:
                done = cb_m.group(1).strip() != ""
                blocks.append({
                    "type": "checkbox",
                    "done": done,
                    "text": cb_m.group(2).strip(),
                })
                i += 1
                continue

        # Unordered list
        m = re.match(r'^[\-\*]\s+(?!\[[xX\s]\])(.+)', line)
        if m:
            items = [m.group(1).strip()]
            i += 1
            while i < len(merged_lines) and re.match(r'^[\-\*]\s+(?!\[[xX\s]\])(.+)', merged_lines[i]):
                items.append(re.match(r'^[\-\*]\s+(?!\[[xX\s]\])(.+)', merged_lines[i]).group(1).strip())
                i += 1
            blocks.append({"type": "unordered_list", "items": items})
            continue

        # Ordered list
        m = re.match(r'^\d+\.\s+(.+)', line)
        if m:
            items = [m.group(1).strip()]
            i += 1
            while i < len(merged_lines) and re.match(r'^\d+\.\s+(.+)', merged_lines[i]):
                items.append(re.match(r'^\d+\.\s+(.+)', merged_lines[i]).group(1).strip())
                i += 1
            blocks.append({"type": "ordered_list", "items": items})
            continue

        # Horizontal rule
        if line.strip() in ("---", "***", "___"):
            blocks.append({"type": "divider"})
            i += 1
            continue

        # Custom callout: :::callout{color=red emoji=warning}
        # Content lines inside callout are NOT merged — each line stays separate
        m = re.match(r'^:::callout\{color=(\w+)\s+emoji=(\S+)\}\s*$', line)
        if m:
            color = m.group(1)
            emoji = m.group(2)
            color_map = {"red":"light-red","orange":"light-orange","yellow":"light-yellow","green":"light-green","blue":"light-blue","purple":"light-purple","grey":"light-gray"}
            border_map = {"red":"red","orange":"orange","yellow":"yellow","green":"green","blue":"blue","purple":"purple","grey":"gray"}
            bg = color_map.get(color, "light-yellow")
            border = border_map.get(color, "yellow")
            children = []
            i += 1
            while i < len(merged_lines) and not merged_lines[i].strip().startswith(":::"):
                line_text = merged_lines[i].strip()
                if line_text:
                    children.append({"type": "paragraph", "text": line_text})
                i += 1
            i += 1  # skip closing :::
            blocks.append({
                "type": "callout",
                "emoji": emoji,
                "background_color": bg,
                "border_color": border,
                "children": children,
            })
            continue

        # Custom grid: <!--GRID 2col--> ... <!--/GRID-->
        m = re.match(r'^<!--GRID\s+(\d+)col-->\s*$', line)
        if m:
            ncols = int(m.group(1))
            i += 1
            columns = [[] for _ in range(ncols)]
            cur_col = 0
            while i < len(merged_lines) and not merged_lines[i].strip().startswith("<!--/GRID"):
                l = merged_lines[i]
                if l.strip().startswith("<!--COL-->"):
                    cur_col = min(cur_col + 1, ncols - 1)
                    i += 1
                    continue
                if l.strip():
                    columns[cur_col].append({"type": "paragraph", "text": l.strip()})
                i += 1
            i += 1  # skip <!--/GRID-->
            ratio = f"{1.0/ncols:.2f}"
            blocks.append({
                "type": "grid",
                "columns": [{"width_ratio": ratio, "blocks": col} for col in columns],
            })
            continue

        # Blockquote → callout
        if line.startswith("> "):
            text = line[2:].strip()
            blocks.append({
                "type": "callout",
                "emoji": "💡",
                "background_color": "light-gray",
                "border_color": "gray",
                "children": [{"type": "paragraph", "text": text}],
            })
            i += 1
            continue

        # Empty line
        if not line.strip():
            i += 1
            continue

        # Paragraph
        blocks.append({"type": "paragraph", "text": line.strip()})
        i += 1

    return blocks


# ---------------------------------------------------------------------------
# Direct XML output (passthrough)
# ---------------------------------------------------------------------------
def _is_xml(content: str) -> bool:
    return content.strip().startswith("<")


def _normalized_title(text: str) -> str:
    return re.sub(r"[\s#:_\-—–|/\\（）()]+", "", text or "").lower()


def _same_title(a: str, b: str) -> bool:
    na = _normalized_title(a)
    nb = _normalized_title(b)
    return bool(na and nb and (na == nb or na in nb or nb in na))


# ---------------------------------------------------------------------------
# Feishu doc creation/update
# ---------------------------------------------------------------------------
def _write_content_with_fallback(base_cmd: list[str], xml_content: str, timeout: int = 60) -> dict[str, Any]:
    """Write XML through @file first, then inline content as compatibility fallback."""
    tmp = Path.cwd() / f".structured2feishu-{os.getpid()}.xml"
    tmp.write_text(xml_content, encoding="utf-8")
    errors: list[str] = []
    try:
        file_cmd = base_cmd + ["--content", f"@./{tmp.name}"]
        try:
            return run_lark_json_with_flag_variants(file_cmd, timeout=timeout)
        except Exception as exc:
            errors.append(f"@file content failed: {str(exc)[:300]}")

        inline_cmd = base_cmd + ["--content", xml_content]
        try:
            return run_lark_json_with_flag_variants(inline_cmd, timeout=timeout)
        except Exception as exc:
            errors.append(f"inline content failed: {str(exc)[:300]}")
            raise RuntimeError("Feishu write failed. " + " | ".join(errors)) from exc
    finally:
        tmp.unlink(missing_ok=True)


def _doc_payload(data: dict[str, Any]) -> dict[str, Any]:
    return data.get("data", {}).get("document", {}) if isinstance(data.get("data"), dict) else {}


def create_doc(title: str, xml_content: str) -> dict:
    """Create a new Feishu doc with XML content."""
    data = _write_content_with_fallback(
        [
            "lark-cli", "docs", "+create",
            "--api-version", "v2",
            "--title", title,
        ],
        xml_content,
        timeout=60,
    )
    if data.get("ok"):
        document = _doc_payload(data)
        return {
            "status": "created",
            "doc_id": document.get("document_id", ""),
            "url": document.get("url", ""),
            "warnings": data.get("warnings", []),
        }
    raise RuntimeError(f"Failed to create doc: {data.get('error', {}).get('message', '')}")


def fetch_existing_doc_snapshot(doc_ref: str) -> dict[str, Any]:
    """Read the current Feishu doc before any update; this is the merge base."""
    data = run_lark_json_with_flag_variants(
        [
            "lark-cli", "docs", "+fetch",
            "--api-version", "v2",
            "--doc", doc_ref,
            "--detail", "with-ids",
            "--doc-format", "xml",
        ],
        timeout=45,
    )
    if not data.get("ok"):
        raise RuntimeError(data.get("error", {}).get("message", "failed to fetch existing doc"))
    document = _doc_payload(data)
    content = document.get("content", "")
    return {
        "content": content,
        "revision_id": document.get("revision_id"),
        "url": document.get("url", doc_ref),
        "whiteboards": re.findall(r"<whiteboard[^>]*>.*?</whiteboard>", content, re.DOTALL),
    }


def update_doc(doc_ref: str, xml_content: str, *, force_overwrite: bool = False) -> dict:
    """Update an existing Feishu doc (overwrite strategy).

    Preserves existing whiteboard blocks by re-inserting them after overwrite.
    """
    try:
        snapshot = fetch_existing_doc_snapshot(doc_ref)
    except Exception as exc:
        if not force_overwrite:
            raise RuntimeError(
                "Refusing to update existing Feishu doc because the current version could not be read as merge base. "
                "Retry after fixing permissions/CLI issues, or pass --force-overwrite only after explicit human confirmation. "
                f"Detail: {type(exc).__name__}: {exc}"
            ) from exc
        snapshot = {"whiteboards": [], "revision_id": None, "url": doc_ref}

    existing_wbs = snapshot.get("whiteboards", [])

    data = _write_content_with_fallback(
        [
            "lark-cli", "docs", "+update",
            "--api-version", "v2",
            "--doc", doc_ref,
            "--command", "overwrite",
            "--doc-format", "xml",
        ],
        xml_content,
        timeout=60,
    )
    if not data.get("ok"):
        raise RuntimeError(f"Failed to update doc: {data.get('error', {}).get('message', '')}")

    # Re-insert whiteboards that were cleared by overwrite
    for wb_xml in existing_wbs:
        try:
            _write_content_with_fallback(
                [
                    "lark-cli", "docs", "+update",
                    "--api-version", "v2",
                    "--doc", doc_ref,
                    "--command", "append",
                    "--doc-format", "xml",
                ],
                wb_xml,
                timeout=30,
            )
        except Exception:
            # Preserve the main update result; expose preservation failure.
            data.setdefault("warnings", []).append("failed_to_restore_existing_whiteboard")

    return {
        "status": "updated",
        "url": _doc_payload(data).get("url", snapshot.get("url", doc_ref)),
        "merge_base_revision_id": snapshot.get("revision_id"),
        "restored_whiteboards": len(existing_wbs),
        "warnings": data.get("warnings", []),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    args = parse_args()

    # Read input
    content = args.input.read_text(encoding="utf-8")

    # Determine blocks
    blocks: list[dict] = []
    if args.from_markdown:
        blocks = markdown_to_blocks(content)
    elif _is_xml(content):
        # Direct XML passthrough
        xml_content = content
        if args.output_xml:
            args.output_xml.write_text(xml_content.rstrip() + "\n", encoding="utf-8")
        if args.dry_run:
            if args.quiet and args.output_xml:
                print(json.dumps({
                    "status": "dry_run",
                    "output_xml": str(args.output_xml),
                    "block_count": "xml_passthrough",
                    "lark_cli": detect_lark_cli_capabilities(),
                }, ensure_ascii=False, indent=2))
            else:
                print(xml_content)
            return
        if args.doc:
            result = update_doc(args.doc, xml_content, force_overwrite=args.force_overwrite)
        elif args.title:
            result = create_doc(args.title, xml_content)
        else:
            print("ERROR: --title or --doc required", file=sys.stderr)
            sys.exit(1)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    else:
        try:
            data = json.loads(content)
            blocks = data.get("blocks", data if isinstance(data, list) else [])
        except json.JSONDecodeError:
            print("ERROR: Input is not valid JSON. Use --from-markdown for Markdown.", file=sys.stderr)
            sys.exit(1)

    # Generate XML from blocks
    if not blocks and not args.from_markdown:
        print("WARNING: No blocks found in input.", file=sys.stderr)

    # Title resolution:
    # - If no --title: auto-detect from first H1 and remove it from the body.
    # - If --title provided: remove the first H1 only when it is the same/near-same title.
    doc_title = args.title
    if blocks and blocks[0].get("type") == "heading" and blocks[0].get("level") == 1:
        if not doc_title:
            doc_title = blocks[0]["text"]
            blocks = blocks[1:]
        elif not args.keep_leading_h1 and _same_title(blocks[0].get("text", ""), doc_title):
            blocks = blocks[1:]
    title_xml = f"<title>{xml_escape(doc_title or 'Untitled')}</title>"
    body_xml = "\n".join(block_to_xml(b) for b in blocks)
    xml_content = f"{title_xml}\n{body_xml}"

    if args.output_xml:
        args.output_xml.write_text(xml_content + "\n", encoding="utf-8")

    if args.dry_run:
        if args.quiet and args.output_xml:
            print(json.dumps({
                "status": "dry_run",
                "output_xml": str(args.output_xml),
                "block_count": len(blocks),
                "lark_cli": detect_lark_cli_capabilities(),
            }, ensure_ascii=False, indent=2))
        else:
            print(xml_content)
        return

    if args.doc:
        result = update_doc(args.doc, xml_content, force_overwrite=args.force_overwrite)
    elif args.title:
        result = create_doc(args.title, xml_content)
    else:
        print("ERROR: --title or --doc required for doc creation.", file=sys.stderr)
        sys.exit(1)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
