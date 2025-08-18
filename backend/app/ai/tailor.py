from __future__ import annotations
from typing import Dict, Any, List

from app.ai.router import ModelRouter

RESUME_PROMPT = """
Given this profile and parsed job, generate tailored resume bullet points (5-8 bullets) aligned to must-have skills. Output plain text, bullets prefixed with '- '.
PROFILE:
{profile}
JOB:
{job}
"""

COVER_LETTER_PROMPT = """
Write a concise (200-300 words) cover letter tailored to this job, referencing evidence from the profile. Output plain text.
PROFILE:
{profile}
JOB:
{job}
"""


class TailorGenerator:
    def __init__(self):
        self.router = ModelRouter()

    async def generate_resume_bullets(self, profile: Dict[str, Any], parsed_job: Dict[str, Any]) -> str:
        prompt = RESUME_PROMPT.format(profile=profile, job=parsed_job)
        return await self.router.generate(prompt, max_tokens=600)

    async def generate_cover_letter(self, profile: Dict[str, Any], parsed_job: Dict[str, Any]) -> str:
        prompt = COVER_LETTER_PROMPT.format(profile=profile, job=parsed_job)
        return await self.router.generate(prompt, max_tokens=700)

    async def generate_ats_text(self, resume_bullets: str, cover_letter: str) -> str:
        # Simple ATS text by combining bullets and CL, stripping extra whitespace
        lines: List[str] = []
        for part in (resume_bullets, cover_letter):
            for line in part.splitlines():
                line = line.strip()
                if line:
                    lines.append(line)
        return "\n".join(lines)

    async def generate_answers(self, profile: Dict[str, Any], parsed_job: Dict[str, Any]) -> Dict[str, Any]:
        # Minimal deterministic answers.json for forms
        return {
            "full_name": f"{profile.get('first_name','').strip()} {profile.get('last_name','').strip()}".strip() or None,
            "email": None,
            "location": (profile.get('preferred_locations') or [None])[0] if isinstance(profile.get('preferred_locations'), list) else None,
            "skills": profile.get('skills', []),
            "must_have_skills": parsed_job.get('must_have_skills', []),
            "preferred_skills": parsed_job.get('preferred_skills', []),
        }

