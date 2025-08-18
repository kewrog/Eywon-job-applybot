from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import UserResponse
from pydantic import BaseModel, EmailStr
from datetime import datetime, timezone, date
from sqlalchemy.inspection import inspect as sa_inspect

router = APIRouter()


class UserUpdate(BaseModel):
    email: EmailStr | None = None


@router.get("/me", response_model=UserResponse)
def read_user_me(
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Get current user information."""
    return current_user


@router.put("/me", response_model=UserResponse)
def update_user_me(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    update: UserUpdate = None,
) -> Any:
    """Update current user information."""
    # Minimal updatable fields for demo: email only
    if update and update.email and update.email != current_user.email:
        existing = db.query(User).filter(User.email == update.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already in use")
        current_user.email = update.email
        db.add(current_user)
        db.commit()
        db.refresh(current_user)
    return current_user


@router.delete("/me", status_code=status.HTTP_200_OK)
def delete_user_me(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """GDPR-style delete (soft): anonymize and deactivate account to avoid FK issues."""
    try:
        # Anonymize user
        current_user.is_active = False
        current_user.is_verified = False
        anonymized_email = f"deleted+{current_user.id}@example.invalid"
        current_user.email = anonymized_email
        # Scrub basic profile PII if present
        if hasattr(current_user, "profile") and current_user.profile:
            prof = current_user.profile
            prof.first_name = ""
            prof.last_name = ""
            prof.phone = None
            prof.summary = None
            prof.linkedin_url = None
            prof.github_url = None
            prof.portfolio_url = None
        db.add(current_user)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to delete account")
    return {"detail": "deleted"}


@router.get("/me/export")
def export_user_data(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Export user data (profile, applications, events, subscriptions) as JSON."""
    from app.models.application import Application, ApplicationStep, Artifact
    from app.models.telemetry import Event, LLMUsage
    from app.models.billing import Subscription

    prof = getattr(current_user, "profile", None)
    apps = db.query(Application).filter(Application.user_id == current_user.id).all()
    app_ids = [a.id for a in apps]
    steps = db.query(ApplicationStep).filter(ApplicationStep.application_id.in_(app_ids) if app_ids else False).all() if app_ids else []
    arts = db.query(Artifact).filter(Artifact.application_id.in_(app_ids) if app_ids else False).all() if app_ids else []
    events = db.query(Event).filter(Event.user_id == current_user.id).order_by(Event.created_at.desc()).limit(1000).all()
    usage = db.query(LLMUsage).filter(LLMUsage.user_id == current_user.id).order_by(LLMUsage.created_at.desc()).limit(1000).all()
    subs = db.query(Subscription).filter(Subscription.user_id == current_user.id).order_by(Subscription.id.desc()).all()

    def to_dict(model_obj):
        if model_obj is None:
            return None
        try:
            mapper = sa_inspect(model_obj).mapper
        except Exception:
            return None
        data = {}
        for attr in mapper.column_attrs:
            key = attr.key
            val = getattr(model_obj, key)
            if isinstance(val, (datetime, date)):
                val = val.isoformat()
            data[key] = val
        return data

    out = {
        "user": {"id": current_user.id, "email": current_user.email, "created_at": getattr(current_user, "created_at", None)},
    "profile": to_dict(prof) if prof else None,
    "applications": [to_dict(a) for a in apps],
    "application_steps": [to_dict(s) for s in steps],
    "artifacts": [to_dict(a) for a in arts],
    "events": [to_dict(e) for e in events],
    "llm_usage": [to_dict(u) for u in usage],
    "subscriptions": [to_dict(s) for s in subs],
        "exported_at": datetime.now(timezone.utc).isoformat(),
        }
    return out
