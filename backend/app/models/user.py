from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    """User model for authentication and basic user info."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    # 2FA (TOTP)
    twofa_enabled = Column(Boolean, default=False)
    twofa_secret = Column(String(64))
    
    # Relationships
    profile = relationship("Profile", back_populates="user", uselist=False)
    saved_searches = relationship("SavedSearch", back_populates="user")
    applications = relationship("Application", back_populates="user")


class Profile(Base):
    """User profile with detailed professional information."""
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Basic Info
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20))
    
    # Professional Info
    summary = Column(Text)
    experience_years = Column(Integer)
    current_role = Column(String(255))
    desired_role = Column(String(255))
    
    # Preferences
    desired_salary_min = Column(Float)
    desired_salary_max = Column(Float)
    preferred_locations = Column(Text)  # JSON array
    remote_preference = Column(String(50))  # remote_only, hybrid, on_site, any
    visa_status = Column(String(50))
    
    # Resume/CV
    resume_file_path = Column(String(500))
    linkedin_url = Column(String(500))
    github_url = Column(String(500))
    portfolio_url = Column(String(500))
    
    # Settings
    auto_submit_enabled = Column(Boolean, default=False)
    # (other app-specific fields omitted in initial migration)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="profile")
    skills = relationship("Skill", back_populates="profile")
    projects = relationship("Project", back_populates="profile")
    certifications = relationship("Certification", back_populates="profile")


class Skill(Base):
    """User skills and competencies."""
    __tablename__ = "skills"
    
    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    
    skill_name = Column(String(255), nullable=False)
    skill_level = Column(String(50))  # beginner, intermediate, advanced, expert
    years_experience = Column(Integer)
    is_certified = Column(Boolean)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    profile = relationship("Profile", back_populates="skills")


class Project(Base):
    """User projects and work experience."""
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    
    project_name = Column(String(255), nullable=False)
    project_description = Column(Text)
    technologies_used = Column(Text)  # JSON array of technologies
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    is_current = Column(Boolean)
    project_url = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    profile = relationship("Profile", back_populates="projects")


class Certification(Base):
    """User certifications and credentials."""
    __tablename__ = "certifications"
    
    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    
    certification_name = Column(String(255), nullable=False)
    issuing_organization = Column(String(255))
    issue_date = Column(DateTime)
    expiry_date = Column(DateTime)
    credential_id = Column(String(255))
    credential_url = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    profile = relationship("Profile", back_populates="certifications")
