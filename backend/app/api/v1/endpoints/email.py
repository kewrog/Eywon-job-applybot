from __future__ import annotations
from typing import Any, List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.services.email_watcher import EmailWatcher

router = APIRouter()


@router.post("/ingest")
def ingest_email_sample(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    subject: str,
    body: Optional[str] = None,
) -> Any:
    # stub: just emit a success response
    return {"status": "ok", "linked": False}


@router.get("/events")
def list_email_events(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    # stub: return recent subjects via IMAP if configured
    watcher = EmailWatcher()
    subs = watcher.fetch_recent_subjects(limit=25)
    return [{"subject": s} for s in subs]
