from __future__ import annotations
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class EvidenceSpan(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(ge=0)


class JDParseResult(BaseModel):
    must_have_skills: List[str]
    preferred_skills: List[str]
    keywords: List[str]
    experience_requirements: dict
    education_requirements: dict
    role_summary: str
    responsibilities: List[str]
    benefits: List[str]
    tech_stack: List[str]
    evidence_spans: List[EvidenceSpan] = []

    @field_validator('must_have_skills','preferred_skills','keywords','responsibilities','benefits','tech_stack', mode='before')
    @classmethod
    def ensure_list(cls, v):
        if v is None:
            return []
        return v

