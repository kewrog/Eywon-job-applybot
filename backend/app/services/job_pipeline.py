"""
Job Pipeline Service

Orchestrates the complete job processing pipeline:
1. Fetch jobs from various sources
2. Filter jobs based on user criteria
3. Deduplicate jobs across sources
4. Create clean job records
"""

import json
import logging
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.models.job import SavedSearch, JobRaw, JobClean
from app.models.telemetry import Event
from app.services.job_fetcher import JobFetcher
from app.services.job_filter import JobFilter
from app.services.job_deduplicator import JobDeduplicator

logger = logging.getLogger(__name__)


class JobPipeline:
    """Main pipeline for processing jobs."""

    def __init__(self, db: Session):
        self.db = db
        self.filter_service = JobFilter(db)
        self.deduplicator = JobDeduplicator(db)

    async def process_search(self, search: SavedSearch) -> Dict[str, Any]:
        """Process a single saved search through the complete pipeline."""
        logger.info("Starting job pipeline for search: id=%s name=%s", search.id, search.name)

        # Log pipeline start
        start_event = Event(
            user_id=search.user_id,
            event_type="job_pipeline_started",
            event_level="info",
            event_source="job_pipeline",
            event_data=json.dumps({
                "search_id": search.id,
                "search_name": search.name,
            }),
            search_id=search.id,
        )
        self.db.add(start_event)
        self.db.commit()

        try:
            raw_jobs = await self._fetch_jobs(search)
            filtered_jobs = self._filter_jobs(raw_jobs, search)
            deduplicated_jobs = self._deduplicate_jobs(filtered_jobs)
            clean_jobs = self._create_clean_jobs(deduplicated_jobs)

            completion_event = Event(
                user_id=search.user_id,
                event_type="job_pipeline_completed",
                event_level="info",
                event_source="job_pipeline",
                event_data=json.dumps({
                    "search_id": search.id,
                    "raw_jobs": len(raw_jobs),
                    "filtered_jobs": len(filtered_jobs),
                    "deduplicated_jobs": len(deduplicated_jobs),
                    "clean_jobs": len(clean_jobs),
                }),
                search_id=search.id,
            )
            self.db.add(completion_event)
            self.db.commit()

            logger.info(
                "Job pipeline completed: search_id=%s raw=%s filtered=%s deduped=%s clean=%s",
                search.id,
                len(raw_jobs),
                len(filtered_jobs),
                len(deduplicated_jobs),
                len(clean_jobs),
            )

            return {
                "search_id": search.id,
                "raw_jobs": len(raw_jobs),
                "filtered_jobs": len(filtered_jobs),
                "deduplicated_jobs": len(deduplicated_jobs),
                "clean_jobs": len(clean_jobs),
                "clean_job_ids": [job.id for job in clean_jobs],
            }

        except Exception as e:
            logger.error("Job pipeline failed for search_id=%s: %s", search.id, str(e))

            error_event = Event(
                user_id=search.user_id,
                event_type="job_pipeline_error",
                event_level="error",
                event_source="job_pipeline",
                event_data=json.dumps({
                    "search_id": search.id,
                    "error": str(e),
                }),
                search_id=search.id,
            )
            self.db.add(error_event)
            self.db.commit()
            raise

    async def process_user_searches(self, user_id: int) -> Dict[str, Any]:
        """Process all active searches for a user."""
        logger.info("Processing all searches for user_id=%s", user_id)

        searches = (
            self.db.query(SavedSearch)
            .filter(SavedSearch.user_id == user_id, SavedSearch.is_active == True)
            .all()
        )

        if not searches:
            logger.info("No active searches found for user_id=%s", user_id)
            return {"user_id": user_id, "searches_processed": 0, "total_clean_jobs": 0}

        total_clean_jobs = 0
        search_results: List[Dict[str, Any]] = []

        for search in searches:
            try:
                result = await self.process_search(search)
                search_results.append(result)
                total_clean_jobs += result["clean_jobs"]
            except Exception as e:
                logger.error("Failed to process search %s: %s", search.id, str(e))
                search_results.append({"search_id": search.id, "error": str(e)})

        logger.info(
            "Completed processing all user searches: user_id=%s processed=%s total_clean=%s",
            user_id,
            len(searches),
            total_clean_jobs,
        )

        return {
            "user_id": user_id,
            "searches_processed": len(searches),
            "total_clean_jobs": total_clean_jobs,
            "search_results": search_results,
        }

    async def _fetch_jobs(self, search: SavedSearch) -> List[JobRaw]:
        """Fetch jobs for a search."""
        logger.info("Fetching jobs for search_id=%s", search.id)
        async with JobFetcher(self.db) as fetcher:
            job_data = await fetcher.fetch_jobs_for_search(search)

        raw_jobs: List[JobRaw] = []
        for job_dict in job_data:
            if isinstance(job_dict, JobRaw):
                raw_jobs.append(job_dict)
            else:
                raw_job = JobRaw(
                    source=job_dict["source"],
                    source_url=job_dict["url"],
                    title=job_dict["title"],
                    company=job_dict["company"],
                    location=job_dict.get("location", ""),
                    description=job_dict.get("description", ""),
                    raw_html=job_dict.get("raw_html", ""),
                    posted_date=job_dict.get("posted_date"),
                    salary_range=job_dict.get("salary_range"),
                    job_type=job_dict.get("job_type"),
                    remote_option=job_dict.get("remote_option"),
                    visa_sponsorship=job_dict.get("visa_sponsorship"),
                    scraped_at=datetime.now(timezone.utc),
                )
                self.db.add(raw_job)
                raw_jobs.append(raw_job)

        self.db.commit()
        logger.info("Job fetching completed: search_id=%s jobs=%s", search.id, len(raw_jobs))
        return raw_jobs

    def _filter_jobs(self, jobs: List[JobRaw], search: SavedSearch) -> List[JobRaw]:
        """Filter jobs based on search criteria."""
        logger.info("Filtering jobs: search_id=%s total=%s", search.id, len(jobs))
        filtered_jobs = self.filter_service.filter_jobs(jobs, search)
        logger.info(
            "Job filtering completed: search_id=%s original=%s filtered=%s",
            search.id,
            len(jobs),
            len(filtered_jobs),
        )
        return filtered_jobs

    def _deduplicate_jobs(self, jobs: List[JobRaw]) -> List[JobRaw]:
        """Deduplicate jobs."""
        logger.info("Deduplicating jobs: total=%s", len(jobs))
        deduplicated_jobs = self.deduplicator.deduplicate_jobs(jobs)
        logger.info(
            "Job deduplication completed: original=%s deduped=%s",
            len(jobs),
            len(deduplicated_jobs),
        )
        return deduplicated_jobs

    def _create_clean_jobs(self, raw_jobs: List[JobRaw]) -> List[JobClean]:
        """Create clean job records from raw jobs."""
        logger.info("Creating clean job records: raw=%s", len(raw_jobs))
        clean_jobs = self.deduplicator.create_clean_jobs(raw_jobs)
        logger.info("Clean job records created: clean=%s", len(clean_jobs))
        return clean_jobs


