from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from src.utils.coerce import coerce_str_list


class InterviewQuestion(BaseModel):
    category: str = ""
    difficulty: str = "中等"
    question: str = ""
    expected_answer_points: list[str] = Field(default_factory=list)
    purpose: str = ""

    @field_validator("expected_answer_points", mode="before")
    @classmethod
    def coerce_expected_answer_points(cls, value):
        return coerce_str_list(value)


class InterviewQuestions(BaseModel):
    questions: list[InterviewQuestion] = Field(default_factory=list)
    focus_areas: list[str] = Field(default_factory=list)
    interview_duration_min: int = 30

    @field_validator("focus_areas", mode="before")
    @classmethod
    def coerce_focus_areas(cls, value):
        return coerce_str_list(value)
