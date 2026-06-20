from __future__ import annotations

from pathlib import Path

from src.agents.base import BaseAgent, VisionBaseAgent
from src.llm.prompts import (
    RESUME_PARSE_TEXT_SYSTEM,
    RESUME_PARSE_TEXT_USER,
    RESUME_PARSE_VISION_SYSTEM,
    RESUME_PARSE_VISION_USER,
)
from src.models.resume import ResumeData
from src.utils.json_utils import chat_with_json_retry, filter_model_fields


class VisionResumeParserAgent(VisionBaseAgent):
    def run(self, image_paths: list[str | Path]) -> ResumeData:
        self._log_start()
        data = chat_with_json_retry(
            self.vision,
            RESUME_PARSE_VISION_SYSTEM,
            RESUME_PARSE_VISION_USER,
            is_vision=True,
            image_paths=image_paths,
        )
        data.setdefault("raw_text", f"[从 {len(image_paths)} 页 PDF 图片中识别]")
        result = ResumeData(**filter_model_fields(data, ResumeData))
        self._log_done()
        return result


class TextResumeParserAgent(BaseAgent):
    def run(self, raw_text: str) -> ResumeData:
        self._log_start()
        data = chat_with_json_retry(
            self.llm,
            RESUME_PARSE_TEXT_SYSTEM,
            RESUME_PARSE_TEXT_USER.format(raw_text=raw_text),
        )
        data.setdefault("raw_text", raw_text)
        result = ResumeData(**filter_model_fields(data, ResumeData))
        self._log_done()
        return result
