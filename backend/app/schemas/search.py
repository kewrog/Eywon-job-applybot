from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel


class SavedSearchBase(BaseModel):
    name: str
    keywords: Optional[str] = None  # JSON array
    location: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    job_type: Optional[str] = None  # full-time, part-time, contract, internship, temporary
    remote_preference: Optional[str] = None  # remote_only, hybrid, on_site, any
    visa_sponsorship_required: Optional[bool] = None
    company_blacklist: Optional[str] = None  # comma-separated company names
    company_whitelist: Optional[str] = None  # comma-separated company names
    sources: Optional[str] = None  # JSON array: ["linkedin", "indeed", "greenhouse", "lever"]
    schedule: Optional[str] = None  # cron expression for automated runs


class SavedSearchCreate(SavedSearchBase):
    """Schema for creating a saved search."""
    pass


class SavedSearchUpdate(BaseModel):
    """Schema for updating a saved search."""
    name: Optional[str] = None
    keywords: Optional[str] = None
    location: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    job_type: Optional[str] = None
    remote_preference: Optional[str] = None
    visa_sponsorship_required: Optional[bool] = None
    company_blacklist: Optional[str] = None
    company_whitelist: Optional[str] = None
    sources: Optional[str] = None
    schedule: Optional[str] = None
    is_active: Optional[bool] = None


class SavedSearchResponse(SavedSearchBase):
    """Schema for saved search response."""
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
