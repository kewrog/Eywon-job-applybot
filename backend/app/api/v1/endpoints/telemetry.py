from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.models.telemetry import LLMUsage, Event
from app.schemas.telemetry import LLMUsageResponse, EventResponse

router = APIRouter()


@router.get("/llm-usage", response_model=List[LLMUsageResponse])
def get_llm_usage(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    days: int = Query(30, ge=1, le=365),
) -> Any:
    """Get LLM usage statistics for the current user."""
    start_date = datetime.now(timezone.utc) - timedelta(days=days)
    
    usage = db.query(LLMUsage).filter(
        LLMUsage.user_id == current_user.id,
        LLMUsage.created_at >= start_date
    ).order_by(LLMUsage.created_at.desc()).offset(skip).limit(limit).all()
    
    return usage


@router.get("/events", response_model=List[EventResponse])
def get_events(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    event_type: Optional[str] = Query(None),
    event_source: Optional[str] = Query(None),
    days: int = Query(30, ge=1, le=365),
    start: Optional[str] = Query(None, description="ISO datetime start"),
    end: Optional[str] = Query(None, description="ISO datetime end"),
) -> Any:
    """Get system events for the current user."""
    # Determine date window
    if start:
        try:
            start_date = datetime.fromisoformat(start)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid start")
    else:
        start_date = datetime.now(timezone.utc) - timedelta(days=days)
    end_date = None
    if end:
        try:
            end_date = datetime.fromisoformat(end)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid end")

    query = db.query(Event).filter(
        Event.user_id == current_user.id,
        Event.created_at >= start_date
    )
    if end_date:
        query = query.filter(Event.created_at <= end_date)
    
    if event_type:
        query = query.filter(Event.event_type == event_type)
    if event_source:
        query = query.filter(Event.event_source == event_source)
    
    events = query.order_by(Event.created_at.desc()).offset(skip).limit(limit).all()
    return events


@router.get("/stats")
def get_user_stats(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    days: int = Query(14, ge=1, le=90),
) -> Any:
    """Aggregated usage stats: per-day tokens and emails for the last N days."""
    start = datetime.now(timezone.utc) - timedelta(days=days)
    # Pull raw rows
    usages = db.query(LLMUsage.created_at, LLMUsage.total_tokens, LLMUsage.total_cost).filter(
        LLMUsage.user_id == current_user.id, LLMUsage.created_at >= start
    ).all()
    events = db.query(Event.created_at, Event.event_type).filter(
        Event.user_id == current_user.id, Event.created_at >= start
    ).all()

    # Group by day (UTC)
    from collections import defaultdict
    tokens_by_day: dict[str, int] = defaultdict(int)
    cost_by_day: dict[str, float] = defaultdict(float)
    emails_by_day: dict[str, int] = defaultdict(int)
    for (dt, tokens, total_cost) in usages:
        if not isinstance(dt, datetime):
            continue
        day = dt.astimezone(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        try:
            tokens_by_day[day] += int(tokens or 0)
        except Exception:
            pass
        try:
            cost_by_day[day] += float(total_cost or 0.0)
        except Exception:
            pass
    for (dt, etype) in events:
        if not isinstance(dt, datetime):
            continue
        if etype != "email_sent":
            continue
        day = dt.astimezone(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        emails_by_day[day] += 1

    series = []
    for i in range(days, 0, -1):
        d = (datetime.now(timezone.utc) - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
        key = d.isoformat()
        series.append({
            "date": key,
            "tokens": int(tokens_by_day.get(key, 0)),
            "emails": int(emails_by_day.get(key, 0)),
            "cost": float(cost_by_day.get(key, 0.0)),
        })
    return {"days": days, "series": series}
