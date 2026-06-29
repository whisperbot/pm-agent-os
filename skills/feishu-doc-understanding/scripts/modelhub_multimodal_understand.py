#!/usr/bin/env python3
"""Call ModelHub multimodal chat completions for Feishu rich-content understanding.

The API key must be provided through MODELHUB_API_KEY or MODELHUB_API_KEY_FILE.
This script intentionally does not accept API keys through command-line
arguments to avoid shell-history leaks.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import requests
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse


DEFAULT_ENDPOINT = "https://aidp.bytedance.net/api/modelhub/online/v2/crawl"
DEFAULT_MODEL = "gpt-5.5-2026-04-24"
MAX_IMAGES = 10
MAX_IMAGE_BYTES = 5 * 1024 * 1024


def read_api_key() -> str:
    api_key = os.environ.get("MODELHUB_API_KEY", "").strip()
    if api_key:
        return api_key

    key_file = os.environ.get("MODELHUB_API_KEY_FILE", "").strip()
    if key_file:
        key_path = Path(key_file).expanduser()
        if not key_path.exists():
            raise SystemExit("MODELHUB_API_KEY_FILE is set, but the file does not exist.")
        file_key = key_path.read_text(encoding="utf-8").strip()
        if file_key:
            return file_key
        raise SystemExit("MODELHUB_API_KEY_FILE is set, but the file is empty.")

    raise SystemExit("Set MODELHUB_API_KEY or MODELHUB_API_KEY_FILE before calling ModelHub.")


def image_file_to_data_uri(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Image file not found: {path}")
    size = path.stat().st_size
    if size > MAX_IMAGE_BYTES:
        raise ValueError(f"Image file exceeds 5 MB limit: {path} ({size} bytes)")

    mime_type, _ = mimetypes.guess_type(path.name)
    if not mime_type:
        mime_type = "image/png"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{data}"


def build_content(prompt: str, image_urls: list[str], image_files: list[Path]) -> list[dict[str, Any]]:
    images: list[str] = list(image_urls)
    images.extend(image_file_to_data_uri(path) for path in image_files)

    if not images:
        raise ValueError("Provide at least one --image-url or --image-file.")
    if len(images) > MAX_IMAGES:
        raise ValueError(f"ModelHub supports at most {MAX_IMAGES} images per call.")

    content: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
    for image in images:
        content.append(
            {
                "type": "image_url",
                "image_url": {
                    "url": image,
                    "detail": "auto",
                },
            }
        )
    return content


def endpoint_with_ak(endpoint: str, api_key: str) -> str:
    parsed = urlparse(endpoint)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query.setdefault("ak", api_key)
    return urlunparse(parsed._replace(query=urlencode(query)))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Understand Feishu screenshots, diagrams, and whiteboards through ModelHub."
    )
    parser.add_argument(
        "--prompt",
        required=True,
        help="Instruction for the multimodal understanding task.",
    )
    parser.add_argument(
        "--image-url",
        action="append",
        default=[],
        help="Externally accessible image URL. Repeat for multiple images.",
    )
    parser.add_argument(
        "--image-file",
        action="append",
        default=[],
        type=Path,
        help="Local image file. It will be sent as a base64 data URI. Repeat for multiple images.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional output path for the full JSON response.",
    )
    parser.add_argument(
        "--connect-timeout",
        type=float,
        default=float(os.environ.get("MODELHUB_CONNECT_TIMEOUT", "10")),
        help="ModelHub HTTP connect timeout in seconds.",
    )
    parser.add_argument(
        "--read-timeout",
        type=float,
        default=float(os.environ.get("MODELHUB_READ_TIMEOUT", os.environ.get("MODELHUB_TIMEOUT", "180"))),
        help="ModelHub HTTP read timeout in seconds.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_key = read_api_key()

    endpoint = os.environ.get("MODELHUB_ENDPOINT", DEFAULT_ENDPOINT)
    model = os.environ.get("MODELHUB_MODEL", DEFAULT_MODEL)
    max_tokens = int(os.environ.get("MODELHUB_MAX_TOKENS", "4000"))
    detail = os.environ.get("MODELHUB_IMAGE_DETAIL", "auto")
    logid = os.environ.get("MODELHUB_LOGID", "pm-agent-os-feishu-understanding")

    # Build content with compression for large images
    content = build_content(args.prompt, args.image_url, args.image_file)

    # Apply detail level to image_url blocks
    for item in content:
        if item.get("type") == "image_url" and "image_url" in item:
            item["image_url"]["detail"] = detail

    payload = {
        "stream": False,
        "model": model,
        "max_tokens": max_tokens,
        "messages": [
            {
                "role": "user",
                "content": content,
            }
        ],
    }
    response = requests.post(
        endpoint_with_ak(endpoint, api_key),
        headers={"Content-Type": "application/json", "X-TT-LOGID": logid},
        json=payload,
        timeout=(args.connect_timeout, args.read_timeout),
    )
    if response.status_code >= 400:
        raise SystemExit(f"ModelHub HTTP {response.status_code}: {response.text[:500]}")
    rendered = json.dumps(response.json(), ensure_ascii=False, indent=2)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
