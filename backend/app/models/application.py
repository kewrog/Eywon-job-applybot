from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Application(Base):
    """Job application tracking."""
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_clean_id = Column(Integer, ForeignKey("jobs_clean.id"), nullable=False)
    
    # Application Status
    status = Column(String(50), default="sourced")  # sourced, applied, interview, offer, rejected
    status_updated_at = Column(DateTime(timezone=True), server_default=func.now())

    # Application Details (aligned to migration)
    application_url = Column(String(1000))

    # Tailored Materials
    tailored_resume_path = Column(String(500))
    tailored_cover_letter_path = Column(String(500))

    # Automation Details
    is_auto_submitted = Column(Boolean, default=False)
    automation_logs = Column(Text)  # JSON object (per migration comment)

    # Follow-up
    follow_up_notes = Column(Text)
    interview_scheduled = Column(DateTime(timezone=True))

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="applications")
    job_clean = relationship("JobClean")
    steps = relationship("ApplicationStep", back_populates="application")
    artifacts = relationship("Artifact", back_populates="application")


class ApplicationStep(Base):
    """Individual steps in the application process."""
    __tablename__ = "application_steps"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    
    # Step Information
    step_name = Column(String(255), nullable=False)  # form_fill, resume_upload, submit, etc.
    step_order = Column(Integer, nullable=True)
    step_status = Column(String(50), default="pending")  # pending, completed, failed, skipped

    # Step Details (aligned to migration)
    automation_screenshot_path = Column(String(500))
    error_message = Column(Text)
    step_data = Column(Text)  # JSON object

    # Timestamps
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    application = relationship("Application", back_populates="steps")


class Artifact(Base):
    """Files and documents related to applications."""
    __tablename__ = "artifacts"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    
    # Artifact Information
    artifact_type = Column(String(100), nullable=False)  # resume, cover_letter, screenshot, pdf, etc.
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)  # bytes
    mime_type = Column(String(100))
    
    # Metadata (avoid reserved name 'metadata' as attribute; keep DB column name as 'metadata')
    meta_json = Column("metadata", Text)  # JSON object
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    application = relationship("Application", back_populates="artifacts")
