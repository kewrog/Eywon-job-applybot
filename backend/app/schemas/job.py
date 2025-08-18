from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel


class JobResponse(BaseModel):
    id: int
    job_raw_id: int
    title: str
    company: str
    location: Optional[str] = None
    description: str
    application_url: Optional[str] = None
    posted_date: Optional[datetime] = None
    salary_range: Optional[str] = None
    job_type: Optional[str] = None
    remote_option: Optional[str] = None
    visa_sponsorship: Optional[bool] = None
    source: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class JobFitResponse(BaseModel):
    id: int
    parsed_job_id: int
    profile_id: int
    overall_fit_score: float
    skills_match_score: float
    experience_match_score: float
    location_match_score: float
    salary_match_score: float
    matching_skills: Optional[str] = None  # JSON array
    missing_skills: Optional[str] = None  # JSON array
    recommendations: Optional[str] = None  # JSON array
    created_at: datetime
    
    class Config:
        from_attributes = True

class JobStatsResponse(BaseModel):
    total_jobs: int
    recent_jobs: int
    jobs_by_source: List[dict]
