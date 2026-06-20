from __future__ import annotations

from pydantic import BaseModel, Field

from src.models.interview import InterviewQuestions
from src.models.match import MatchResult
from src.models.resume import ResumeData
from src.models.score import ScoreResult
from src.models.skill import SkillProfile


class CandidateReport(BaseModel):
    rank: int = 0
    status: str = "success"
    error_message: str = ""
    resume_data: ResumeData = Field(default_factory=ResumeData)
    skill_profile: SkillProfile = Field(default_factory=SkillProfile)
    match_result: MatchResult = Field(default_factory=MatchResult)
    interview_questions: InterviewQuestions = Field(default_factory=InterviewQuestions)
    score_result: ScoreResult = Field(default_factory=ScoreResult)


class AnalysisReport(BaseModel):
    job_title: str = ""
    job_description: str = ""
    generated_at: str = ""
    candidates: list[CandidateReport] = Field(default_factory=list)
    summary: str = ""
