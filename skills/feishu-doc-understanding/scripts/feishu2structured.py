#!/usr/bin/env python3
"""
feishu2structured — Convert a Feishu/Lark document into an AI-readable
structured Doc Understanding Pack.

Two-phase pipeline:
  1. Block-level parsing: fetch the document as XML, parse into typed blocks
     (callout, table, grid, whiteboard, image, code_block, heading, citation, etc.).
  2. Media enrichment: for whiteboards, query node structure via lark-cli;
     for images and comment attachments, optionally call a multimodal LLM via
     ModelHub or other providers.
  3. Comment enrichment: fetch open and solved Feishu comments, preserve quotes,
     replies, reactions, image attachments, and multimodal understanding.

Usage:
  python feishu2structured.py --doc "https://bytedance.larkoffice.com/wiki/TOKEN"
  python feishu2structured.py --doc "TOKEN" --multimodal --api-key "$KEY"
  python feishu2structured.py --doc "TOKEN" --no-comments
  python feishu2structured.py --doc "TOKEN" --multimodal --provider openai --api-key "$KEY"

Environment:
  MODELHUB_API_KEY / MODELHUB_API_KEY_FILE — preferred key source for ModelHub
  MODELHUB_ENDPOINT / MODELHUB_MODEL / MODELHUB_API_VERSION — provider overrides
  MULTIMODAL_PROVIDER — default: modelhub; also supports: openai, custom
  MULTIMODAL_API_KEY — fallback key for non-ModelHub providers
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import mimetypes
import os
import re
import requests
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from xml.etree import ElementTree as ET
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_IMAGES_PER_CALL = 10
DEFAULT_COMMENT_FILE_TYPE = "docx"
LOW_TEXT_DENSITY_THRESHOLD = 0.25
LOW_TEXT_CHAR_THRESHOLD = 24


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Convert a Feishu doc into a structured Doc Understanding Pack."
    )
    p.add_argument("--doc", required=True, help="Feishu document URL or token.")
    p.add_argument("--output", "-o", type=Path, help="Output JSON file path.")
    p.add_argument(
        "--multimodal",
        action="store_true",
        help="Enrich images and whiteboards with multimodal LLM understanding.",
    )
    p.add_argument(
        "--skip-multimodal-health-check",
        action="store_true",
        help="Skip the upfront API key / endpoint / model health check.",
    )
    p.add_argument(
        "--provider",
        default=os.environ.get("MULTIMODAL_PROVIDER", "modelhub"),
        help="Multimodal provider: modelhub | openai | custom.",
    )
    p.add_argument("--api-key", help="API key for the multimodal provider.")
    p.add_argument("--model", help="Model name override.")
    p.add_argument("--endpoint", help="Provider endpoint override.")
    p.add_argument(
        "--connect-timeout",
        type=float,
        default=float(os.environ.get("MODELHUB_CONNECT_TIMEOUT", "10")),
        help="ModelHub HTTP connect timeout in seconds.",
    )
    p.add_argument(
        "--read-timeout",
        type=float,
        default=float(os.environ.get("MODELHUB_READ_TIMEOUT", os.environ.get("MODELHUB_TIMEOUT", "180"))),
        help="ModelHub HTTP read timeout in seconds.",
    )
    p.add_argument("--no-whiteboard-nodes", action="store_true", help="Skip whiteboard node queries.")
    p.add_argument(
        "--no-comments",
        action="store_true",
        help="Skip Feishu comment extraction. Comments are included by default.",
    )
    p.add_argument(
        "--open-comments-only",
        action="store_true",
        help="Fetch only unresolved/open comments. Default fetches open and solved comments.",
    )
    p.add_argument(
        "--comment-file-token",
        help="Override canonical file token for comment API. Useful for bare tokens.",
    )
    p.add_argument(
        "--comment-file-type",
        default="",
        help="Override file type for comment API: doc|docx|sheet|file|slides|bitable.",
    )
    p.add_argument("--include-raw-xml", action="store_true", help="Include raw XML in output.")
    return p.parse_args()


# ---------------------------------------------------------------------------
# lark-cli helpers
# ---------------------------------------------------------------------------
_LARK_CAPABILITIES: Optional[dict[str, Any]] = None
_whiteboard_cache: dict[str, Any] = {}
WHITEBOARD_NODE_FETCH_ENABLED = True


def detect_lark_cli_capabilities() -> dict[str, Any]:
    """Best-effort lark-cli capability detection.

    The PM Agent OS skills are often used across slightly different lark-cli
    versions. Keep this adapter conservative: prefer documented flags when
    present, but still retry with older/common alternatives at call sites.
    """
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
            ["lark-cli", "docs", "+fetch", "--help"],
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


def lark_json_args() -> list[str]:
    caps = detect_lark_cli_capabilities()
    if caps.get("supports_json_flag"):
        return ["--json"]
    if caps.get("supports_format_json"):
        return ["--format", "json"]
    return []


def _json_flag_variants() -> list[list[str]]:
    caps = detect_lark_cli_capabilities()
    variants: list[list[str]] = []
    if caps.get("supports_json_flag"):
        variants.append(["--json"])
    if caps.get("supports_format_json"):
        variants.append(["--format", "json"])
    variants.append([])
    # Preserve order while removing duplicates.
    deduped: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for variant in variants:
        key = tuple(variant)
        if key not in seen:
            seen.add(key)
            deduped.append(variant)
    return deduped


def parse_lark_json(stdout: str) -> dict:
    """Parse lark-cli JSON even when progress lines precede the payload."""
    if not stdout.strip():
        raise json.JSONDecodeError("empty stdout", stdout, 0)
    try:
        return json.loads(stdout)
    except json.JSONDecodeError:
        start = stdout.find("{")
        end = stdout.rfind("}")
        if start >= 0 and end > start:
            return json.loads(stdout[start:end + 1])
        raise


def run_lark_json(cmd: list[str], timeout: int = 60, cwd: Optional[Path] = None) -> dict:
    """Run lark-cli and parse JSON from stdout or stderr.

    Some lark-cli versions return progress or empty stdout for write commands.
    This helper centralizes the tolerance and produces actionable errors rather
    than leaking JSONDecodeError to callers.
    """
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        cwd=str(cwd) if cwd else None,
    )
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


def run_lark_json_with_flag_variants(
    cmd_without_json_flag: list[str],
    timeout: int = 60,
    cwd: Optional[Path] = None,
) -> dict:
    errors: list[str] = []
    for json_flag in _json_flag_variants():
        cmd = cmd_without_json_flag + json_flag
        try:
            return run_lark_json(cmd, timeout=timeout, cwd=cwd)
        except Exception as exc:
            errors.append(f"{' '.join(json_flag) or 'no-json'}: {str(exc)[:240]}")
    raise RuntimeError("All lark-cli JSON modes failed: " + " | ".join(errors))


def extract_token_from_ref(doc_ref: str) -> str:
    token = doc_ref
    for sep in ("/wiki/", "/docx/", "/doc/"):
        if sep in doc_ref:
            token = doc_ref.split(sep)[-1].split("?")[0].strip("/")
            break
    return token


def infer_file_type_from_ref(doc_ref: str) -> str:
    if "/doc/" in doc_ref:
        return "doc"
    if "/docx/" in doc_ref or "/wiki/" in doc_ref:
        return "docx"
    return DEFAULT_COMMENT_FILE_TYPE


def inspect_document(doc_ref: str) -> dict[str, Any]:
    """Inspect URL and unwrap wiki to canonical doc/docx token when possible."""
    if "://" not in doc_ref:
        token = extract_token_from_ref(doc_ref)
        return {
            "token": token,
            "type": infer_file_type_from_ref(doc_ref),
            "url": "",
            "title": "",
            "input_url": doc_ref,
            "wiki_node": None,
            "status": "fallback",
        }

    try:
        data = run_lark_json(
            ["lark-cli", "drive", "+inspect", "--url", doc_ref, "--json"],
            timeout=45,
        )
        if data.get("ok") and data.get("data"):
            inspected = data["data"]
            inspected["status"] = "ok"
            return inspected
    except Exception as exc:
        return {
            "token": extract_token_from_ref(doc_ref),
            "type": infer_file_type_from_ref(doc_ref),
            "url": doc_ref,
            "title": "",
            "input_url": doc_ref,
            "wiki_node": None,
            "status": "error",
            "error": str(exc)[:200],
        }

    return {
        "token": extract_token_from_ref(doc_ref),
        "type": infer_file_type_from_ref(doc_ref),
        "url": doc_ref,
        "title": "",
        "input_url": doc_ref,
        "wiki_node": None,
        "status": "fallback",
    }


# ---------------------------------------------------------------------------
# Feishu document fetching
# ---------------------------------------------------------------------------
def fetch_document_xml(doc_ref: str) -> tuple[str, str]:
    """Fetch a Feishu document as XML. Returns (doc_token, xml_content)."""
    # Resolve token from URL if needed
    token = extract_token_from_ref(doc_ref)

    fetch_base = [
        "lark-cli", "docs", "+fetch",
        "--api-version", "v2",
        "--doc", token,
        "--detail", "with-ids",
    ]
    try:
        data = run_lark_json_with_flag_variants(fetch_base, timeout=60)
    except Exception:
        data = run_lark_json_with_flag_variants(
            [
                "lark-cli", "docs", "+fetch",
                "--api-version", "v2",
                "--doc", doc_ref,
                "--detail", "with-ids",
            ],
            timeout=60,
        )

    if data.get("ok"):
        content = data["data"]["document"]["content"]
        return token, content
    raise RuntimeError(data.get("error", {}).get("message", "unknown error"))


def fetch_whiteboard_nodes(wb_token: str) -> Optional[dict]:
    """Query a whiteboard's raw node structure via lark-cli."""
    if not WHITEBOARD_NODE_FETCH_ENABLED:
        return None
    if wb_token in _whiteboard_cache:
        return _whiteboard_cache[wb_token]

    try:
        data = run_lark_json_with_flag_variants(
            [
                "lark-cli", "whiteboard", "+query",
                "--whiteboard-token", wb_token,
                "--output_as", "raw",
            ],
            timeout=30,
        )
        if data.get("ok") and "data" in data:
            _whiteboard_cache[wb_token] = data["data"]
            return data["data"]
    except Exception:
        pass
    return None


