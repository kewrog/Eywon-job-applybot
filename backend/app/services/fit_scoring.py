from __future__ import annotations
import json
from typing import Dict, Any, List, Tuple

from app.ai.router import ModelRouter


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    return len(a & b) / max(1, len(a | b))


class FitScorer:
    def __init__(self):
        self.router = ModelRouter()

    async def score(self, parsed_job: Dict[str, Any], profile: Dict[str, Any]) -> Dict[str, Any]:
        job_skills = set([s.lower() for s in parsed_job.get("must_have_skills", [])])
        pref_skills = set([s.lower() for s in parsed_job.get("preferred_skills", [])])
        profile_skills = set([s.lower() for s in profile.get("skills", [])])

        skills_overlap = _jaccard(job_skills, profile_skills)
        pref_overlap = _jaccard(pref_skills, profile_skills)

        # Simple embedding similarity between role summary and profile summary
        job_summary = parsed_job.get("role_summary", "")
        prof_summary = profile.get("summary", "")
        v1 = await self.router.embed(job_summary)
        v2 = await self.router.embed(prof_summary)
        emb_sim = _cosine(v1, v2)

        # Weighted blend
        skills_match = round(100 * (0.7 * skills_overlap + 0.3 * pref_overlap), 2)
        experience_match = 50.0  # placeholder until Phase 3 details
        location_match = 50.0
        salary_match = 50.0
        overall = round(0.5 * skills_match + 0.2 * experience_match + 0.15 * location_match + 0.15 * salary_match, 2)

        matching_skills = sorted(list(job_skills & profile_skills))
        missing_skills = sorted(list(job_skills - profile_skills))

        return {
            "overall_fit_score": overall,
            "skills_match_score": round(skills_match, 2),
            "experience_match_score": round(experience_match, 2),
            "location_match_score": round(location_match, 2),
            "salary_match_score": round(salary_match, 2),
            "matching_skills": json.dumps(matching_skills),
            "missing_skills": json.dumps(missing_skills),
            "recommendations": json.dumps(_recommendations(missing_skills)),
        }


def _cosine(a: List[float], b: List[float]) -> float:
    import math
    dot = sum(x*y for x, y in zip(a, b))
    n1 = math.sqrt(sum(x*x for x in a))
    n2 = math.sqrt(sum(y*y for y in b))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


def _recommendations(missing: List[str]) -> List[str]:
    if not missing:
        return ["Great match. Apply now."]
    return [f"Brush up on: {', '.join(missing[:5])}"]
