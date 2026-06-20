from __future__ import annotations

from loguru import logger
from openai import OpenAI

from src.config import LLMConfig


class LLMClient:
    def __init__(self, config: LLMConfig):
        config.validate_key()
        self.config = config
        self.provider = config.provider
        self._client = OpenAI(base_url=config.base_url, api_key=config.api_key)

    def chat(self, system_prompt: str, user_prompt: str) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        logger.info(f"[{self.provider}:{self.config.model}] 发送文本请求")
        response = self._client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or ""
