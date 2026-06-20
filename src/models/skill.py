from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from src.models.resume import coerce_optional_float
from src.utils.coerce import coerce_str_list, coerce_text


class Skill(BaseModel):
    name: str = ""
    category: str = ""
    proficiency: str = "入门"
    years: float | None = None
    evidence: str = ""

    @field_validator("name", "category", "proficiency", "evidence", mode="before")
    @classmethod
    def coerce_text_fields(cls, value):
        return coerce_text(value)

    @field_validator("years", mode="before")
    @classmethod
    def coerce_years(cls, value):
        return coerce_optional_float(value)


class SkillProfile(BaseModel):
    skills: list[Skill] = Field(default_factory=list)
    primary_stack: list[str] = Field(default_factory=list)
    skill_gaps: list[str] = Field(default_factory=list)

    @field_validator("skills", mode="before")
    @classmethod
    def coerce_skills(cls, value):
        if value is None:
            return []
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            return [{"name": item} for item in coerce_str_list(value)]
        return []

    @field_validator("primary_stack", "skill_gaps", mode="before")
    @classmethod
    def coerce_list_fields(cls, value):
        return coerce_str_list(value)
