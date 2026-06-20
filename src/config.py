from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SAMPLE_DIR = DATA_DIR / "sample"
OUTPUT_DIR = DATA_DIR / "outputs"

class LLMConfig(BaseModel):
    provider: str = "deepseek"
    model: str = "deepseek-v4-pro"
    base_url: str = "https://api.deepseek.com"
    api_key: str = Field(default_factory=lambda: os.environ.get("DEEPSEEK_API_KEY", ""))
    temperature: float = 0.3
    max_tokens: int = 4096

    def validate_key(self) -> None:
        if not self.api_key:
            raise ValueError("DeepSeek API Key 未设置。")


class VisionConfig(BaseModel):
    provider: str = "moonshot"
    model: str = "kimi-k2.6"
    base_url: str = "https://api.moonshot.cn/v1"
    api_key: str = Field(default_factory=lambda: os.environ.get("KIMI_API_KEY", ""))
    temperature: float = 0.2
    max_tokens: int = 4096

    def validate_key(self) -> None:
        if not self.api_key:
            raise ValueError("Kimi API Key 未设置。")


class AgentModelConfig(BaseModel):
    resume_parser_vision: VisionConfig = Field(default_factory=VisionConfig)
    resume_parser_text: LLMConfig = Field(default_factory=LLMConfig)
    skill_extractor: LLMConfig = Field(default_factory=LLMConfig)
    job_matcher: LLMConfig = Field(default_factory=LLMConfig)
    question_generator: LLMConfig = Field(default_factory=LLMConfig)
    scorer: LLMConfig = Field(default_factory=LLMConfig)
    reporter: LLMConfig = Field(default_factory=LLMConfig)


class AppConfig(BaseModel):
    models: AgentModelConfig = Field(default_factory=AgentModelConfig)
    log_level: str = "INFO"
    max_candidates_per_batch: int = 10
    report_format: str = "html"
    pdf_dpi: int = 200
    max_pages_per_resume: int = 5
