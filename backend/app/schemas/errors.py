from pydantic import BaseModel
from typing import Optional, Any


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: Optional[Any] = None
