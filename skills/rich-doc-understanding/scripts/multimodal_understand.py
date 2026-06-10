#!/usr/bin/env python3
"""Call an OpenAI-compatible multimodal chat completion endpoint.

The API key must be provided through MULTIMODAL_API_KEY or MULTIMODAL_API_KEY_FILE.
This script intentionally does not accept API keys through command-line
arguments to avoid shell-history leaks.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
from pathlib import Path
from typing import Any

from openai import OpenAI


MAX_IMAGES = 10
MAX_IMAGE_BYTES = 5 * 1024 * 1024


def read_api_key() -> str:
    api_key = os.environ.get("MULTIMODAL_API_KEY", "").strip()
    if api_key:
        return api_key

    key_file = os.environ.get("MULTIMODAL_API_KEY_FILE", "").strip()
    if key_file:
        key_path = Path(key_file).expanduser()
        if not key_path.exists():
            raise SystemExit("MULTIMODAL_API_KEY_FILE is set, but the file does not exist.")
        file_key = key_path.read_text(encoding="utf-8").strip()
        if file_key:
            return file_key
        raise SystemExit("MULTIMODAL_API_KEY_FILE is set, but the file is empty.")

    raise SystemExit("Set MULTIMODAL_API_KEY or MULTIMODAL_API_KEY_FILE before calling the model.")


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
        raise ValueError(f"This helper supports at most {MAX_IMAGES} images per call.")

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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Understand screenshots, diagrams, and whiteboards through a multimodal model."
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
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_key = read_api_key()

    endpoint = os.environ.get("MULTIMODAL_ENDPOINT", "").strip()
    if not endpoint:
        raise SystemExit("Set MULTIMODAL_ENDPOINT before calling the model.")
    model = os.environ.get("MULTIMODAL_MODEL", "").strip()
    if not model:
        raise SystemExit("Set MULTIMODAL_MODEL before calling the model.")
    max_tokens = int(os.environ.get("MULTIMODAL_MAX_TOKENS", "1200"))
    logid = os.environ.get("MULTIMODAL_LOGID", "pm-agent-os-rich-doc-understanding")

    client = OpenAI(
        api_key=api_key,
        base_url=endpoint,
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": build_content(args.prompt, args.image_url, args.image_file),
            }
        ],
        max_tokens=max_tokens,
        stream=False,
        extra_headers={"X-TT-LOGID": logid},
    )

    payload = json.loads(response.model_dump_json())
    rendered = json.dumps(payload, ensure_ascii=False, indent=2)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
