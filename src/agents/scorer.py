from __future__ import annotations

import json

from src.agents.base import BaseAgent
from src.llm.prompts import SCORE_SYSTEM, SCORE_USER
from src.models.match import MatchResult
from src.models.resume import ResumeData
from src.models.score import ScoreResult
from src.utils.json_utils import chat_with_json_retry, filter_model_fields


class ScorerAgent(BaseAgent):
    def run(
        self,
        resume: ResumeData,
        match_result: MatchResult,
        job_title: str,
        job_description: str,
    ) -> ScoreResult:
        self._log_start()
        data = chat_with_json_retry(
            self.llm,
            SCORE_SYSTEM,
            SCORE_USER.format(
                job_title=job_title,
                job_description=job_description,
                name=resume.name,
                years=resume.years_of_experience,
                education=json.dumps([e.model_dump() for e in resume.education], ensure_ascii=False),
                overall_score=match_result.overall_score,
                strengths=match_result.strengths,
                weaknesses=match_result.weaknesses,
                skill_match_rate=match_result.skill_match_rate,
            ),
        )
        result = ScoreResult(**filter_model_fields(data, ScoreResult))
        self._log_done()
        return result
