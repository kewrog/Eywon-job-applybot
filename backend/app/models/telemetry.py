from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class LLMUsage(Base):
    """Tracking of LLM API usage and costs."""
    __tablename__ = "llm_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # LLM Information
    provider = Column(String(50), nullable=False)  # openai, anthropic, ollama
    model = Column(String(100), nullable=False)  # gpt-4, claude-3, etc.
    operation = Column(String(100), nullable=False)  # job_parsing, resume_tailoring, etc.
    
    # Usage Metrics
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    
    # Cost Information
    input_cost = Column(Float, default=0.0)
    output_cost = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    currency = Column(String(3), default="USD")
    
    # Request Details
    request_id = Column(String(255))
    response_time = Column(Float)  # seconds
    success = Column(Boolean, default=True)
    error_message = Column(Text)
    
    # Context
    job_id = Column(Integer, ForeignKey("jobs_clean.id"))
    application_id = Column(Integer, ForeignKey("applications.id"))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")
    job = relationship("JobClean")
    application = relationship("Application")


class Event(Base):
    """System events and audit trail."""
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Event Information
    event_type = Column(String(100), nullable=False)  # job_fetched, application_submitted, etc.
    event_level = Column(String(20), default="info")  # debug, info, warning, error
    event_source = Column(String(100), nullable=False)  # job_fetcher, apply_agent, etc.
    
    # Event Data
    event_data = Column(Text)  # JSON object with event details
    event_message = Column(Text)
    
    # Context
    session_id = Column(String(255))
    request_id = Column(String(255))
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    
    # Related Entities
    job_id = Column(Integer, ForeignKey("jobs_clean.id"))
    application_id = Column(Integer, ForeignKey("applications.id"))
    search_id = Column(Integer, ForeignKey("saved_searches.id"))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")
    job = relationship("JobClean")
    application = relationship("Application")
    search = relationship("SavedSearch")
