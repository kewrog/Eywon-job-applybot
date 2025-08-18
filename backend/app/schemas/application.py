from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class ApplicationBase(BaseModel):
    """Base application schema (aligned to DB model)."""
    job_clean_id: int
    application_url: Optional[str] = None


class ApplicationCreate(ApplicationBase):
    """Schema for creating an application."""
    pass


class ApplicationResponse(ApplicationBase):
    """Schema for application response (aligned to DB model)."""
    id: int
    user_id: int
    status: Optional[str] = None
    status_updated_at: Optional[datetime] = None
    tailored_resume_path: Optional[str] = None
    tailored_cover_letter_path: Optional[str] = None
    is_auto_submitted: Optional[bool] = None
    automation_logs: Optional[str] = None
    follow_up_notes: Optional[str] = None
    interview_scheduled: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
