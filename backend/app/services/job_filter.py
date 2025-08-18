"""
Job Filter Service

Filters fetched JobRaw records according to a user's SavedSearch criteria.
For now, implements a conservative pass-through with a few lightweight checks
so the pipeline can run end-to-end even when sites provide sparse data.
"""
from __future__ import annotations
from typing import List

from sqlalchemy.orm import Session

from app.models.job import JobRaw, SavedSearch


class JobFilter:
    """Simple job filtering based on SavedSearch fields.

    NOTE: This is intentionally minimal for Phase 2. It can be expanded with
    richer logic (salary parsing, geo radius, visa constraints, etc.).
    """

    def __init__(self, db: Session):
        self.db = db

    def filter_jobs(self, jobs: List[JobRaw], search: SavedSearch) -> List[JobRaw]:
        out: List[JobRaw] = []

        # Normalize criteria
        loc = (search.location or "").strip().lower()
        job_type = (search.job_type or "").strip().lower()
        remote_pref = (search.remote_preference or "").strip().lower()

        for j in jobs:
            if loc and (j.location or "").strip().lower() and loc not in (j.location or "").strip().lower():
                # If a location is specified and the job has a location that doesn't contain it, skip
                continue

            if job_type and (j.job_type or "").strip().lower() not in (job_type, ""):
                # If a specific job_type is required and present on the job but mismatched, skip
                continue

            if remote_pref and remote_pref in {"remote_only", "remote"}:
                # If remote is explicitly preferred, require some remote indicator if present
                ropt = (j.remote_option or "").lower()
                if ropt and ("remote" not in ropt):
                    continue

            out.append(j)

        return out


def filter_jobs_for_search(db: Session, jobs: List[JobRaw], search: SavedSearch) -> List[JobRaw]:
    return JobFilter(db).filter_jobs(jobs, search)
