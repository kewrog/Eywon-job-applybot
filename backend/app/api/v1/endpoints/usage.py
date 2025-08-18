from __future__ import annotations
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
import json

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.models.telemetry import LLMUsage, Event
from app.models.billing import Subscription, Plan


router = APIRouter()


@router.get("/summary")
def usage_summary(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    # LLM tokens today
    tokens_used = (
        db.query(func.coalesce(func.sum(LLMUsage.total_tokens), 0))
        .filter(LLMUsage.user_id == current_user.id, LLMUsage.created_at >= start)
        .scalar()
        or 0
    )
    # Emails sent today
    emails_sent = (
        db.query(func.count(Event.id))
        .filter(Event.user_id == current_user.id, Event.event_type == "email_sent", Event.created_at >= start)
        .scalar()
        or 0
    )
    # Fetches started today
    fetches_started = (
        db.query(func.count(Event.id))
        .filter(Event.user_id == current_user.id, Event.event_type == "job_fetch_started", Event.created_at >= start)
        .scalar()
        or 0
    )

    plan_code = "free"
    limits = {"ai_tokens": 5000, "emails_per_day": 5, "jobs_per_day": 10}
    sub = (
        db.query(Subscription)
        .filter(Subscription.user_id == current_user.id, Subscription.status == "active")
        .order_by(Subscription.id.desc())
        .first()
    )
    if sub:
        plan = db.query(Plan).filter(Plan.id == sub.plan_id).first()
        if plan and plan.features_json:
            try:
                limits.update(json.loads(plan.features_json))
                plan_code = plan.code
            except Exception:
                pass

    # Optional last 7 days history (applications per day)
    start_7 = (datetime.now(timezone.utc) - timedelta(days=7)).replace(hour=0, minute=0, second=0, microsecond=0)
    from app.models.application import Application
    apps = (
        db.query(Application.created_at)
        .filter(Application.user_id == current_user.id, Application.created_at >= start_7)
        .all()
    )
    # Group by UTC day in Python for cross-DB compatibility
    from collections import Counter
    counts: Counter[str] = Counter()
    for (dt,) in apps:
        if not isinstance(dt, datetime):
            continue
        day = dt.astimezone(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        counts[day.isoformat()] += 1
    # Build last 7 days list in order
    history = []
    for i in range(7, 0, -1):
        d = (datetime.now(timezone.utc) - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
        history.append({"date": d.isoformat(), "applied": int(counts.get(d.isoformat(), 0))})

    return {
        "plan": plan_code,
        "limits": limits,
        "usage": {
            "ai_tokens_today": int(tokens_used),
            "emails_today": int(emails_sent),
            "fetches_today": int(fetches_started),
        },
        "history": history,
    }
