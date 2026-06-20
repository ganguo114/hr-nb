from __future__ import annotations

import json
from typing import Any

from loguru import logger
from pydantic import BaseModel


def extract_json(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("```"):
        lines = raw.splitlines()
        raw = "\n".join(lines[1:])
        if raw.rstrip().endswith("```"):
            raw = raw.rstrip()[:-3]
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or start >= end:
        raise ValueError(f"无法从输出中提取 JSON: {raw[:200]}...")
    return raw[start : end + 1]


def filter_model_fields(data: dict[str, Any], model_cls: type[BaseModel]) -> dict[str, Any]:
    return {k: v for k, v in data.items() if k in model_cls.model_fields}


def chat_with_json_retry(
    client: Any,
    system_prompt: str,
    user_prompt: str,
    max_retries: int = 2,
    is_vision: bool = False,
    image_paths: list[Any] | None = None,
) -> dict[str, Any]:
    last_error: Exception | None = None
    raw = ""
    for attempt in range(max_retries + 1):
        try:
            if is_vision and image_paths:
                raw = client.analyze_images(system_prompt, image_paths, user_prompt)
            else:
                raw = client.chat(system_prompt, user_prompt)
            return json.loads(extract_json(raw))
        except Exception as exc:
            last_error = exc
            if attempt < max_retries:
                logger.warning(f"JSON 解析失败，准备重试 {attempt + 1}/{max_retries + 1}: {exc}")
                user_prompt = (
                    f"{user_prompt}\n\n上一次输出不是合法 JSON。"
                    "请只返回一个合法 JSON object，不要任何额外文本。"
                )
            else:
                logger.error(f"JSON 解析最终失败: {raw[:300] if raw else 'N/A'}")
                raise ValueError(f"经过 {max_retries + 1} 次尝试仍无法解析 JSON: {last_error}")
    return {}
