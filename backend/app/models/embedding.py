from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class EmbeddingProfile(Base):
    """Vector embeddings for user profiles."""
    __tablename__ = "embeddings_profile"
    
    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    
    # Embedding Information
    embedding_type = Column(String(100), nullable=False)  # skills, experience, summary, etc.
    embedding_model = Column(String(100), nullable=False)  # text-embedding-ada-002, etc.
    embedding_dimension = Column(Integer, nullable=False)
    
    # Vector Data (stored as JSON for SQLite, will use pgvector in production)
    embedding_vector = Column(Text, nullable=False)  # JSON array of floats
    
    # Metadata
    text_content = Column(Text)  # Original text that was embedded
    confidence_score = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    profile = relationship("Profile")


class EmbeddingJob(Base):
    """Vector embeddings for job descriptions."""
    __tablename__ = "embeddings_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    parsed_job_id = Column(Integer, ForeignKey("parsed_jobs.id"), nullable=False)
    
    # Embedding Information
    embedding_type = Column(String(100), nullable=False)  # requirements, description, skills, etc.
    embedding_model = Column(String(100), nullable=False)  # text-embedding-ada-002, etc.
    embedding_dimension = Column(Integer, nullable=False)
    
    # Vector Data (stored as JSON for SQLite, will use pgvector in production)
    embedding_vector = Column(Text, nullable=False)  # JSON array of floats
    
    # Metadata
    text_content = Column(Text)  # Original text that was embedded
    confidence_score = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    parsed_job = relationship("ParsedJob")