def export_whiteboard_image(wb_token: str, work_dir: Path) -> Optional[Path]:
    """Export a whiteboard preview image for multimodal understanding."""
    if not wb_token:
        return None
    safe_name = f"whiteboard-{re.sub(r'[^A-Za-z0-9_-]', '', wb_token)[:40]}.png"
    base_cmd = [
        "lark-cli", "whiteboard", "+query",
        "--whiteboard-token", wb_token,
        "--output_as", "image",
        "--output", safe_name,
        "--overwrite",
    ]
    commands = [base_cmd + lark_json_args(), base_cmd]
    for cmd in commands:
        try:
            subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=45,
                cwd=str(work_dir),
                check=False,
            )
        except Exception:
            continue
        candidate = work_dir / safe_name
        if candidate.exists() and candidate.stat().st_size > 0:
            return candidate

    for candidate in work_dir.glob(f"whiteboard-{wb_token[:12]}*"):
        if candidate.is_file() and candidate.stat().st_size > 0:
            return candidate
    return None


def whiteboard_text_density(structure: dict) -> float:
    node_count = max(int(structure.get("node_count") or 0), 1)
    nodes = structure.get("nodes") or []
    text_nodes = sum(1 for n in nodes if (n.get("text") or "").strip())
    return text_nodes / node_count


def whiteboard_needs_image_understanding(structure: dict) -> bool:
    if structure.get("status") != "ok":
        return True
    text_chain = (structure.get("text_chain") or "").strip()
    node_count = int(structure.get("node_count") or 0)
    connector_count = int(structure.get("connector_count") or 0)
    if not text_chain and (node_count or connector_count):
        return True
    if len(text_chain) < LOW_TEXT_CHAR_THRESHOLD and whiteboard_text_density(structure) < LOW_TEXT_DENSITY_THRESHOLD:
        return True
    return False


def summarize_whiteboard(nodes_data: Optional[dict]) -> dict:
    """Turn raw whiteboard nodes into a structured summary."""
    if not nodes_data:
        return {"status": "unavailable", "needs_multimodal": True}

    nodes = nodes_data.get("nodes", []) if isinstance(nodes_data, dict) else []

    shapes: list[dict] = []
    connectors: list[dict] = []
    texts: list[str] = []

    for n in nodes:
        ntype = n.get("type", "")
        text = n.get("text", {}).get("text", "").replace("\n", " ")
        if ntype == "composite_shape":
            shapes.append({
                "id": n.get("id"),
                "shape": n.get("composite_shape", {}).get("type", "unknown"),
                "text": text,
                "fill_color": n.get("style", {}).get("fill_color", ""),
                "border_color": n.get("style", {}).get("border_color", ""),
            })
            if text.strip():
                texts.append(text.strip())
        elif ntype == "connector":
            conn = n.get("connector", {})
            connectors.append({
                "id": n.get("id"),
                "from": conn.get("start_object", {}).get("id", ""),
                "to": conn.get("end_object", {}).get("id", ""),
                "shape": conn.get("shape", "unknown"),
            })

    return {
        "status": "ok",
        "node_count": len(shapes),
        "connector_count": len(connectors),
        "text_chain": " → ".join(texts[:15]) if texts else "",
        "nodes": shapes,
        "connectors": connectors,
    }


