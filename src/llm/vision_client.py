from __future__ import annotations

import base64
from pathlib import Path

from loguru import logger
from openai import OpenAI

from src.config import VisionConfig


class VisionLLMClient:
    def __init__(self, config: VisionConfig):
        config.validate_key()
        self.config = config
        self.provider = config.provider
        self._client = OpenAI(base_url=config.base_url, api_key=config.api_key)

    def analyze_images(
        self,
        system_prompt: str,
        image_paths: list[str | Path],
        user_text: str = "请分析以上简历图片，提取结构化信息并返回 JSON。",
    ) -> str:
        logger.info(f"[Vision:{self.config.model}] 发送 {len(image_paths)} 张图片")
        content_parts: list[dict] = []
        for image_path in image_paths:
            path = Path(image_path)
            b64 = base64.b64encode(path.read_bytes()).decode("utf-8")
            mime = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".webp": "image/webp",
            }.get(path.suffix.lower(), "image/png")
            content_parts.append(
                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
            )
        content_parts.append({"type": "text", "text": user_text})
        response = self._client.chat.completions.create(
            model=self.config.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content_parts},
            ],
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )
        return response.choices[0].message.content or ""
