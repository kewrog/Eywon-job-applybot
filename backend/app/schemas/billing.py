from pydantic import BaseModel, Field
from typing import Optional


class PlanOut(BaseModel):
    id: int
    name: str
    code: str
    price_monthly: float
    currency: str
    features_json: Optional[str]

    class Config:
        from_attributes = True


class SubscriptionOut(BaseModel):
    id: int
    user_id: int
    plan_id: int
    status: str
    current_period_start: Optional[str]
    current_period_end: Optional[str]
    cancel_at_period_end: bool = False

    class Config:
        from_attributes = True


class SubscribeIn(BaseModel):
    plan_code: str = Field(..., description="Target plan code, e.g. free, pro")
