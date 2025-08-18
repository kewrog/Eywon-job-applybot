from __future__ import annotations
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pathlib import Path
import shutil

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.core.config import settings

router = APIRouter()


@router.delete("/delete-my-data")
def delete_my_data(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    # Delete artifacts directory for this user
    user_dir = Path(settings.STORAGE_PATH) / "artifacts" / str(current_user.id)
    if user_dir.exists():
        shutil.rmtree(user_dir, ignore_errors=True)

    # Delete DB rows: cascade via relationships (simplified here)
    # For demo: delete applications, job fits, searches, profile, user
    from app.models.application import Application, ApplicationStep, Artifact
    from app.models.job import JobFit, SavedSearch
    
    db.query(Artifact).filter(Artifact.application_id.in_(db.query(Application.id).filter(Application.user_id == current_user.id))).delete(synchronize_session=False)
    db.query(ApplicationStep).filter(ApplicationStep.application_id.in_(db.query(Application.id).filter(Application.user_id == current_user.id))).delete(synchronize_session=False)
    db.query(Application).filter(Application.user_id == current_user.id).delete(synchronize_session=False)
    db.query(JobFit).filter(JobFit.profile_id == (current_user.profile.id if current_user.profile else -1)).delete(synchronize_session=False)
    db.query(SavedSearch).filter(SavedSearch.user_id == current_user.id).delete(synchronize_session=False)
    if current_user.profile:
        db.delete(current_user.profile)
    db.delete(current_user)
    db.commit()

    return {"message": "All your data has been deleted."}

