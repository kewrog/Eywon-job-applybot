from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class LLMUsageResponse(BaseModel):
    """Schema for LLM usage response."""
    id: int
    user_id: int
    provider: str
    model: str
    operation: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    input_cost: float
    output_cost: float
    total_cost: float
    currency: str
    request_id: Optional[str] = None
    response_time: Optional[float] = None
    success: bool
    error_message: Optional[str] = None
    job_id: Optional[int] = None
    application_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class EventResponse(BaseModel):
    """Schema for event response."""
    id: int
    user_id: Optional[int] = None
    event_type: str
    event_level: str
    event_source: str
    event_data: Optional[str] = None  # JSON object
    event_message: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    job_id: Optional[int] = None
    application_id: Optional[int] = None
    search_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
