from typing import Optional
from pydantic import BaseModel


class ProfileBase(BaseModel):
    """Base profile schema aligned with current DB schema."""
    first_name: str
    last_name: str
    phone: Optional[str] = None
    summary: Optional[str] = None
    experience_years: Optional[int] = None
    current_role: Optional[str] = None
    desired_role: Optional[str] = None
    desired_salary_min: Optional[float] = None
    desired_salary_max: Optional[float] = None
    preferred_locations: Optional[str] = None  # JSON string
    remote_preference: Optional[str] = None
    visa_status: Optional[str] = None
    resume_file_path: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    auto_submit_enabled: bool = False


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    summary: Optional[str] = None
    experience_years: Optional[int] = None
    current_role: Optional[str] = None
    desired_role: Optional[str] = None
    desired_salary_min: Optional[float] = None
    desired_salary_max: Optional[float] = None
    preferred_locations: Optional[str] = None
    remote_preference: Optional[str] = None
    visa_status: Optional[str] = None
    resume_file_path: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    auto_submit_enabled: Optional[bool] = None


class ProfileResponse(ProfileBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True
