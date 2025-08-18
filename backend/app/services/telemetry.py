from __future__ import annotations
import json
import re
import time
from typing import Optional
from sqlalchemy.orm import Session

from app.models.telemetry import LLMUsage, Event


PII_REGEX = re.compile(r"([\w.%-]+@[\w.-]+\.[A-Za-z]{2,6})|(\+?\d[\d\s\-]{7,}\d)|([0-9]{1,5}\s+[A-Za-z\s]+\s+(Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln))", re.I)


def redact_pii(text: str) -> str:
    if not text:
        return text
    return PII_REGEX.sub("[REDACTED]", text)


def log_event(db: Session, user_id: Optional[int], event_type: str, event_source: str, event_level: str = "info", event_data: Optional[dict] = None, job_id: Optional[int] = None, application_id: Optional[int] = None, search_id: Optional[int] = None) -> None:
    data = json.dumps(event_data or {})
    data = redact_pii(data)
    ev = Event(
        user_id=user_id,
        event_type=event_type,
        event_level=event_level,
        event_source=event_source,
        event_data=data,
        job_id=job_id,
        application_id=application_id,
        search_id=search_id,
    )
    db.add(ev)
    db.commit()


def log_llm_usage(db: Session, user_id: Optional[int], provider: str, model: str, operation: str, input_tokens: int, output_tokens: int, total_tokens: int, total_cost: float, job_id: Optional[int] = None, application_id: Optional[int] = None) -> None:
    rec = LLMUsage(
        user_id=user_id,
        provider=provider,
        model=model,
        operation=operation,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
        total_cost=total_cost,
        job_id=job_id,
        application_id=application_id,
    )
    db.add(rec)
    db.commit()

