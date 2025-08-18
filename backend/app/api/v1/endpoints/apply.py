from __future__ import annotations
from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.services.apply_agent import ApplyAgent

router = APIRouter()


@router.post("/")
async def apply(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: Optional[int] = None,
    url: Optional[str] = None,
    headless: Optional[bool] = None,
) -> Any:
    if not job_id and not url:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="job_id or url required")
    agent = ApplyAgent(db)
    try:
        result = await agent.prefill_and_pause(current_user.id, job_id=job_id, url=url, headless=headless)
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/auto")
async def auto_apply(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: Optional[int] = None,
    url: Optional[str] = None,
    headless: Optional[bool] = None,
):
    agent = ApplyAgent(db)
    try:
        result = await agent.auto_submit(current_user.id, job_id=job_id, url=url, headless=headless)
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

