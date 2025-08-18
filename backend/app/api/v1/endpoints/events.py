from __future__ import annotations
from typing import AsyncIterator
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import asyncio
import json

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.telemetry import Event

router = APIRouter()


async def event_generator(db: Session, user_id: int) -> AsyncIterator[bytes]:
    last_id: int | None = None
    # Initial heartbeat
    yield b"event: open\ndata: {\"status\": \"ok\"}\n\n"
    while True:
        # poll for new events
        q = db.query(Event).filter(Event.user_id == user_id)
        if last_id is not None:
            q = q.filter(Event.id > last_id)
        rows = q.order_by(Event.id.asc()).limit(100).all()
        for ev in rows:
            payload = {
                "id": ev.id,
                "type": ev.event_type,
                "level": ev.event_level,
                "source": ev.event_source,
                "data": ev.event_data,
                "created_at": str(ev.created_at),
            }
            yield f"data: {json.dumps(payload)}\n\n".encode()
            last_id = ev.id
        await asyncio.sleep(1.0)


@router.get("/stream")
async def stream_events(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    return StreamingResponse(event_generator(db, current_user.id), media_type="text/event-stream")
