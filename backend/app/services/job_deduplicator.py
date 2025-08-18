"""
Job Deduplicator Service

Handles deduplication of job postings across different sources:
- Title similarity matching
- Company matching
- Location matching
- URL similarity
- Content-based deduplication
"""

import json
import re
import hashlib
import structlog
from typing import List, Dict, Any, Set, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from difflib import SequenceMatcher
from datetime import datetime, timedelta, timezone

from app.models.job import JobRaw, JobClean
from app.models.telemetry import Event

logger = structlog.get_logger()


class JobDeduplicator:
    """Service for deduplicating job postings."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def deduplicate_jobs(self, jobs: List[JobRaw]) -> List[JobRaw]:
        """Deduplicate a list of job postings."""
        logger.info("Starting job deduplication", total_jobs=len(jobs))
        
        if len(jobs) <= 1:
            return jobs
        
        # Group jobs by company for more efficient deduplication
        jobs_by_company = self._group_jobs_by_company(jobs)
        
        deduplicated_jobs = []
        duplicates_found = 0
        
        for company, company_jobs in jobs_by_company.items():
            if len(company_jobs) == 1:
                deduplicated_jobs.extend(company_jobs)
                continue
            
            # Deduplicate within company
            company_deduplicated, company_duplicates = self._deduplicate_company_jobs(company_jobs)
            deduplicated_jobs.extend(company_deduplicated)
            duplicates_found += company_duplicates
        
        # Cross-company deduplication for similar titles
        final_deduplicated, cross_duplicates = self._cross_company_deduplication(deduplicated_jobs)
        duplicates_found += cross_duplicates
        
        # Log deduplication results
        logger.info("Job deduplication completed", 
                   original_count=len(jobs),
                   final_count=len(final_deduplicated),
                   duplicates_removed=duplicates_found)
        
        return final_deduplicated
    
    def _group_jobs_by_company(self, jobs: List[JobRaw]) -> Dict[str, List[JobRaw]]:
        """Group jobs by company name."""
        grouped = {}
        
        for job in jobs:
            company = self._normalize_company_name(job.company or "")
            if company not in grouped:
                grouped[company] = []
            grouped[company].append(job)
        
        return grouped
    
    def _normalize_company_name(self, company: str) -> str:
        """Normalize company name for comparison."""
        # Remove common suffixes and prefixes
        company = company.lower().strip()
        
        # Remove common suffixes
        suffixes = [
            " inc", " corp", " llc", " ltd", " company", " co", " & co",
            " technologies", " tech", " software", " systems", " solutions"
        ]
        
        for suffix in suffixes:
            if company.endswith(suffix):
                company = company[:-len(suffix)]
        
        # Remove common prefixes
        prefixes = ["the "]
        for prefix in prefixes:
            if company.startswith(prefix):
                company = company[len(prefix):]
        
        return company.strip()
    
    def _deduplicate_company_jobs(self, jobs: List[JobRaw]) -> Tuple[List[JobRaw], int]:
        """Deduplicate jobs within the same company."""
        if len(jobs) <= 1:
            return jobs, 0
        
        # Sort by source priority (some sources are more reliable)
        source_priority = {
            "linkedin": 1,
            "indeed": 2,
            "greenhouse": 3,
            "lever": 4,
            "company_site": 5
        }
        
        jobs.sort(key=lambda x: source_priority.get(x.source, 999))
        
        deduplicated = []
        duplicates = 0
        
        for i, job in enumerate(jobs):
            is_duplicate = False
            
            # Check against already accepted jobs
            for accepted_job in deduplicated:
                if self._are_jobs_duplicates(job, accepted_job):
                    is_duplicate = True
                    duplicates += 1
                    logger.debug(f"Duplicate found: {job.title} at {job.company}")
                    break
            
            if not is_duplicate:
                deduplicated.append(job)
        
        return deduplicated, duplicates
    
    def _cross_company_deduplication(self, jobs: List[JobRaw]) -> Tuple[List[JobRaw], int]:
        """Deduplicate jobs across different companies (for similar titles)."""
        if len(jobs) <= 1:
            return jobs, 0
        
        # Group by normalized title
        title_groups = {}
        
        for job in jobs:
            normalized_title = self._normalize_job_title(job.title or "")
            if normalized_title not in title_groups:
                title_groups[normalized_title] = []
            title_groups[normalized_title].append(job)
        
        deduplicated = []
        duplicates = 0
        
        for title, title_jobs in title_groups.items():
            if len(title_jobs) == 1:
                deduplicated.extend(title_jobs)
                continue
            
            # For multiple jobs with same title, check if they're at same company
            company_groups = {}
            for job in title_jobs:
                company = self._normalize_company_name(job.company or "")
                if company not in company_groups:
                    company_groups[company] = []
                company_groups[company].append(job)
            
            # If same company, deduplicate within company
            for company, company_jobs in company_groups.items():
                if len(company_jobs) > 1:
                    company_deduplicated, company_duplicates = self._deduplicate_company_jobs(company_jobs)
                    deduplicated.extend(company_deduplicated)
                    duplicates += company_duplicates
                else:
                    deduplicated.extend(company_jobs)
        
        return deduplicated, duplicates
    
    def _are_jobs_duplicates(self, job1: JobRaw, job2: JobRaw) -> bool:
        """Check if two jobs are duplicates."""
        # Check URL similarity first (fastest)
        if self._urls_are_similar(job1.source_url, job2.source_url):
            return True
        
        # Check title similarity
        if not self._titles_are_similar(job1.title, job2.title):
            return False
        
        # Check company similarity
        if not self._companies_are_similar(job1.company, job2.company):
            return False
        
        # Check location similarity
        if not self._locations_are_similar(job1.location, job2.location):
            return False
        
        # If all basic checks pass, do a more detailed comparison
        return self._detailed_comparison(job1, job2)
    
    def _urls_are_similar(self, url1: str, url2: str) -> bool:
        """Check if URLs are similar (same job posting)."""
        if not url1 or not url2:
            return False
        
        # Extract job IDs from URLs
        job_id1 = self._extract_job_id(url1)
        job_id2 = self._extract_job_id(url2)
        
        if job_id1 and job_id2 and job_id1 == job_id2:
            return True
        
        # Check if URLs are very similar
        similarity = SequenceMatcher(None, url1, url2).ratio()
        return similarity > 0.9
    
    def _extract_job_id(self, url: str) -> str:
        """Extract job ID from various URL formats."""
        # LinkedIn: https://www.linkedin.com/jobs/view/123456789
        linkedin_match = re.search(r'/jobs/view/(\d+)', url)
        if linkedin_match:
            return linkedin_match.group(1)
        
        # Indeed: https://www.indeed.com/viewjob?jk=abc123
        indeed_match = re.search(r'jk=([a-zA-Z0-9]+)', url)
        if indeed_match:
            return indeed_match.group(1)
        
        # Greenhouse: https://boards.greenhouse.io/company/jobs/123456
        greenhouse_match = re.search(r'/jobs/(\d+)', url)
        if greenhouse_match:
            return greenhouse_match.group(1)
        
        return ""
    
    def _titles_are_similar(self, title1: str, title2: str) -> bool:
        """Check if job titles are similar."""
        if not title1 or not title2:
            return False
        
        normalized1 = self._normalize_job_title(title1)
        normalized2 = self._normalize_job_title(title2)
        
        # Exact match after normalization
        if normalized1 == normalized2:
            return True
        
        # High similarity
        similarity = SequenceMatcher(None, normalized1, normalized2).ratio()
        return similarity > 0.8
    
    def _normalize_job_title(self, title: str) -> str:
        """Normalize job title for comparison."""
        title = title.lower().strip()
        
        # Remove common prefixes/suffixes
        prefixes = ["senior ", "junior ", "lead ", "principal ", "staff "]
        suffixes = [" engineer", " developer", " programmer", " specialist"]
        
        for prefix in prefixes:
            if title.startswith(prefix):
                title = title[len(prefix):]
        
        for suffix in suffixes:
            if title.endswith(suffix):
                title = title[:-len(suffix)]
        
        # Remove punctuation and extra spaces
        title = re.sub(r'[^\w\s]', ' ', title)
        title = re.sub(r'\s+', ' ', title).strip()
        
        return title
    
    def _companies_are_similar(self, company1: str, company2: str) -> bool:
        """Check if company names are similar."""
        if not company1 or not company2:
            return False
        
        normalized1 = self._normalize_company_name(company1)
        normalized2 = self._normalize_company_name(company2)
        
        # Exact match after normalization
        if normalized1 == normalized2:
            return True
        
        # High similarity
        similarity = SequenceMatcher(None, normalized1, normalized2).ratio()
        return similarity > 0.7
    
    def _locations_are_similar(self, location1: str, location2: str) -> bool:
        """Check if locations are similar."""
        if not location1 or not location2:
            return True  # If one is missing, don't exclude based on location
        
        location1_lower = location1.lower().strip()
        location2_lower = location2.lower().strip()
        
        # Exact match
        if location1_lower == location2_lower:
            return True
        
        # Check for remote/hybrid variations
        remote_indicators = ["remote", "work from home", "wfh", "virtual"]
        is_remote1 = any(indicator in location1_lower for indicator in remote_indicators)
        is_remote2 = any(indicator in location2_lower for indicator in remote_indicators)
        
        if is_remote1 and is_remote2:
            return True
        
        # Check for same city/state
        if self._extract_city_state(location1_lower) == self._extract_city_state(location2_lower):
            return True
        
        # High similarity
        similarity = SequenceMatcher(None, location1_lower, location2_lower).ratio()
        return similarity > 0.8
    
    def _extract_city_state(self, location: str) -> str:
        """Extract city and state from location string."""
        # Common patterns: "City, State", "City, ST", "City State"
        patterns = [
            r'([^,]+),\s*([A-Z]{2})',  # City, ST
            r'([^,]+),\s*([A-Za-z\s]+)',  # City, State
            r'([^,]+)\s+([A-Z]{2})',  # City ST
        ]
        
        for pattern in patterns:
            match = re.search(pattern, location)
            if match:
                return f"{match.group(1).strip()}, {match.group(2).strip()}"
        
        return location
    
    def _detailed_comparison(self, job1: JobRaw, job2: JobRaw) -> bool:
        """Perform detailed comparison of two jobs."""
        # Compare descriptions if available
        if job1.description and job2.description:
            desc1 = self._normalize_description(job1.description)
            desc2 = self._normalize_description(job2.description)
            
            # If descriptions are very similar, likely same job
            similarity = SequenceMatcher(None, desc1, desc2).ratio()
            if similarity > 0.9:
                return True
        
        # Compare other fields
        if job1.salary_range and job2.salary_range:
            if job1.salary_range == job2.salary_range:
                return True
        
        if job1.job_type and job2.job_type:
            if job1.job_type.lower() == job2.job_type.lower():
                return True
        
        # If we get here, they're probably not duplicates
        return False
    
    def _normalize_description(self, description: str) -> str:
        """Normalize job description for comparison."""
        # Remove HTML tags
        description = re.sub(r'<[^>]+>', '', description)
        
        # Remove extra whitespace
        description = re.sub(r'\s+', ' ', description)
        
        # Convert to lowercase
        description = description.lower().strip()
        
        # Remove common boilerplate text
        boilerplate = [
            "about the company", "about us", "we are", "our company",
            "equal opportunity employer", "eoe", "diversity", "inclusion"
        ]
        
        for phrase in boilerplate:
            description = description.replace(phrase, "")
        
        return description.strip()
    
    def create_clean_jobs(self, raw_jobs: List[JobRaw]) -> List[JobClean]:
        """Create clean job records from raw jobs."""
        logger.info("Creating clean job records", raw_count=len(raw_jobs))
        
        clean_jobs = []
        
        for raw_job in raw_jobs:
            clean_job = JobClean(
                job_raw_id=raw_job.id,
                title=raw_job.title or "",
                company=raw_job.company or "",
                location=raw_job.location or "",
                description=raw_job.description or "",
                application_url=raw_job.source_url,
                posted_date=raw_job.posted_date,
                salary_range=raw_job.salary_range,
                job_type=raw_job.job_type,
                remote_option=raw_job.remote_option,
                visa_sponsorship=raw_job.visa_sponsorship,
                created_at=datetime.now(timezone.utc)
            )
            
            self.db.add(clean_job)
            clean_jobs.append(clean_job)
        
        self.db.commit()
        
        logger.info("Clean job records created", clean_count=len(clean_jobs))
        return clean_jobs


def deduplicate_jobs(db: Session, jobs: List[JobRaw]) -> List[JobRaw]:
    """Deduplicate a list of job postings."""
    deduplicator = JobDeduplicator(db)
    return deduplicator.deduplicate_jobs(jobs)


def create_clean_jobs_from_raw(db: Session, raw_jobs: List[JobRaw]) -> List[JobClean]:
    """Create clean job records from raw jobs."""
    deduplicator = JobDeduplicator(db)
    return deduplicator.create_clean_jobs(raw_jobs)

