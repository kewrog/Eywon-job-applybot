from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.models.application import Application, Artifact
from app.schemas.application import ApplicationResponse, ApplicationCreate
from app.services.tailoring import TailoringService
from app.services.email_sender import EmailSender
from app.models.billing import Subscription, Plan
from sqlalchemy import func
from app.core.config import settings

router = APIRouter()

@router.get("/", response_model=List[ApplicationResponse])
def get_applications(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None),
) -> Any:
    """Get list of applications for current user."""
    q = db.query(Application).filter(Application.user_id == current_user.id)
    if status:
        q = q.filter(Application.status == status)
    apps = q.order_by(Application.created_at.desc()).offset(skip).limit(limit).all()
    return apps

@router.post("/", response_model=ApplicationResponse)
def create_application(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    application_in: ApplicationCreate,
) -> Any:
    """Create a new application for the current user."""
    # Verify the job exists (optional soft check to keep loose coupling)
    from app.models.job import JobClean
    job = db.query(JobClean).filter(JobClean.id == application_in.job_clean_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    app = Application(
        user_id=current_user.id,
        job_clean_id=application_in.job_clean_id,
        application_url=application_in.application_url,
        status="sourced",
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return app

@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    application_id: int,
) -> Any:
    app = db.query(Application).filter(
        Application.id == application_id,
        Application.user_id == current_user.id
    ).first()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return app

@router.patch("/{application_id}", response_model=ApplicationResponse)
def patch_application(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    application_id: int,
    status: Optional[str] = None,
    application_url: Optional[str] = None,
    follow_up_notes: Optional[str] = None,
) -> Any:
    app = db.query(Application).filter(
        Application.id == application_id,
        Application.user_id == current_user.id
    ).first()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    if status is not None:
        app.status = status
    if application_url is not None:
        app.application_url = application_url
    if follow_up_notes is not None:
        app.follow_up_notes = follow_up_notes
    db.commit()
    db.refresh(app)
    return app

@router.put("/{application_id}/status")
def update_application_status(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    application_id: int,
    status: str,
) -> Any:
    """Update application status."""
    app = db.query(Application).filter(
        Application.id == application_id,
        Application.user_id == current_user.id
    ).first()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    app.status = status
    db.commit()
    return {"message": "Status updated"}

@router.post("/tailor-for-job")
async def tailor_for_job(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: int,
) -> Any:
    """Generate tailored resume bullets and cover letter for a job (creates an Application)."""
    if not current_user.profile:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User profile required")
    service = TailoringService(db)
    try:
        result = await service.tailor_for_job(current_user.id, job_id, current_user.profile)
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/{application_id}/artifacts")
def list_artifacts(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    application_id: int,
) -> Any:
    app = db.query(Application).filter(
        Application.id == application_id,
        Application.user_id == current_user.id
    ).first()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    artifacts = db.query(Artifact).filter(Artifact.application_id == app.id).all()
    return [
        {
            "id": a.id,
            "artifact_type": a.artifact_type,
            "file_path": a.file_path,
            "mime_type": a.mime_type,
            "file_size": a.file_size,
            "created_at": a.created_at,
        }
        for a in artifacts
    ]


@router.post("/{application_id}/email")
def email_hr(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    application_id: int,
    to: str,
    subject: str,
    body: str,
    attach_artifact_id: Optional[int] = None,
) -> Any:
    if not settings.SMTP_HOST:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="SMTP not configured")
    app = db.query(Application).filter(
        Application.id == application_id,
        Application.user_id == current_user.id
    ).first()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    attachments = []
    if attach_artifact_id is not None:
        art = db.query(Artifact).filter(
            Artifact.id == attach_artifact_id,
            Artifact.application_id == app.id
        ).first()
        if not art:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artifact not found")
        try:
            with open(art.file_path, 'rb') as f:
                data = f.read()
            attachments.append((f"artifact-{art.id}", data, art.mime_type or "application/octet-stream"))
        except FileNotFoundError:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artifact file missing")

    # Enforce simple per-period email limit based on plan features_json.jobs_per_day
    # Determine current user's active plan limits
    sub = (
        db.query(Subscription)
        .filter(Subscription.user_id == current_user.id, Subscription.status == "active")
        .order_by(Subscription.id.desc())
        .first()
    )
    jobs_per_day_limit = None
    if sub:
        plan = db.query(Plan).filter(Plan.id == sub.plan_id).first()
        import json as _json
        try:
            feats = _json.loads(plan.features_json or "{}") if plan else {}
            jobs_per_day_limit = feats.get("emails_per_day") or feats.get("jobs_per_day")
        except Exception:
            jobs_per_day_limit = None

    if jobs_per_day_limit:
        # Count today's sent emails for this user (approx via events table if available)
        try:
            from app.models.telemetry import Event
            from datetime import datetime, timedelta, timezone
            start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
            count = (
                db.query(func.count(Event.id))
                .filter(
                    Event.user_id == current_user.id,
                    Event.event_type == "email_sent",
                    Event.created_at >= start,
                )
                .scalar()
            )
            if count is not None and count >= int(jobs_per_day_limit):
                raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Daily email limit reached for your plan")
        except HTTPException:
            raise
        except Exception:
            pass  # best effort

    EmailSender().send([to], subject, body, attachments)

    # Log event for usage tracking
    try:
        from app.services.telemetry import log_event
        log_event(db, current_user.id, "email_sent", "email_sender", event_data={"to": to, "application_id": application_id})
    except Exception:
        pass
    return {"status": "sent"}
