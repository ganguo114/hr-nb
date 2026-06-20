from __future__ import annotations

from src.models.score import ScoreResult


def format_salary(score: ScoreResult) -> str:
    if score.salary_status != "jd_range_based":
        return "需补充薪资范围"
    if score.suggested_salary_range == (0, 0):
        return "需补充薪资范围"
    return f"{score.suggested_salary_range[0]}K-{score.suggested_salary_range[1]}K/月"
