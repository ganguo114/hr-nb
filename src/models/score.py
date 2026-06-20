from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator

from src.utils.coerce import coerce_str_list, coerce_text


class DimensionScore(BaseModel):
    name: str = ""
    score: float = Field(default=0.0, ge=0, le=100)
    weight: float = Field(default=0.0, ge=0, le=1)
    comment: str = ""

    @field_validator("name", "comment", mode="before")
    @classmethod
    def coerce_text_fields(cls, value):
        return coerce_text(value)


class ScoreResult(BaseModel):
    dimensions: list[DimensionScore] = Field(default_factory=list)
    weighted_total: float = Field(default=0.0, ge=0, le=100)
    suggested_salary_range: tuple[int, int] = (0, 0)
    salary_status: str = "missing_jd_range"
    salary_rationale: str = ""
    pros: list[str] = Field(default_factory=list)
    cons: list[str] = Field(default_factory=list)
    hire_recommendation: str = "待定"

    @field_validator("suggested_salary_range", mode="before")
    @classmethod
    def normalize_salary_range(cls, value: Any) -> tuple[int, int]:
        if value is None:
            return (0, 0)
        if isinstance(value, str):
            import re

            nums = [int(float(item)) for item in re.findall(r"\d+(?:\.\d+)?", value)]
            value = nums[:2] if nums else [0, 0]
        if isinstance(value, (list, tuple)):
            nums = list(value)
        else:
            nums = [value, value]
        if len(nums) == 1:
            nums = [nums[0], nums[0]]
        low = int(float(nums[0] or 0))
        high = int(float(nums[1] or 0))
        if low > high:
            low, high = high, low
        # Some models return yuan/month for a JD written as 20K-30K/month.
        if low >= 1000 and high >= 1000:
            low = round(low / 1000)
            high = round(high / 1000)
        return (low, high)

    @field_validator("pros", "cons", mode="before")
    @classmethod
    def coerce_list_fields(cls, value):
        return coerce_str_list(value)

    @field_validator("salary_status", "salary_rationale", "hire_recommendation", mode="before")
    @classmethod
    def coerce_text_fields(cls, value):
        return coerce_text(value)
