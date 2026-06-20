from __future__ import annotations

import json

from src.agents.base import BaseAgent
from src.llm.prompts import MATCH_SYSTEM, MATCH_USER
from src.models.match import MatchResult
from src.models.resume import ResumeData
from src.models.skill import SkillProfile
from src.utils.json_utils import chat_with_json_retry, filter_model_fields


class JobMatcherAgent(BaseAgent):
    def run(
        self, resume: ResumeData, skill_profile: SkillProfile, job_description: str
    ) -> MatchResult:
        self._log_start()
        data = chat_with_json_retry(
            self.llm,
            MATCH_SYSTEM,
            MATCH_USER.format(
                job_description=job_description,
                skills=json.dumps([s.model_dump() for s in skill_profile.skills], ensure_ascii=False),
                years=resume.years_of_experience,
                education=json.dumps([e.model_dump() for e in resume.education], ensure_ascii=False),
                work_experience=json.dumps(
                    [w.model_dump() for w in resume.work_experience], ensure_ascii=False
                ),
                summary=resume.summary,
                certifications=resume.certifications,
                languages=resume.languages,
            ),
        )
        result = MatchResult(**filter_model_fields(data, MatchResult))
        self._log_done()
        return result