# ---------------------------------------------------------------------------
# XML → structured blocks (recursive)
# ---------------------------------------------------------------------------
def _color_to_semantic(color: str) -> str:
    m = {
        "red": "warning", "orange": "warning", "yellow": "note",
        "green": "positive", "blue": "info", "purple": "highlight",
        "gray": "neutral",
    }
    for k, v in m.items():
        if k in (color or ""):
            return v
    return "neutral"


def parse_table(el: ET.Element) -> dict:
    rows: list[list[dict]] = []
    headers: list[dict] = []
    for section in el:
        if section.tag == "colgroup":
            continue
        for row in section:
            cells = []
            for cell in row:
                cells.append({
                    "text": "".join(cell.itertext()).strip(),
                    "background_color": cell.attrib.get("background-color", ""),
                    "colspan": cell.attrib.get("colspan", "1"),
                })
            if section.tag == "thead":
                headers = cells
            else:
                rows.append(cells)
    return {
        "type": "table",
        "headers": headers,
        "rows": rows,
        "row_count": len(rows),
    }


def parse_grid(el: ET.Element) -> dict:
    columns = []
    for col in el:
        if col.tag == "column":
            columns.append({
                "width_ratio": col.attrib.get("width-ratio", "1"),
                "blocks": _parse_children(col),
            })
    return {"type": "grid", "columns": columns}


def _parse_children(parent: ET.Element) -> list[dict]:
    blocks: list[dict] = []
    for child in parent:
        tag = child.tag

        if tag in ("h1", "h2", "h3", "h4", "h5"):
            blocks.append({
                "type": "heading",
                "level": int(tag[1]),
                "text": "".join(child.itertext()).strip(),
                "id": child.attrib.get("id", ""),
            })

        elif tag == "title":
            blocks.append({
                "type": "title",
                "text": "".join(child.itertext()).strip(),
                "id": child.attrib.get("id", ""),
            })

        elif tag == "p":
            text = "".join(child.itertext()).strip()
            if text:
                has_bold = any(c.tag == "b" for c in child.iter())
                blocks.append({
                    "type": "paragraph",
                    "text": text,
                    "has_bold": has_bold,
                    "id": child.attrib.get("id", ""),
                })

        elif tag == "callout":
            blocks.append({
                "type": "callout",
                "emoji": child.attrib.get("emoji", "💡"),
                "background_color": child.attrib.get("background-color", ""),
                "border_color": child.attrib.get("border-color", ""),
                "semantic": _color_to_semantic(child.attrib.get("border-color", "")),
                "id": child.attrib.get("id", ""),
                "children": _parse_children(child),
            })

        elif tag == "table":
            blocks.append(parse_table(child))

        elif tag == "grid":
            blocks.append(parse_grid(child))

        elif tag == "whiteboard":
            token = child.attrib.get("token", "")
            nodes = fetch_whiteboard_nodes(token)
            structure = summarize_whiteboard(nodes)
            blocks.append({
                "type": "whiteboard",
                "token": token,
                "id": child.attrib.get("id", ""),
                "structure": structure,
                "needs_multimodal": whiteboard_needs_image_understanding(structure),
            })

        elif tag == "img":
            blocks.append({
                "type": "image",
                "src": child.attrib.get("src", ""),
                "width": child.attrib.get("width", ""),
                "height": child.attrib.get("height", ""),
                "name": child.attrib.get("name", ""),
                "caption": child.attrib.get("caption", ""),
                "needs_multimodal": True,
            })

        elif tag == "pre":
            code_el = child.find("code")
            blocks.append({
                "type": "code_block",
                "language": child.attrib.get("lang", ""),
                "caption": child.attrib.get("caption", ""),
                "code": code_el.text if code_el is not None else "",
            })

        elif tag == "ul":
            items = ["".join(li.itertext()).strip() for li in child]
            blocks.append({"type": "unordered_list", "items": items})

        elif tag == "ol":
            items = ["".join(li.itertext()).strip() for li in child]
            blocks.append({"type": "ordered_list", "items": items})

        elif tag == "hr":
            blocks.append({"type": "divider"})

        elif tag == "cite":
            ct = child.attrib.get("type", "")
            if ct == "doc":
                blocks.append({
                    "type": "citation",
                    "cite_type": "doc",
                    "doc_id": child.attrib.get("doc-id", ""),
                    "title": child.attrib.get("title", ""),
                    "file_type": child.attrib.get("file-type", ""),
                })
            elif ct == "user":
                blocks.append({
                    "type": "citation",
                    "cite_type": "user",
                    "user_id": child.attrib.get("user-id", ""),
                    "user_name": child.attrib.get("user-name", ""),
                })

        elif tag == "checkbox":
            blocks.append({
                "type": "checkbox",
                "done": child.attrib.get("done", "false") == "true",
                "text": "".join(child.itertext()).strip(),
            })

        elif tag == "bookmark":
            blocks.append({
                "type": "bookmark",
                "name": child.attrib.get("name", ""),
                "href": child.attrib.get("href", ""),
            })

        # Also recursively scan inline elements inside paragraphs
        _collect_inline_elements(child, blocks)

    return blocks


def _collect_inline_elements(parent: ET.Element, blocks: list[dict]) -> None:
    """Collect images and citations that appear inline within text blocks.

    Uses a parent-tracking map since stdlib ElementTree lacks getparent().
    """
    # Build parent map
    parent_map: dict[int, ET.Element] = {}
    for ancestor in parent.iter():
        for child in ancestor:
            parent_map[id(child)] = ancestor

    for img in parent.iter("img"):
        p = parent_map.get(id(img))
        if p is not None and p.tag not in ("img",):
            blocks.append({
                "type": "image",
                "src": img.attrib.get("src", ""),
                "width": img.attrib.get("width", ""),
                "height": img.attrib.get("height", ""),
                "name": img.attrib.get("name", ""),
                "caption": img.attrib.get("caption", ""),
                "needs_multimodal": True,
                "inline": True,
            })

    for cite in parent.iter("cite"):
        p = parent_map.get(id(cite))
        if p is not None and p.tag not in ("cite",):
            ct = cite.attrib.get("type", "")
            if ct == "doc":
                blocks.append({
                    "type": "citation", "cite_type": "doc",
                    "doc_id": cite.attrib.get("doc-id", ""),
                    "title": cite.attrib.get("title", ""),
                    "file_type": cite.attrib.get("file-type", ""),
                    "inline": True,
                })
            elif ct == "user":
                blocks.append({
                    "type": "citation", "cite_type": "user",
                    "user_id": cite.attrib.get("user-id", ""),
                    "user_name": cite.attrib.get("user-name", ""),
                    "inline": True,
                })


