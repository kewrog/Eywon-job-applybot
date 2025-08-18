from __future__ import annotations
from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.services.job_pipeline import process_user_pipeline

router = APIRouter()


@router.post("/daily-run")
async def daily_run(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    # Run one pass of the user's searches
    result = await process_user_pipeline(db, current_user.id)
    return result
