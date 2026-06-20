from __future__ import annotations

from src.models.report import CandidateReport


def rank_candidates(candidates: list[CandidateReport]) -> list[CandidateReport]:
    sorted_candidates = sorted(
        candidates,
        key=lambda c: (c.score_result.weighted_total, c.match_result.skill_match_rate),
        reverse=True,
    )
    for index, candidate in enumerate(sorted_candidates, start=1):
        candidate.rank = index
    return sorted_candidates