def parse_document_xml(xml_content: str) -> list[dict]:
    """Parse Feishu document XML into structured blocks."""
    wrapped = f"<root>{xml_content}</root>"
    root = ET.fromstring(wrapped)
    return _parse_children(root)


def iter_blocks(blocks: list[dict]) -> list[dict]:
    """Return a flattened view of nested blocks."""
    flattened: list[dict] = []
    for block in blocks:
        flattened.append(block)
        children = block.get("children") or []
        if children:
            flattened.extend(iter_blocks(children))
        for column in block.get("columns") or []:
            flattened.extend(iter_blocks(column.get("blocks") or []))
    return flattened


# ---------------------------------------------------------------------------
# Multimodal understanding
# ---------------------------------------------------------------------------
def _read_api_key(args: argparse.Namespace) -> str:
    """Resolve API key from args, env, or key file."""
    if args.api_key:
        return args.api_key
    key = os.environ.get("MODELHUB_API_KEY", "").strip()
    if key:
        return key
    key_file = os.environ.get("MODELHUB_API_KEY_FILE", "").strip()
    if not key_file:
        key_file = os.environ.get("MULTIMODAL_API_KEY_FILE", "").strip()
    if key_file:
        path = Path(key_file).expanduser()
        if path.exists():
            return path.read_text(encoding="utf-8").strip()
    key = os.environ.get("MULTIMODAL_API_KEY", "").strip()
    if key:
        return key
    raise RuntimeError(
        "No API key found. Set MODELHUB_API_KEY, MULTIMODAL_API_KEY, "
        "MODELHUB_API_KEY_FILE, or pass --api-key."
    )


def check_multimodal_runtime(args: argparse.Namespace) -> dict[str, Any]:
    """Fail early when multimodal mode is requested but runtime is unusable."""
    if not args.multimodal:
        return {"status": "skipped"}

    api_key = _read_api_key(args)
    provider = args.provider or os.environ.get("MULTIMODAL_PROVIDER", "modelhub")
    model = args.model or os.environ.get("MODELHUB_MODEL", "gpt-5.5-2026-04-24")
    endpoint = args.endpoint or os.environ.get(
        "MODELHUB_ENDPOINT",
        "https://aidp.bytedance.net/api/modelhub/online/v2/crawl",
    )

    result: dict[str, Any] = {
        "status": "ok",
        "provider": provider,
        "model": model,
        "endpoint_configured": bool(endpoint),
        "api_key_configured": bool(api_key),
        "live_check": "skipped",
    }

    if args.skip_multimodal_health_check:
        return result

    if provider == "modelhub":
        payload = {
            "stream": False,
            "model": model,
            "max_tokens": 16,
            "messages": [{"role": "user", "content": [{"type": "text", "text": "health check"}]}],
        }
        resp = requests.post(
            _endpoint_with_ak(endpoint, api_key),
            headers={"Content-Type": "application/json", "X-TT-LOGID": "pm-agent-os-healthcheck"},
            json=payload,
            timeout=(args.connect_timeout, min(args.read_timeout, 30)),
        )
        if resp.status_code >= 400:
            raise RuntimeError(f"ModelHub health check failed: HTTP {resp.status_code}: {resp.text[:300]}")
        result["live_check"] = "ok"
    else:
        result["live_check"] = "key_checked_only"
    return result


def download_doc_media(doc_token: str, media_id: str, work_dir: Path) -> Optional[Path]:
    """Download a media asset from a Feishu document.

    lark-cli requires --output to be a relative path within cwd, so we
    pass only the filename and let the file land in work_dir.
    """
    safe_name = media_id[:30]  # avoid overly long filenames
    result = subprocess.run(
        [
            "lark-cli", "docs", "+media-preview",
            "--token", media_id,
            "--output", safe_name,
            "--json",
        ],
        capture_output=True, text=True, timeout=30,
        cwd=str(work_dir),
    )
    try:
        data = parse_lark_json(result.stdout)
        if data.get("ok"):
            saved = Path(data["data"]["saved_path"])
            if saved.exists():
                return saved
    except Exception:
        pass
    # Fallback: check if the file landed in work_dir
    for ext in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
        candidate = work_dir / f"{safe_name}{ext}"
        if candidate.exists():
            return candidate
    return None


def encode_image(path: Path) -> str:
    size = path.stat().st_size
    if size > MAX_IMAGE_BYTES:
        raise ValueError(f"Image exceeds 5 MB: {path} ({size} bytes)")

    raw = path.read_bytes()
    # Compress images > 300KB to JPEG to reduce transfer size
    if size > 300 * 1024:
        try:
            from PIL import Image as PILImage
            img = PILImage.open(io.BytesIO(raw))
            w, h = img.size
            if w > 1200:
                ratio = 1200 / w
                img = img.resize((1200, int(h * ratio)), PILImage.LANCZOS)
            buf = io.BytesIO()
            img.convert("RGB").save(buf, format="JPEG", quality=75)
            raw = buf.getvalue()
            mime = "image/jpeg"
        except Exception:
            mime, _ = mimetypes.guess_type(path.name)
            if not mime:
                mime = "image/png"
    else:
        mime, _ = mimetypes.guess_type(path.name)
        if not mime:
            mime = "image/png"

    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _endpoint_with_ak(endpoint: str, api_key: str) -> str:
    """Attach the ModelHub ak query parameter without leaking it to logs."""
    parsed = urlparse(endpoint)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query.setdefault("ak", api_key)
    return urlunparse(parsed._replace(query=urlencode(query)))


