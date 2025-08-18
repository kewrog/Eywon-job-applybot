from __future__ import annotations

from typing import Optional, List
from pydantic import BaseModel, field_validator
from pydantic.config import ConfigDict
import json


class ProviderConnectionCreate(BaseModel):
    provider_name: str
    account_label: Optional[str] = None
    credentials: dict  # arbitrary JSON to be encrypted


class ProviderConnectionOut(BaseModel):
    id: int
    provider_name: str
    account_label: Optional[str] = None
    is_active: Optional[bool] = True
    model_config = ConfigDict(from_attributes=True)


class ProviderConnectionUpdate(BaseModel):
    account_label: Optional[str] = None
    is_active: Optional[bool] = None
    credentials: Optional[dict] = None


class ProviderPolicyCreate(BaseModel):
    connection_id: int
    policy_type: str
    policy_json: Optional[dict] = None


class ProviderPolicyOut(BaseModel):
    id: int
    connection_id: int
    policy_type: str
    policy_json: Optional[dict] = None
    model_config = ConfigDict(from_attributes=True)

    @field_validator('policy_json', mode='before')
    @classmethod
    def _parse_json(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except Exception:
                return None
        return v


class ProviderPolicyUpdate(BaseModel):
    policy_type: Optional[str] = None
    policy_json: Optional[dict] = None
