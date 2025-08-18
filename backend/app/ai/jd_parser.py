from __future__ import annotations
import json
from typing import Dict, Any

from app.ai.router import ModelRouter

JD_PROMPT = """
You are an expert job description parser. Extract the following as strict JSON with these keys:
{
  "must_have_skills": string[],
  "preferred_skills": string[],
  "keywords": string[],
  "experience_requirements": {"years": number | null, "details": string},
  "education_requirements": {"level": string | null, "fields": string[]},
  "role_summary": string,
  "responsibilities": string[],
  "benefits": string[],
  "tech_stack": string[]
}
Only output JSON. If uncertain, best-effort extraction.
Text:
"""


class JDParser:
    def __init__(self):
        self.router = ModelRouter()

    async def parse(self, jd_text: str) -> Dict[str, Any]:
        prompt = JD_PROMPT + jd_text
        resp = await self.router.generate(prompt, max_tokens=800)
        # Be robust to extra text around JSON
        json_text = _extract_json(resp)
        data = json.loads(json_text)
        # Normalize minimal fields
        data.setdefault("must_have_skills", [])
        data.setdefault("preferred_skills", [])
        data.setdefault("keywords", [])
        data.setdefault("experience_requirements", {"years": None, "details": ""})
        data.setdefault("education_requirements", {"level": None, "fields": []})
        data.setdefault("role_summary", "")
        data.setdefault("responsibilities", [])
        data.setdefault("benefits", [])
        data.setdefault("tech_stack", [])
        return data


def _extract_json(text: str) -> str:
    import re
    m = re.search(r"\{[\s\S]*\}\s*$", text)
    if m:
        return m.group(0)
    return text
