from __future__ import annotations
from datetime import datetime, time, timedelta
from typing import Optional
import asyncio

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.services.job_pipeline import JobPipeline
from app.models.job import SavedSearch


class JobScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler(timezone=settings.SCHEDULER_TIMEZONE)

    def start(self):
        if not self.scheduler.running:
            self.scheduler.start()
        # Run every DEFAULT_SEARCH_INTERVAL seconds
        self.scheduler.add_job(self.run_saved_searches, IntervalTrigger(seconds=settings.DEFAULT_SEARCH_INTERVAL))

    def shutdown(self):
        if self.scheduler.running:
            self.scheduler.shutdown()

    async def run_saved_searches(self):
        if not self._within_window():
            return
        async def _run():
            db: Session = SessionLocal()
            try:
                # For simplicity, process all users' active searches
                searches = db.query(SavedSearch).filter(SavedSearch.is_active == True).all()
                pipeline = JobPipeline(db)
                processed = 0
                for s in searches:
                    if processed >= settings.MAX_DAILY_SCRAPES:
                        break
                    try:
                        await pipeline.process_search(s)
                        processed += 1
                    except Exception:
                        continue
            finally:
                db.close()
        await _run()

    def _within_window(self) -> bool:
        # Simple window 08:00–18:00 local time
        now = datetime.now()
        start = time(8, 0)
        end = time(18, 0)
        return start <= now.time() <= end