def call_multimodal(
    prompt: str,
    images: list[Path],
    args: argparse.Namespace,
) -> str:
    """Call a multimodal LLM to understand images."""
    image_uris = [encode_image(p) for p in images]

    provider = args.provider or os.environ.get("MULTIMODAL_PROVIDER", "modelhub")
    api_key = _read_api_key(args)
    model = args.model or os.environ.get("MODELHUB_MODEL", "gpt-5.5-2026-04-24")

    if provider == "modelhub":
        endpoint = args.endpoint or os.environ.get(
            "MODELHUB_ENDPOINT",
            "https://aidp.bytedance.net/api/modelhub/online/v2/crawl",
        )
        max_tokens = int(os.environ.get("MODELHUB_MAX_TOKENS", "6000"))
        logid = os.environ.get("MODELHUB_LOGID", "pm-agent-os-feishu2structured")
        content: list[dict] = [{"type": "text", "text": prompt}]
        for uri in image_uris:
            content.append({
                "type": "image_url",
                "image_url": {"url": uri, "detail": "auto"},
            })

        payload = {
            "stream": False,
            "model": model,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": content}],
        }
        resp = requests.post(
            _endpoint_with_ak(endpoint, api_key),
            headers={"Content-Type": "application/json", "X-TT-LOGID": logid},
            json=payload,
            timeout=(args.connect_timeout, args.read_timeout),
        )
        if resp.status_code >= 400:
            raise RuntimeError(f"ModelHub HTTP {resp.status_code}: {resp.text[:500]}")
        data = resp.json()
        try:
            return data["choices"][0]["message"]["content"] or ""
        except Exception as exc:
            raise RuntimeError(f"Unexpected ModelHub response: {json.dumps(data, ensure_ascii=False)[:500]}") from exc

    elif provider in ("openai", "custom"):
        from openai import OpenAI
        endpoint = args.endpoint or os.environ.get("MULTIMODAL_ENDPOINT", "")
        client = OpenAI(
            api_key=api_key,
            base_url=endpoint or None,
            timeout=float(os.environ.get("MULTIMODAL_TIMEOUT", "90")),
        )
        content = [{"type": "text", "text": prompt}]
        for uri in image_uris:
            content.append({
                "type": "image_url",
                "image_url": {"url": uri, "detail": "auto"},
            })
        resp = client.chat.completions.create(
            model=model, messages=[{"role": "user", "content": content}],
            max_tokens=2000,
        )
        return resp.choices[0].message.content or ""

    else:
        raise ValueError(f"Unknown provider: {provider}")


def classify_media_impact(block: dict, default: str = "unknown") -> str:
    """Classify how much a failed media item may affect product understanding."""
    if block.get("type") == "whiteboard":
        return "critical"

    text = " ".join(
        str(block.get(k, ""))
        for k in ("name", "caption", "src", "id", "text")
    ).lower()
    critical_markers = [
        "流程", "架构", "评测", "实验", "数据", "指标", "方案", "截图",
        "flow", "diagram", "architecture", "metric", "experiment", "evaluation",
    ]
    decorative_markers = ["logo", "icon", "avatar", "cover", "banner", "decorative"]
    if any(marker in text for marker in critical_markers):
        return "critical"
    if any(marker in text for marker in decorative_markers):
        return "decorative"
    return default


def enrich_images(
    blocks: list[dict], doc_token: str, args: argparse.Namespace,
) -> list[dict]:
    """Download images, call multimodal LLM, and inject understanding."""
    if not args.multimodal:
        return blocks

    # Collect images needing understanding
    flat_blocks = iter_blocks(blocks)
    image_blocks = [b for b in flat_blocks if b.get("type") == "image" and b.get("needs_multimodal")]

    if not image_blocks:
        return blocks

    with tempfile.TemporaryDirectory() as tmpdir:
        work_dir = Path(tmpdir)
        images_to_analyze: list[Path] = []
        image_map: dict[str, int] = {}  # src → index in images_to_analyze

        for b in image_blocks:
            src = b.get("src", "")
            if not src:
                continue
            path = download_doc_media(doc_token, src, work_dir)
            if path:
                images_to_analyze.append(path)
                image_map[src] = len(images_to_analyze) - 1

        if not images_to_analyze:
            for b in flat_blocks:
                if b.get("type") == "image" and b.get("needs_multimodal"):
                    b["multimodal_error"] = "media_download_failed"
                    b["needs_retry"] = True
                    b["impact_level"] = classify_media_impact(b, default="unknown")
            return blocks

        # Process one image at a time for per-image understanding
        prompt = (
            "请详细描述这张图片的内容。注意：\n"
            "1. 如果是架构图/流程图：描述节点、关系、数据流、关键实体\n"
            "2. 如果是表格/数据截图：提取其中的文字、数据、指标\n"
            "3. 如果是UI截图：描述界面布局、功能按钮、用户操作路径\n"
            "4. 保留所有中文原文，不要翻译\n"
            "请用中文回复。"
        )

        all_descriptions: list[str] = []
        for i in range(0, len(images_to_analyze), MAX_IMAGES_PER_CALL):
            batch = images_to_analyze[i:i + MAX_IMAGES_PER_CALL]
            for img_path in batch:
                try:
                    desc = call_multimodal(prompt, [img_path], args)
                    all_descriptions.append(desc)
                except Exception as e:
                    all_descriptions.append(f"[ERROR] {type(e).__name__}: {e}")

        # Inject per-image understanding back into blocks
        for b in flat_blocks:
            if b.get("type") == "image" and b.get("needs_multimodal"):
                src = b.get("src", "")
                if src in image_map:
                    idx = image_map[src]
                    if idx < len(all_descriptions):
                        desc = all_descriptions[idx]
                        if desc and not desc.startswith("[ERROR]"):
                            b["multimodal_understanding"] = desc
                            b["needs_multimodal"] = False
                        elif desc:
                            b["multimodal_error"] = desc
                            b["needs_retry"] = True
                            b["impact_level"] = classify_media_impact(b, default="useful")
                else:
                    b["multimodal_error"] = "media_download_failed"
                    b["needs_retry"] = True
                    b["impact_level"] = classify_media_impact(b, default="unknown")

    return blocks