async def process_search_pipeline(db: Session, search: SavedSearch) -> Dict[str, Any]:
    """Process a single search through the complete pipeline."""
    pipeline = JobPipeline(db)
    return await pipeline.process_search(search)


async def process_user_pipeline(db: Session, user_id: int) -> Dict[str, Any]:
    """Process all searches for a user through the complete pipeline."""
    pipeline = JobPipeline(db)
    return await pipeline.process_user_searches(user_id)


def get_recent_jobs(db: Session, user_id: int, limit: int = 50) -> List[JobClean]:
    """Get recent clean jobs for a user."""
    jobs = (
        db.query(JobClean)
        .filter(JobClean.created_at.isnot(None))
        .order_by(JobClean.created_at.desc())
        .limit(limit)
        .all()
    )
    return jobs


def get_jobs_by_search(db: Session, search_id: int) -> List[JobClean]:
    """Get clean jobs for a specific search."""
    from app.models.job import SavedSearch as SavedSearchModel

    search = db.query(SavedSearchModel).filter(SavedSearchModel.id == search_id).first()
    if not search:
        return []

    jobs = (
        db.query(JobClean)
        .filter(JobClean.created_at >= search.updated_at)
        .order_by(JobClean.created_at.desc())
        .all()
    )
    return jobs

