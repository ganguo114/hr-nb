from __future__ import annotations

import re
from typing import Any


def coerce_str_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return []
        parts = [
            item.strip(" \t\r\n-•；;，,。")
            for item in re.split(r"[\n；;。]|(?:\d+[\.、])", stripped)
        ]
        return [item for item in parts if item] or [stripped]
    return [str(value)]


def coerce_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (int, float)):
        return f"{value:g}分"
    if isinstance(value, list):
        return "；".join(coerce_str_list(value))
    if isinstance(value, dict):
        return "；".join(f"{k}: {v}" for k, v in value.items())
    return str(value)
