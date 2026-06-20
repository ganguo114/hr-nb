from __future__ import annotations

from src.agents.base import BaseAgent
from src.llm.prompts import QUESTION_SYSTEM, QUESTION_USER
from src.models.interview import InterviewQuestions
from src.models.match import MatchResult
from src.models.skill import SkillProfile
from src.utils.json_utils import chat_with_json_retry, filter_model_fields


class QuestionGeneratorAgent(BaseAgent):
    def run(
        self,
        skill_profile: SkillProfile,
        match_result: MatchResult,
        years_of_experience: float,
    ) -> InterviewQuestions:
        self._log_start()
        data = chat_with_json_retry(
            self.llm,
            QUESTION_SYSTEM,
            QUESTION_USER.format(
                matched_skills=match_result.matched_skills or skill_profile.primary_stack,
                missing_skills=match_result.missing_skills,
                overall_score=match_result.overall_score,
                weaknesses=match_result.weaknesses,
                years=years_of_experience,
            ),
        )
        result = InterviewQuestions(**filter_model_fields(data, InterviewQuestions))
        self._log_done()
        return result
