from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User, Profile
from app.schemas.profile import ProfileCreate, ProfileUpdate, ProfileResponse

router = APIRouter()


@router.get("/me", response_model=ProfileResponse)
def get_my_profile(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get current user's profile."""
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )
    return profile


@router.post("/me", response_model=ProfileResponse)
def create_my_profile(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    profile_in: ProfileCreate,
) -> Any:
    """Create current user's profile."""
    # Check if profile already exists
    existing_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if existing_profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Profile already exists",
        )
    
    # Create new profile
    # Only accept fields present on the Profile model
    allowed = {
        'first_name','last_name','phone','summary','experience_years','current_role','desired_role',
        'desired_salary_min','desired_salary_max','preferred_locations','remote_preference','visa_status',
        'resume_file_path','linkedin_url','github_url','portfolio_url','auto_submit_enabled'
    }
    data = {k: v for k, v in profile_in.dict().items() if k in allowed}
    profile = Profile(user_id=current_user.id, **data)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.put("/me", response_model=ProfileResponse)
def update_my_profile(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    profile_in: ProfileUpdate,
) -> Any:
    """Update current user's profile."""
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )
    
    # Update profile fields
    allowed = {
        'first_name','last_name','phone','summary','experience_years','current_role','desired_role',
        'desired_salary_min','desired_salary_max','preferred_locations','remote_preference','visa_status',
        'resume_file_path','linkedin_url','github_url','portfolio_url','auto_submit_enabled'
    }
    for field, value in profile_in.dict(exclude_unset=True).items():
        if field in allowed:
            setattr(profile, field, value)
    
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/me/upload-resume")
async def upload_resume(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    file: UploadFile = File(...),
) -> Any:
    """Upload a resume file and attach to profile (stub: store to storage path)."""
    import shutil
    from pathlib import Path
    from app.core.config import settings

    prof = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not prof:
        raise HTTPException(status_code=404, detail="Profile not found")
    outdir = Path(settings.STORAGE_PATH) / "resumes" / str(current_user.id)
    outdir.mkdir(parents=True, exist_ok=True)
    dest = outdir / file.filename
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    # Optionally set a field on profile
    # prof.latest_resume_path = str(dest)
    db.commit()
    return {"path": str(dest)}
