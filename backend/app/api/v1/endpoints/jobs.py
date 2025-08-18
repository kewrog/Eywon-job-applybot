from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.models.job import JobClean, ParsedJob, JobFit, SavedSearch
from app.schemas.job import JobResponse, JobFitResponse
from app.services.job_pipeline import process_search_pipeline, process_user_pipeline, get_recent_jobs, get_jobs_by_search
from app.services.email_discovery import find_emails_for_job
from app.services.fit_scoring import FitScorer
from app.models.billing import Subscription, Plan

router = APIRouter()

@router.get("/", response_model=List[JobResponse])
def get_jobs(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search_id: int = Query(None),
) -> Any:
    """Get jobs for the current user."""
    if search_id:
        # Get jobs for a specific search
        jobs = get_jobs_by_search(db, search_id)
    else:
        # Get recent jobs
        jobs = get_recent_jobs(db, current_user.id, limit=limit + skip)
        jobs = jobs[skip:skip + limit]
    
    return jobs

@router.post("/scan-url")
def scan_url(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    url: str,
    title: str = "Unknown",
    company: str = "Unknown",
    location: str | None = None,
    description: str | None = None,
):
    from app.models.job import JobRaw
    raw = JobRaw(
        source="manual",
        source_url=url,
        title=title,
        company=company,
        location=location,
        description=description or "",
    )
    db.add(raw)
    db.commit()
    db.refresh(raw)
    return {"job_raw_id": raw.id}

@router.post("/fetch")
async def fetch_jobs(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    search_id: int = Query(None),
    background_tasks: BackgroundTasks,
) -> Any:
    """Fetch new jobs for the user."""
    # Enforce plan daily fetch limit (jobs_per_day)
    try:
        sub = (
            db.query(Subscription)
            .filter(Subscription.user_id == current_user.id, Subscription.status == "active")
            .order_by(Subscription.id.desc())
            .first()
        )
        limit = None
        if sub:
            plan = db.query(Plan).filter(Plan.id == sub.plan_id).first()
            import json as _json
            feats = _json.loads(plan.features_json or "{}") if plan else {}
            limit = feats.get("jobs_per_day")
        if limit:
            from app.models.telemetry import Event
            from datetime import datetime, timezone
            start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
            from sqlalchemy import func as _f
            count = (
                db.query(_f.count(Event.id))
                .filter(Event.user_id == current_user.id, Event.event_type == "job_fetch_started", Event.created_at >= start)
                .scalar()
            )
            if count is not None and count >= int(limit):
                raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Daily job fetch limit reached for your plan")
        # Log fetch start event
        try:
            from app.services.telemetry import log_event
            log_event(db, current_user.id, "job_fetch_started", "job_fetcher", event_data={"search_id": search_id})
        except Exception:
            pass
    except HTTPException:
        raise
    except Exception:
        pass
    if search_id:
        # Fetch jobs for a specific search
        search = db.query(SavedSearch).filter(
            SavedSearch.id == search_id,
            SavedSearch.user_id == current_user.id
        ).first()
        
        if not search:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Search not found"
            )
        
        # Run in background
        background_tasks.add_task(process_search_pipeline, db, search)
        
        return {
            "message": "Job fetching started for search",
            "search_id": search_id
        }
    else:
        # Fetch jobs for all user searches
        background_tasks.add_task(process_user_pipeline, db, current_user.id)
        
        return {
            "message": "Job fetching started for all searches",
            "user_id": current_user.id
        }

@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: int,
) -> Any:
    """Get a specific job by ID."""
    job = db.query(JobClean).filter(JobClean.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    return job


@router.get("/{job_id}/emails")
def discover_emails(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: int,
) -> Any:
    """Return a list of discovered emails for this job with source and confidence."""
    job = db.query(JobClean).filter(JobClean.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    results = find_emails_for_job(db, job_id)
    return results

@router.get("/{job_id}/fit", response_model=JobFitResponse)
def get_job_fit(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: int,
) -> Any:
    """Get job fit score for current user."""
    # Get the job
    job = db.query(JobClean).filter(JobClean.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Get user's profile
    profile = current_user.profile
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User profile not found. Please create a profile first."
        )
    
    # Get parsed job
    parsed_job = db.query(ParsedJob).filter(ParsedJob.job_clean_id == job_id).first()
    if not parsed_job:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job not yet parsed. Please wait for parsing to complete."
        )
    
    # Get existing fit score or calculate new one
    job_fit = db.query(JobFit).filter(
        JobFit.parsed_job_id == parsed_job.id,
        JobFit.profile_id == profile.id
    ).first()
    
    if not job_fit:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job fit not yet calculated. Please calculate fit first."
        )
    
    return job_fit

@router.post("/{job_id}/fit", response_model=JobFitResponse)
async def calculate_job_fit(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: int,
) -> Any:
    """Calculate job fit score for current user."""
    job = db.query(JobClean).filter(JobClean.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    profile = current_user.profile
    if not profile:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User profile not found")

    parsed_job = db.query(ParsedJob).filter(ParsedJob.job_clean_id == job_id).first()
    if not parsed_job:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Job not parsed")

    # Build minimal profile dict for scoring
    profile_dict = {
        "summary": profile.summary or "",
        "skills": [s.skill_name for s in getattr(profile, "skills", [])],
    }

    # Build minimal parsed job dict
    import json
    parsed_dict = {
        "must_have_skills": json.loads(parsed_job.must_have_skills or "[]"),
        "preferred_skills": json.loads(parsed_job.preferred_skills or "[]"),
        "role_summary": parsed_job.role_summary or "",
    }

    scorer = FitScorer()
    scores = await scorer.score(parsed_dict, profile_dict)

    job_fit = db.query(JobFit).filter(
        JobFit.parsed_job_id == parsed_job.id,
        JobFit.profile_id == profile.id
    ).first()

    if not job_fit:
        job_fit = JobFit(
            parsed_job_id=parsed_job.id,
            profile_id=profile.id,
        )
        db.add(job_fit)

    job_fit.overall_fit_score = scores["overall_fit_score"]
    job_fit.skills_match_score = scores["skills_match_score"]
    job_fit.experience_match_score = scores["experience_match_score"]
    job_fit.location_match_score = scores["location_match_score"]
    job_fit.salary_match_score = scores["salary_match_score"]
    job_fit.matching_skills = scores["matching_skills"]
    job_fit.missing_skills = scores["missing_skills"]
    job_fit.recommendations = scores["recommendations"]

    db.commit()
    db.refresh(job_fit)
    return job_fit

@router.get("/stats/summary")
def get_job_stats(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Get job statistics for the current user."""
    # Get total jobs
    total_jobs = db.query(JobClean).count()
    
    # Get jobs by source
    jobs_by_source = db.query(JobClean).with_entities(
        JobClean.source,
        func.count(JobClean.id).label('count')
    ).group_by(JobClean.source).all()
    
    # Get recent jobs (last 7 days)
    from datetime import datetime, timedelta, timezone
    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    recent_jobs = db.query(JobClean).filter(
        JobClean.created_at >= week_ago
    ).count()
    
    return {
        "total_jobs": total_jobs,
        "recent_jobs": recent_jobs,
        "jobs_by_source": [
            {"source": source, "count": count} 
            for source, count in jobs_by_source
        ]
    }
