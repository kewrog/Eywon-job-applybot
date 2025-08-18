from __future__ import annotations
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.services.tailoring import TailoringService

router = APIRouter()


@router.post("/")
async def tailor(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    job_id: int,
) -> Any:
    if not current_user.profile:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User profile required")

    service = TailoringService(db)
    try:
        result = await service.tailor_for_job(current_user.id, job_id, current_user.profile)
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

