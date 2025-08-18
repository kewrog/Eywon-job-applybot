from __future__ import annotations
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import json

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.models.job import JobClean, ParsedJob
from app.ai.jd_parser import JDParser
from app.schemas.jd import JDParseResult

router = APIRouter()


@router.post("/parse")
async def parse_jd(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: int,
    jd_text: str | None = None,
) -> Any:
    """Parse a job description using LLM and persist to parsed_jobs.
    If jd_text is not provided, loads from the job's description.
    """
    job = db.query(JobClean).filter(JobClean.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    text = jd_text or job.description
    if not text:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No JD text available")

    parser = JDParser()
    # retry up to 2x on invalid JSON
    last_err: Exception | None = None
    for _ in range(2):
        try:
            data = await parser.parse(text)
            JDParseResult(**data)  # validate
            break
        except Exception as e:
            last_err = e
            continue
    else:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"JD parse invalid: {last_err}")

    parsed = db.query(ParsedJob).filter(ParsedJob.job_clean_id == job_id).first()
    if not parsed:
        parsed = ParsedJob(job_clean_id=job_id)
        db.add(parsed)

    parsed.must_have_skills = json.dumps(data.get("must_have_skills", []))
    parsed.preferred_skills = json.dumps(data.get("preferred_skills", []))
    parsed.keywords = json.dumps(data.get("keywords", []))
    parsed.experience_requirements = json.dumps(data.get("experience_requirements", {}))
    parsed.education_requirements = json.dumps(data.get("education_requirements", {}))
    parsed.role_summary = data.get("role_summary", "")
    parsed.responsibilities = json.dumps(data.get("responsibilities", []))
    parsed.benefits = json.dumps(data.get("benefits", []))
    parsed.tech_stack = json.dumps(data.get("tech_stack", []))
    parsed.parsing_model = "openai:"

    db.commit()
    db.refresh(parsed)
    return {"parsed_job_id": parsed.id}
