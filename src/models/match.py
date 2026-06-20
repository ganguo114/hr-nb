from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from src.utils.coerce import coerce_str_list, coerce_text


class MatchResult(BaseModel):
    overall_score: float = Field(default=0.0, ge=0, le=100)
    skill_match_rate: float = Field(default=0.0, ge=0, le=100)
    experience_match: str = "未评估"
    education_match: str = "未评估"
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    analysis: str = ""

    @field_validator("experience_match", "education_match", "analysis", mode="before")
    @classmethod
    def coerce_text_fields(cls, value):
        return coerce_text(value)

    @field_validator("strengths", "weaknesses", "matched_skills", "missing_skills", mode="before")
    @classmethod
    def coerce_list_fields(cls, value):
        return coerce_str_list(value)
