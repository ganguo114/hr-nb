from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel, Field, field_validator

from src.utils.coerce import coerce_str_list, coerce_text


def coerce_optional_int(value: Any) -> int | None:
    if value in (None, ""):
        return None
    if isinstance(value, int):
        return value
    match = re.search(r"\d{4}", str(value))
    return int(match.group(0)) if match else None


def coerce_optional_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if re.search(r"less than|不足|不到|少于", text, flags=re.IGNORECASE):
        return 0.5
    fraction = re.search(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", text)
    if fraction:
        return float(fraction.group(1))
    match = re.search(r"\d+(?:\.\d+)?", text)
    return float(match.group(0)) if match else None


class Education(BaseModel):
    school: str = "未知院校"
    degree: str = "未知"
    major: str = "未知"
    start_year: int | None = None
    end_year: int | None = None
    gpa: float | None = None

    @field_validator("school", "degree", "major", mode="before")
    @classmethod
    def coerce_text_fields(cls, value):
        return coerce_text(value)

    @field_validator("start_year", "end_year", mode="before")
    @classmethod
    def coerce_year_fields(cls, value):
        return coerce_optional_int(value)

    @field_validator("gpa", mode="before")
    @classmethod
    def coerce_gpa(cls, value):
        return coerce_optional_float(value)


class WorkExperience(BaseModel):
    company: str = "未知公司"
    title: str = "未知职位"
    start_date: str = ""
    end_date: str | None = None
    responsibilities: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)

    @field_validator("company", "title", "start_date", "end_date", mode="before")
    @classmethod
    def coerce_text_fields(cls, value):
        return coerce_text(value)

    @field_validator("responsibilities", "achievements", mode="before")
    @classmethod
    def coerce_list_fields(cls, value):
        return coerce_str_list(value)


class ResumeData(BaseModel):
    raw_text: str = ""
    name: str = "未知候选人"
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    years_of_experience: float = 0.0
    education: list[Education] = Field(default_factory=list)
    work_experience: list[WorkExperience] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    summary: str = ""

    @field_validator("name", "email", "phone", "location", "raw_text", "summary", mode="before")
    @classmethod
    def coerce_text_fields(cls, value):
        return coerce_text(value)

    @field_validator("years_of_experience", mode="before")
    @classmethod
    def coerce_years_of_experience(cls, value):
        parsed = coerce_optional_float(value)
        return parsed if parsed is not None else 0.0

    @field_validator("certifications", "languages", mode="before")
    @classmethod
    def coerce_list_fields(cls, value):
        return coerce_str_list(value)
