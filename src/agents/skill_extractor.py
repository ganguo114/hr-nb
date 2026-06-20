from __future__ import annotations

import json

from src.agents.base import BaseAgent
from src.llm.prompts import SKILL_EXTRACT_SYSTEM, SKILL_EXTRACT_USER
from src.models.resume import ResumeData
from src.models.skill import SkillProfile
from src.utils.json_utils import chat_with_json_retry, filter_model_fields


class SkillExtractorAgent(BaseAgent):
    def run(self, resume: ResumeData) -> SkillProfile:
        self._log_start()
        work_exp = json.dumps([w.model_dump() for w in resume.work_experience], ensure_ascii=False)
        data = chat_with_json_retry(
            self.llm,
            SKILL_EXTRACT_SYSTEM,
            SKILL_EXTRACT_USER.format(
                name=resume.name,
                years_of_experience=resume.years_of_experience,
                work_experience=work_exp,
                certifications=resume.certifications,
                summary=resume.summary,
            ),
        )
        result = SkillProfile(**filter_model_fields(data, SkillProfile))
        self._log_done()
        return result
