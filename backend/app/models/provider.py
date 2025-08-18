from __future__ import annotations

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class ProviderConnection(Base):
    __tablename__ = "provider_connections"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    provider_name = Column(String(50), nullable=False)  # openai, anthropic, linkedin, etc.
    account_label = Column(String(100), nullable=True)

    # Encrypted credentials
    credentials_ciphertext = Column(Text, nullable=False)
    credentials_nonce = Column(String(64), nullable=False)

    is_active = Column(Boolean, nullable=True, default=True)
    created_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True))

    # relationships
    policies = relationship("ProviderPolicy", back_populates="connection", cascade="all, delete-orphan")


class ProviderPolicy(Base):
    __tablename__ = "provider_policies"

    id = Column(Integer, primary_key=True, index=True)
    connection_id = Column(Integer, ForeignKey("provider_connections.id"), nullable=False)
    policy_type = Column(String(50), nullable=False)  # usage_limit, routing, budget
    policy_json = Column(Text, nullable=True)  # JSON
    created_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True))

    connection = relationship("ProviderConnection", back_populates="policies")
