from __future__ import annotations

import json

from src.agents.base import BaseAgent
from src.llm.prompts import COMBINED_ANALYSIS_SYSTEM, COMBINED_ANALYSIS_USER
from src.models.match import MatchResult
from src.models.resume import ResumeData
from src.models.score import ScoreResult
from src.models.skill import SkillProfile
from src.utils.json_utils import chat_with_json_retry, filter_model_fields


class CombinedAnalysisAgent(BaseAgent):
    def run(
        self,
        resume: ResumeData,
        job_title: str,
        job_description: str,
        salary_min_k: int = 0,
        salary_max_k: int = 0,
    ) -> tuple[SkillProfile, MatchResult, ScoreResult]:
        self._log_start()
        data = chat_with_json_retry(
            self.llm,
            COMBINED_ANALYSIS_SYSTEM,
            COMBINED_ANALYSIS_USER.format(
                job_title=job_title,
                job_description=job_description,
                salary_min_k=salary_min_k,
                salary_max_k=salary_max_k,
                resume_json=json.dumps(resume.model_dump(), ensure_ascii=False),
            ),
        )
        skill_profile = SkillProfile(
            **filter_model_fields(data.get("skill_profile") or {}, SkillProfile)
        )
        match_result = MatchResult(**filter_model_fields(data.get("match_result") or {}, MatchResult))
        score_result = ScoreResult(**filter_model_fields(data.get("score_result") or {}, ScoreResult))
        self._log_done()
        return skill_profile, match_result, score_result
