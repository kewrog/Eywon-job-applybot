from __future__ import annotations
import json
from typing import Dict, Any
from datetime import datetime

from sqlalchemy.orm import Session

from app.ai.tailor import TailorGenerator
from app.core.storage import artifacts_dir, write_text_file
from app.models.application import Application, Artifact
from app.models.job import ParsedJob, JobClean
from app.models.user import Profile


class TailoringService:
    def __init__(self, db: Session):
        self.db = db
        self.generator = TailorGenerator()

    async def tailor_for_job(self, user_id: int, job_id: int, profile: Profile) -> Dict[str, Any]:
        job = self.db.query(JobClean).filter(JobClean.id == job_id).first()
        if not job:
            raise ValueError("Job not found")
        parsed = self.db.query(ParsedJob).filter(ParsedJob.job_clean_id == job_id).first()
        if not parsed:
            raise ValueError("Parsed job not found")

        # Create application shell
        app = Application(
            user_id=user_id,
            job_clean_id=job_id,
            status="sourced",
        )
        self.db.add(app)
        self.db.commit()
        self.db.refresh(app)

        # Build dicts
        parsed_dict = {
            "must_have_skills": json.loads(parsed.must_have_skills or "[]"),
            "preferred_skills": json.loads(parsed.preferred_skills or "[]"),
            "role_summary": parsed.role_summary or "",
            "responsibilities": json.loads(parsed.responsibilities or "[]"),
            "tech_stack": json.loads(parsed.tech_stack or "[]"),
        }
        profile_dict = {
            "first_name": getattr(profile, "first_name", None) or "",
            "last_name": getattr(profile, "last_name", None) or "",
            "preferred_locations": json.loads(getattr(profile, "preferred_locations", "[]") or "[]")
                if isinstance(getattr(profile, "preferred_locations", None), str)
                else (getattr(profile, "preferred_locations", None) or []),
            "summary": profile.summary or "",
            "skills": [getattr(s, "name", None) or getattr(s, "skill_name", "") for s in getattr(profile, "skills", [])],
            "projects": [getattr(p, "title", None) or getattr(p, "project_name", "") for p in getattr(profile, "projects", [])],
        }

        # Generate tailored artifacts
        resume_text = await self.generator.generate_resume_bullets(profile_dict, parsed_dict)
        cover_text = await self.generator.generate_cover_letter(profile_dict, parsed_dict)
        ats_text = await self.generator.generate_ats_text(resume_text, cover_text)
        answers = await self.generator.generate_answers(profile_dict, parsed_dict)

        # Store artifacts
        outdir = artifacts_dir(user_id, app.id)
        resume_path = write_text_file(outdir / "tailored_resume_bullets.txt", resume_text)
        cover_path = write_text_file(outdir / "tailored_cover_letter.txt", cover_text)
        ats_path = write_text_file(outdir / "ats_text.txt", ats_text)
        answers_path = write_text_file(outdir / "answers.json", json.dumps(answers))

        # Record artifacts
        resume_art = Artifact(
            application_id=app.id,
            artifact_type="resume_bullets",
            file_path=resume_path,
        )
        cover_art = Artifact(
            application_id=app.id,
            artifact_type="cover_letter",
            file_path=cover_path,
        )
        ats_art = Artifact(
            application_id=app.id,
            artifact_type="ats_text",
            file_path=ats_path,
            mime_type="text/plain",
        )
        answers_art = Artifact(
            application_id=app.id,
            artifact_type="answers",
            file_path=answers_path,
            mime_type="application/json",
        )
        self.db.add(resume_art)
        self.db.add(cover_art)
        self.db.add(ats_art)
        self.db.add(answers_art)

        # Update application with references
        app.tailored_resume_path = resume_path
        app.tailored_cover_letter_path = cover_path
        self.db.commit()
        self.db.refresh(app)

        return {
            "application_id": app.id,
            "resume_bullets_path": resume_path,
            "cover_letter_path": cover_path,
            "ats_text_path": ats_path,
            "answers_path": answers_path,
        }

