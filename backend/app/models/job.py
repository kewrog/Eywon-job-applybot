from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class SavedSearch(Base):
    """User's saved job search criteria."""
    __tablename__ = "saved_searches"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String(255), nullable=False)
    keywords = Column(Text) # JSON array
    location = Column(String(255))
    salary_min = Column(Float)
    salary_max = Column(Float)
    job_type = Column(String(50))  # full-time, part-time, contract, internship, temporary
    remote_preference = Column(String(50))  # remote_only, hybrid, on_site, any
    visa_sponsorship_required = Column(Boolean, default=False)
    company_blacklist = Column(Text)  # comma-separated company names
    company_whitelist = Column(Text)  # comma-separated company names
    sources = Column(Text) # JSON array: ["linkedin", "indeed", "greenhouse", "lever"]
    schedule = Column(String(100))  # cron expression for automated runs
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    user = relationship("User", back_populates="saved_searches")


class JobRaw(Base):
    """Raw job postings as scraped from sources."""
    __tablename__ = "jobs_raw"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Source Information
    source = Column(String(50), nullable=False)  # linkedin, indeed, greenhouse, etc.
    source_url = Column(String(1000), nullable=False)
    
    # Raw Data
    title = Column(String(500), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255))
    description = Column(Text)
    raw_html = Column(Text)
    
    # Metadata
    posted_date = Column(DateTime(timezone=True))
    salary_range = Column(String(255))
    job_type = Column(String(50))
    remote_option = Column(String(50))
    visa_sponsorship = Column(Boolean)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Processing Status
    is_processed = Column(Boolean, default=False)
    processing_error = Column(Text)
    
    # Relationships
    job_clean = relationship("JobClean", back_populates="job_raw", uselist=False)


class JobClean(Base):
    """Cleaned and standardized job postings."""
    __tablename__ = "jobs_clean"
    
    id = Column(Integer, primary_key=True, index=True)
    job_raw_id = Column(Integer, ForeignKey("jobs_raw.id"), nullable=False)
    
    # Standardized Fields
    title = Column(String(500), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255))
    description = Column(Text, nullable=False)
    application_url = Column(String(1000))
    posted_date = Column(DateTime(timezone=True))
    salary_range = Column(String(255))
    job_type = Column(String(50))
    remote_option = Column(String(50))
    visa_sponsorship = Column(Boolean)
    source = Column(String(50))  # Copy from job_raw for easier querying
    
    # Requirements
    requirements = Column(Text)  # JSON array of requirements
    benefits = Column(Text)  # JSON array of benefits
    
    # Timestamps
    application_deadline = Column(DateTime)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    job_raw = relationship("JobRaw", back_populates="job_clean")
    parsed_job = relationship("ParsedJob", back_populates="job_clean", uselist=False)


class ParsedJob(Base):
    """AI-parsed job description with extracted requirements."""
    __tablename__ = "parsed_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_clean_id = Column(Integer, ForeignKey("jobs_clean.id"), nullable=False)
    
    # AI Extracted Fields
    must_have_skills = Column(Text) # JSON array
    preferred_skills = Column(Text) # JSON array
    keywords = Column(Text) # JSON array
    experience_requirements = Column(Text) # JSON object
    education_requirements = Column(Text) # JSON object
    role_summary = Column(Text)
    responsibilities = Column(Text) # JSON array
    benefits = Column(Text) # JSON array
    company_culture = Column(Text)
    team_size = Column(String(100))
    tech_stack = Column(Text) # JSON array
    parsing_confidence = Column(Float, default=0.0)
    parsing_model = Column(String(100))
    parsing_metadata = Column(Text) # JSON object
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    job_clean = relationship("JobClean", back_populates="parsed_job")
    job_fits = relationship("JobFit", back_populates="parsed_job")


class JobFit(Base):
    """Job fit scoring for user profiles."""
    __tablename__ = "job_fit"
    
    id = Column(Integer, primary_key=True, index=True)
    parsed_job_id = Column(Integer, ForeignKey("parsed_jobs.id"), nullable=False)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    
    # Fit Scores
    overall_fit_score = Column(Float, nullable=False)  # 0-100
    skills_match_score = Column(Float, nullable=False)  # 0-100
    experience_match_score = Column(Float, nullable=False)  # 0-100
    location_match_score = Column(Float, nullable=False)  # 0-100
    salary_match_score = Column(Float, nullable=False)  # 0-100
    
    # Detailed Analysis
    matching_skills = Column(Text) # JSON array
    missing_skills = Column(Text) # JSON array
    recommendations = Column(Text) # JSON array
    
    # Processing
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    fit_calculation_metadata = Column(Text)  # JSON object
    
    # Relationships
    parsed_job = relationship("ParsedJob", back_populates="job_fits")
    profile = relationship("Profile")