def enrich_whiteboards(
    blocks: list[dict], args: argparse.Namespace,
) -> list[dict]:
    """Export low-text whiteboards as images and run multimodal understanding."""
    if not args.multimodal:
        return blocks

    flat_blocks = iter_blocks(blocks)
    whiteboards = [
        b for b in blocks
        if b.get("type") == "whiteboard" and b.get("needs_multimodal")
    ]
    whiteboards.extend(
        b for b in flat_blocks
        if b.get("type") == "whiteboard" and b.get("needs_multimodal") and b not in whiteboards
    )
    if not whiteboards:
        return blocks

    prompt = (
        "这是一张飞书白板截图。请不要只依赖节点文字，因为该白板可能文字密度很低。请结合颜色、布局、连线、"
        "泳道/分组、横纵轴标签、箭头方向理解整张图：\n"
        "1. 这张图表达的核心主题是什么\n"
        "2. 有哪些模块、角色、流程阶段、输入输出或评测视角\n"
        "3. 箭头、颜色、横向/纵向布局分别代表什么关系\n"
        "4. 对产品需求/PRD 有哪些可用结论、约束、待确认项\n"
        "请保留中文原文，用结构化中文输出。"
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        work_dir = Path(tmpdir)
        for block in whiteboards:
            token = block.get("token", "")
            path = export_whiteboard_image(token, work_dir)
            if not path:
                block["multimodal_error"] = "whiteboard_image_export_failed"
                block["needs_retry"] = True
                block["impact_level"] = "critical"
                continue

            structure = block.get("structure") or {}
            structure_hint = json.dumps(
                {
                    "node_count": structure.get("node_count"),
                    "connector_count": structure.get("connector_count"),
                    "text_chain": structure.get("text_chain"),
                    "text_density": whiteboard_text_density(structure),
                },
                ensure_ascii=False,
            )
            try:
                desc = call_multimodal(f"{prompt}\n\nraw node hint: {structure_hint}", [path], args)
            except Exception as exc:
                desc = f"[ERROR] {type(exc).__name__}: {exc}"

            if desc and not desc.startswith("[ERROR]"):
                block["multimodal_understanding"] = desc
                block["needs_multimodal"] = False
                block["needs_retry"] = False
                block["image_understanding_source"] = "whiteboard_preview_png"
            else:
                block["multimodal_error"] = desc or "empty_multimodal_response"
                block["needs_retry"] = True
                block["impact_level"] = "critical"

    return blocks


# ---------------------------------------------------------------------------
# Feishu comments
# ---------------------------------------------------------------------------
def _text_from_comment_elements(elements: list[dict]) -> str:
    parts: list[str] = []
    for element in elements or []:
        etype = element.get("type", "")
        if etype == "text_run" and element.get("text_run"):
            parts.append(element["text_run"].get("text", ""))
        elif etype == "person" and element.get("person"):
            user_id = element["person"].get("user_id", "")
            parts.append(f"@{user_id}" if user_id else "@person")
        elif etype == "docs_link" and element.get("docs_link"):
            link = element.get("docs_link") or {}
            title = link.get("title") or link.get("url") or "doc"
            parts.append(f"[doc:{title}]")
    return "".join(parts).strip()


def _normalize_comment_reply(reply: dict) -> dict:
    content = reply.get("content", {})
    elements = content.get("elements", [])
    image_tokens = reply.get("extra", {}).get("image_list") or []
    return {
        "reply_id": reply.get("reply_id", ""),
        "user_id": reply.get("user_id", ""),
        "create_time": reply.get("create_time"),
        "update_time": reply.get("update_time"),
        "text": _text_from_comment_elements(elements),
        "image_tokens": image_tokens,
        "images": [
            {
                "token": token,
                "needs_multimodal": True,
                "multimodal_understanding": "",
            }
            for token in image_tokens
        ],
        "reactions": reply.get("reactions", []),
    }


def _normalize_comment(comment: dict, status: str) -> dict:
    replies = [
        _normalize_comment_reply(reply)
        for reply in comment.get("reply_list", {}).get("replies", [])
    ]
    image_tokens: list[str] = []
    for reply in replies:
        image_tokens.extend(reply.get("image_tokens", []))
    return {
        "comment_id": comment.get("comment_id", ""),
        "status": status,
        "is_solved": bool(comment.get("is_solved")),
        "is_whole": bool(comment.get("is_whole")),
        "quote": comment.get("quote", ""),
        "parent_token": comment.get("parent_token", ""),
        "parent_type": comment.get("parent_type", ""),
        "user_id": comment.get("user_id", ""),
        "solver_user_id": comment.get("solver_user_id"),
        "create_time": comment.get("create_time"),
        "update_time": comment.get("update_time"),
        "reply_count": len(replies),
        "image_count": len(image_tokens),
        "image_tokens": image_tokens,
        "replies": replies,
    }


def fetch_comments(file_token: str, file_type: str, args: argparse.Namespace) -> dict:
    if args.no_comments:
        return {
            "status": "skipped",
            "reason": "--no-comments",
            "items": [],
            "counts": {"total": 0, "open": 0, "solved": 0, "images": 0},
            "extraction_gaps": [],
        }

    if not file_token:
        return {
            "status": "unavailable",
            "reason": "missing_file_token",
            "items": [],
            "counts": {"total": 0, "open": 0, "solved": 0, "images": 0},
            "extraction_gaps": [
                {
                    "gap": "Cannot fetch Feishu comments because canonical file token is missing.",
                    "impact": "Review context and owner decisions in comments may be absent.",
                    "suggested_fix": "Pass --comment-file-token or use a Feishu URL that lark-cli drive +inspect can unwrap.",
                }
            ],
        }

    comment_file_type = file_type or DEFAULT_COMMENT_FILE_TYPE
    items: list[dict] = []
    gaps: list[dict] = []
    solved_values = [False] if args.open_comments_only else [False, True]

    for is_solved in solved_values:
        params = {
            "file_token": file_token,
            "file_type": comment_file_type,
            "page_size": 100,
            "is_solved": is_solved,
            "need_reaction": True,
        }
        try:
            data = run_lark_json(
                [
                    "lark-cli", "drive", "file.comments", "list",
                    "--params", json.dumps(params, ensure_ascii=False),
                    "--page-all",
                    "--json",
                ],
                timeout=90,
            )
            if data.get("code") == 0 and data.get("data"):
                status = "solved" if is_solved else "open"
                items.extend(
                    _normalize_comment(comment, status)
                    for comment in data["data"].get("items", [])
                )
            else:
                gaps.append({
                    "gap": f"Failed to fetch {'solved' if is_solved else 'open'} comments.",
                    "source_location": "Feishu comments API",
                    "impact": "Comment context may be incomplete.",
                    "suggested_fix": str(data.get("msg") or data.get("error") or "retry"),
                })
        except Exception as exc:
            gaps.append({
                "gap": f"Failed to fetch {'solved' if is_solved else 'open'} comments.",
                "source_location": "Feishu comments API",
                "impact": "Comment context may be incomplete.",
                "suggested_fix": f"{type(exc).__name__}: {str(exc)[:200]}",
            })

    counts = {
        "total": len(items),
        "open": sum(1 for item in items if item["status"] == "open"),
        "solved": sum(1 for item in items if item["status"] == "solved"),
        "images": sum(item.get("image_count", 0) for item in items),
    }
    return {
        "status": "ok" if not gaps else "partial",
        "file_token": file_token,
        "file_type": comment_file_type,
        "counts": counts,
        "items": items,
        "extraction_gaps": gaps,
    }


def enrich_comment_images(comments: dict, args: argparse.Namespace) -> dict:
    """Download and understand images attached to Feishu comments."""
    if comments.get("status") in ("skipped", "unavailable"):
        return comments

    token_to_refs: dict[str, list[dict]] = {}
    for comment in comments.get("items", []):
        for reply in comment.get("replies", []):
            for image in reply.get("images", []):
                token = image.get("token", "")
                if token:
                    token_to_refs.setdefault(token, []).append(image)

    if not token_to_refs:
        return comments

    if not args.multimodal:
        for refs in token_to_refs.values():
            for image in refs:
                image["needs_multimodal"] = True
                image["needs_retry"] = True
                image["multimodal_error"] = "multimodal_not_requested"
        return comments

    prompt = (
        "这是一张飞书评论里的截图附件。请提取对产品需求有用的信息：\n"
        "1. 关键文字、数字、ID、国家/地区、状态和页面名称\n"
        "2. 如果是后台配置页，说明配置对象、筛选条件、是否生效\n"
        "3. 如果是 UI 截图，说明用户路径和与需求相关的控件\n"
        "4. 输出对 PRD 的影响、风险和待确认项\n"
        "不要泛泛描述图片。请用中文回复。"
    )

    gaps: list[dict] = comments.setdefault("extraction_gaps", [])
    with tempfile.TemporaryDirectory() as tmpdir:
        work_dir = Path(tmpdir)
        for token, refs in token_to_refs.items():
            path = download_doc_media("", token, work_dir)
            if not path:
                for image in refs:
                    image["needs_multimodal"] = True
                    image["needs_retry"] = True
                    image["multimodal_error"] = "media_download_failed"
                gaps.append({
                    "gap": "Failed to download comment image.",
                    "source_location": token,
                    "impact_level": "useful",
                    "impact": "Comment screenshot context may be incomplete.",
                    "suggested_fix": "Retry media preview or ask the document owner to expose the screenshot.",
                })
                continue

            try:
                desc = call_multimodal(prompt, [path], args)
            except Exception as exc:
                desc = f"[ERROR] {type(exc).__name__}: {exc}"

            for image in refs:
                if desc and not desc.startswith("[ERROR]"):
                    image["multimodal_understanding"] = desc
                    image["needs_multimodal"] = False
                    image["needs_retry"] = False
                else:
                    image["needs_multimodal"] = True
                    image["needs_retry"] = True
                    image["multimodal_error"] = desc or "empty_multimodal_response"
            if not desc or desc.startswith("[ERROR]"):
                gaps.append({
                    "gap": "Failed to understand comment image with multimodal model.",
                    "source_location": token,
                    "impact_level": "useful",
                    "impact": "Comment screenshot context may be incomplete.",
                    "suggested_fix": desc or "retry",
                })

    comments["counts"]["images_understood"] = sum(
        1
        for item in comments.get("items", [])
        for reply in item.get("replies", [])
        for image in reply.get("images", [])
        if not image.get("needs_multimodal")
    )
    comments["counts"]["images_needing_retry"] = sum(
        1
        for item in comments.get("items", [])
        for reply in item.get("replies", [])
        for image in reply.get("images", [])
        if image.get("needs_retry")
    )
    if comments.get("extraction_gaps"):
        comments["status"] = "partial"
    return comments


def collect_extraction_gaps(blocks: list[dict], comments: dict) -> tuple[list[dict], list[dict]]:
    """Collect media/comment gaps and a retry manifest for follow-up runs."""
    gaps: list[dict] = []
    retry_manifest: list[dict] = []

    for block in iter_blocks(blocks):
        if not block.get("needs_retry"):
            continue
        source_type = block.get("type", "block")
        source_location = block.get("id") or block.get("token") or block.get("src") or "unknown"
        error = block.get("multimodal_error") or block.get("error") or "needs_retry"
        impact_level = block.get("impact_level") or classify_media_impact(block, default="unknown")
        suggested_fix = "Retry feishu2structured with --multimodal after confirming media permissions and ModelHub availability."
        gaps.append({
            "gap": f"{source_type} enrichment failed: {error}",
            "source_location": source_location,
            "source_type": source_type,
            "impact_level": impact_level,
            "impact": "Rich visual context may be missing from the Doc Understanding Pack.",
            "suggested_fix": suggested_fix,
        })
        retry_manifest.append({
            "source_type": source_type,
            "source_location": source_location,
            "reason": error,
            "impact_level": impact_level,
            "suggested_command": "python scripts/feishu2structured.py --doc <DOC_URL> --multimodal --output pack.json",
        })

    for gap in comments.get("extraction_gaps") or []:
        normalized = dict(gap)
        normalized.setdefault("impact_level", "useful")
        gaps.append(normalized)

    for comment in comments.get("items", []):
        for reply in comment.get("replies", []):
            for image in reply.get("images", []):
                if not image.get("needs_retry"):
                    continue
                token = image.get("token") or "unknown"
                error = image.get("multimodal_error") or "needs_retry"
                retry_manifest.append({
                    "source_type": "comment_image",
                    "source_location": token,
                    "comment_id": comment.get("comment_id", ""),
                    "reply_id": reply.get("reply_id", ""),
                    "reason": error,
                    "impact_level": "useful",
                    "suggested_command": "python scripts/feishu2structured.py --doc <DOC_URL> --multimodal --output pack.json",
                })

    return gaps, retry_manifest


def build_evidence_map(blocks: list[dict], comments: dict) -> list[dict]:
    """Build block-level evidence inventory for downstream claim mapping."""
    evidence: list[dict] = []
    for idx, block in enumerate(iter_blocks(blocks), start=1):
        source_type = block.get("type", "block")
        if source_type not in ("heading", "paragraph", "table", "image", "whiteboard", "callout", "grid", "citation"):
            continue
        summary = block.get("text") or block.get("caption") or block.get("name") or block.get("multimodal_understanding") or ""
        if source_type == "table":
            summary = f"table rows={block.get('row_count', 0)} headers={[h.get('text', '') for h in block.get('headers', [])]}"
        if source_type == "whiteboard":
            structure = block.get("structure") or {}
            summary = block.get("multimodal_understanding") or structure.get("text_chain") or "whiteboard visual structure"
        evidence.append({
            "evidence_id": f"block-{idx}",
            "source_type": source_type,
            "location": block.get("id") or block.get("token") or block.get("src") or "",
            "summary": str(summary)[:500],
            "gap": block.get("multimodal_error", "") if block.get("needs_retry") else "",
        })

    for comment in comments.get("items", []):
        for reply in comment.get("replies", []):
            if not reply.get("text") and not reply.get("images"):
                continue
            evidence.append({
                "evidence_id": f"comment-{comment.get('comment_id', '')}-{reply.get('reply_id', '')}",
                "source_type": "comment",
                "location": comment.get("comment_id", ""),
                "summary": reply.get("text", "")[:500],
                "gap": "",
            })
    return evidence


def infer_title_from_blocks(blocks: list[dict]) -> str:
    for block in blocks:
        if block.get("type") == "title" and block.get("text"):
            return block["text"]
    for block in blocks:
        if block.get("type") == "heading" and block.get("level") == 1 and block.get("text"):
            return block["text"]
    return ""


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
def build_summary(blocks: list[dict]) -> dict:
    stats = {
        "total_blocks": len(blocks),
        "headings": 0,
        "tables": 0,
        "images": 0,
        "whiteboards": 0,
        "callouts": 0,
        "grids": 0,
        "code_blocks": 0,
        "citations": 0,
    }
    outline = []
    for b in iter_blocks(blocks):
        t = b.get("type", "")
        if t == "heading":
            stats["headings"] += 1
            outline.append({"level": b["level"], "text": b["text"][:100]})
        elif t == "table":
            stats["tables"] += 1
        elif t == "image":
            stats["images"] += 1
        elif t == "whiteboard":
            stats["whiteboards"] += 1
        elif t == "callout":
            stats["callouts"] += 1
        elif t == "grid":
            stats["grids"] += 1
        elif t == "code_block":
            stats["code_blocks"] += 1
        elif t == "citation":
            stats["citations"] += 1

    return {"stats": stats, "outline": outline}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Citation following (default, depth=1)
# ---------------------------------------------------------------------------
_CITATION_CACHE: dict[str, Optional[dict]] = {}

def _extract_doc_citations(blocks: list[dict]) -> list[dict]:
    """Extract unique document citations from blocks."""
    seen: set[str] = set()
    citations: list[dict] = []
    for b in iter_blocks(blocks):
        if b.get("type") == "citation" and b.get("cite_type") == "doc":
            doc_id = b.get("doc_id", "")
            if doc_id and doc_id not in seen:
                seen.add(doc_id)
                citations.append(b)
    return citations


def _follow_citation(doc_id: str) -> Optional[dict]:
    """Fetch a cited document. Returns None for inaccessible/invalid docs."""
    if doc_id in _CITATION_CACHE:
        return _CITATION_CACHE[doc_id]

    try:
        result = subprocess.run(
            ["lark-cli", "docs", "+fetch", "--api-version", "v2",
             "--doc", doc_id, "--detail", "with-ids", "--json"],
            capture_output=True, text=True, timeout=30,
        )
        data = json.loads(result.stdout)
        if data.get("ok"):
            content = data["data"]["document"]["content"]
            blocks = parse_document_xml(content)
            pack = {
                "doc_id": doc_id,
                "blocks": blocks,
                "summary": build_summary(blocks),
            }
            _CITATION_CACHE[doc_id] = pack
            return pack
        else:
            error_type = data.get("error", {}).get("type", "unknown")
            _CITATION_CACHE[doc_id] = {
                "doc_id": doc_id,
                "status": "inaccessible",
                "reason": error_type,
            }
            return None
    except Exception as e:
        _CITATION_CACHE[doc_id] = {
            "doc_id": doc_id,
            "status": "error",
            "reason": str(e)[:100],
        }
        return None


def follow_citations(blocks: list[dict]) -> list[dict]:
    """Follow all document citations (depth=1). Inaccessible docs are skipped."""
    citations = _extract_doc_citations(blocks)
    if not citations:
        return []

    followed: list[dict] = []
    for cite in citations:
        doc_id = cite.get("doc_id", "")
        pack = _follow_citation(doc_id)
        if pack and "status" not in pack:
            followed.append({
                "cited_by": cite.get("title", "") or doc_id,
                "doc_id": doc_id,
                "summary": pack["summary"],
                "blocks": pack["blocks"],
            })
        else:
            # Record inaccessible docs
            followed.append({
                "cited_by": cite.get("title", "") or doc_id,
                "doc_id": doc_id,
                "status": pack.get("status", "inaccessible") if pack else "inaccessible",
                "reason": pack.get("reason", "") if pack else "",
            })
    return followed


def main() -> None:
    global WHITEBOARD_NODE_FETCH_ENABLED
    args = parse_args()
    WHITEBOARD_NODE_FETCH_ENABLED = not args.no_whiteboard_nodes
    multimodal_runtime: dict[str, Any] = {"status": "skipped"}
    if args.multimodal:
        try:
            multimodal_runtime = check_multimodal_runtime(args)
        except Exception as exc:
            print(
                "FATAL: Multimodal runtime is not ready. "
                "Set MODELHUB_API_KEY / MODELHUB_API_KEY_FILE, verify MODELHUB_ENDPOINT and MODELHUB_MODEL, "
                f"or pass --skip-multimodal-health-check after confirming the issue. Detail: {type(exc).__name__}: {exc}",
                file=sys.stderr,
            )
            sys.exit(2)

    inspected = inspect_document(args.doc)

    # Phase 1: Fetch & parse
    try:
        doc_token, xml_content = fetch_document_xml(args.doc)
    except Exception as e:
        print(f"FATAL: Failed to fetch document: {e}", file=sys.stderr)
        sys.exit(1)

    blocks = parse_document_xml(xml_content)

    # Phase 2: Enrich with multimodal understanding
    blocks = enrich_whiteboards(blocks, args)
    blocks = enrich_images(blocks, doc_token, args)

    # Phase 3: Follow document citations (default, depth=1)
    cited_docs = follow_citations(blocks)

    # Phase 4: Fetch Feishu comments and multimodal comment attachments.
    comment_file_token = (
        args.comment_file_token
        or inspected.get("token")
        or doc_token
    )
    comment_file_type = (
        args.comment_file_type
        or inspected.get("type")
        or infer_file_type_from_ref(args.doc)
    )
    comments = fetch_comments(comment_file_token, comment_file_type, args)
    comments = enrich_comment_images(comments, args)
    extraction_gaps, retry_manifest = collect_extraction_gaps(blocks, comments)
    evidence_map = build_evidence_map(blocks, comments)

    # Build output
    summary = build_summary(blocks)
    output: dict[str, Any] = {
        "schema_version": "3.2.0",
        "document_meta": {
            "source_url": args.doc if "/" in args.doc else f"https://bytedance.larkoffice.com/wiki/{args.doc}",
            "doc_token": doc_token,
            "canonical_token": inspected.get("token") or doc_token,
            "canonical_type": inspected.get("type") or infer_file_type_from_ref(args.doc),
            "title": inspected.get("title") or infer_title_from_blocks(blocks),
            "wiki_node": inspected.get("wiki_node"),
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "lark_cli": detect_lark_cli_capabilities(),
        },
        "runtime": {
            "multimodal": multimodal_runtime,
        },
        "summary": summary,
        "blocks": blocks,
        "cited_documents": cited_docs,
        "comments": comments,
        "evidence_map": evidence_map,
        "extraction_gaps": extraction_gaps,
        "retry_manifest": retry_manifest,
    }

    if args.include_raw_xml:
        output["raw_xml"] = xml_content

    rendered = json.dumps(output, ensure_ascii=False, indent=2)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
