from typing import Any, List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.session import SessionToken

router = APIRouter()


@router.get("/", response_model=List[dict])
def list_sessions(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
) -> Any:
    sessions = db.query(SessionToken).filter(SessionToken.user_id == current_user.id).order_by(SessionToken.last_seen_at.desc()).offset(skip).limit(limit).all()
    out = []
    for s in sessions:
        out.append({
            "id": s.id,
            "token_id": s.token_id,
            "device": s.device,
            "ip_address": s.ip_address,
            "user_agent": s.user_agent,
            "is_active": bool(s.is_active),
            "created_at": s.created_at.isoformat() if s.created_at else None,
            "last_seen_at": s.last_seen_at.isoformat() if s.last_seen_at else None,
        })
    return out


@router.post("/{session_id}/revoke")
def revoke_session(
    session_id: int,
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    s = db.query(SessionToken).filter(SessionToken.id == session_id, SessionToken.user_id == current_user.id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Session not found")
    s.is_active = False
    s.last_seen_at = datetime.now(timezone.utc)
    db.add(s)
    db.commit()
    return {"revoked": True}
