"""
Job Fetcher Service

Handles fetching job postings from various sources including:
- LinkedIn
- Indeed
- Greenhouse
- Lever
- Company career sites
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from app.models.job import SavedSearch, JobRaw
from app.models.telemetry import Event
from app.core.config import settings

logger = logging.getLogger(__name__)


class JobFetcher:
    """Service for fetching jobs from various sources."""
    
    def __init__(self, db: Session):
        self.db = db
        self.browser = None  # type: ignore[assignment]
        self.page = None  # type: ignore[assignment]
        
    async def __aenter__(self):
        """Async context manager entry."""
        if getattr(settings, "FETCHER_MODE", "mock").lower() == "mock":
            # No browser required in mock mode
            return self
        # Lazy import to avoid dependency in mock/minimal mode
        from playwright.async_api import async_playwright
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=settings.PLAYWRIGHT_HEADLESS,
            args=['--no-sandbox', '--disable-dev-shm-usage']
        )
        self.page = await self.browser.new_page()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if getattr(settings, "FETCHER_MODE", "mock").lower() == "mock":
            return
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
    
    async def fetch_jobs_for_search(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs for a specific saved search."""
        logger.info("Starting job fetch: search_id=%s search_name=%s", search.id, search.name)

        # Log the fetch event
        event = Event(
            user_id=search.user_id,
            event_type="job_fetch_started",
            event_level="info",
            event_source="job_fetcher",
            event_data=json.dumps(
                {
                    "search_id": search.id,
                    "search_name": search.name,
                    "sources": search.sources,
                }
            ),
            search_id=search.id,
        )
        self.db.add(event)
        self.db.commit()

        all_jobs: List[Dict[str, Any]] = []
        sources = json.loads(search.sources) if search.sources else ["linkedin", "indeed"]

        # Mock mode for local/dev to enable end-to-end without live scraping
        if getattr(settings, "FETCHER_MODE", "mock").lower() == "mock":
            logger.info("Using mock job fetcher mode")
            keywords = json.loads(search.keywords) if search.keywords else ["Software Engineer"]
            kwords = ", ".join(keywords)
            mock_jobs = [
                {
                    "source": "mock",
                    "url": f"https://example.com/jobs/{i}",
                    "title": f"{kwords} #{i}",
                    "company": c,
                    "location": l,
                    "description": f"We are hiring a {kwords}. Experience with Python, APIs, and cloud is a plus.",
                    "posted_date": None,
                    "salary_range": None,
                    "job_type": "full-time",
                    "remote_option": "remote",
                    "visa_sponsorship": False,
                }
                for i, (c, l) in enumerate(
                    [
                        ("Acme Corp", "Remote"),
                        ("Globex", "San Francisco, CA"),
                        ("Initech", "New York, NY"),
                        ("Umbrella", "Austin, TX"),
                    ],
                    start=1,
                )
            ]
            all_jobs.extend(mock_jobs)
        else:
            for source in sources:
                try:
                    jobs = await self._fetch_from_source(source, search)
                    all_jobs.extend(jobs)
                    logger.info("Fetched %s jobs from %s", len(jobs), source)
                except Exception as e:
                    logger.error("Error fetching from %s: %s", source, str(e))
                    # Log the error event
                    error_event = Event(
                        user_id=search.user_id,
                        event_type="job_fetch_error",
                        event_level="error",
                        event_source="job_fetcher",
                        event_data=json.dumps(
                            {"source": source, "error": str(e), "search_id": search.id}
                        ),
                        search_id=search.id,
                    )
                    self.db.add(error_event)
                    self.db.commit()

        # Log completion event
        completion_event = Event(
            user_id=search.user_id,
            event_type="job_fetch_completed",
            event_level="info",
            event_source="job_fetcher",
            event_data=json.dumps(
                {
                    "search_id": search.id,
                    "total_jobs_fetched": len(all_jobs),
                    "sources": sources
                    if getattr(settings, "FETCHER_MODE", "mock").lower() != "mock"
                    else ["mock"],
                }
            ),
            search_id=search.id,
        )
        self.db.add(completion_event)
        self.db.commit()

        logger.info("Job fetch completed: total_jobs=%s", len(all_jobs))
        return all_jobs
    
    async def _fetch_from_source(self, source: str, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from a specific source."""
        if source == "linkedin":
            return await self._fetch_from_linkedin(search)
        elif source == "indeed":
            return await self._fetch_from_indeed(search)
        elif source == "greenhouse":
            return await self._fetch_from_greenhouse(search)
        elif source == "lever":
            return await self._fetch_from_lever(search)
        elif source == "workday":
            return await self._fetch_from_workday(search)
        elif source == "ashby":
            return await self._fetch_from_ashby(search)
        elif source == "smartrecruiters":
            return await self._fetch_from_smartrecruiters(search)
        elif source == "taleo":
            return await self._fetch_from_taleo(search)
        else:
            logger.warning(f"Unknown source: {source}")
            return []

    async def _fetch_from_workday(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from Workday-hosted career pages for configured companies.

        Uses WORKDAY_COMPANIES (csv) of subdomains, e.g., 'adobe,autodesk'.
        Best-effort HTML scraping (public pages); Workday structures vary by tenant.
        """
        companies_csv = getattr(settings, "WORKDAY_COMPANIES", None)
        if not companies_csv:
            logger.info("No WORKDAY_COMPANIES configured")
            return []
        companies = [c.strip() for c in companies_csv.split(",") if c.strip()]
        kw = set(json.loads(search.keywords) if search.keywords else [])
        results: List[Dict[str, Any]] = []
        for comp in companies:
            try:
                # Common public listing pattern (may vary)
                url = f"https://{comp}.wd1.myworkdayjobs.com/en-US/"
                await self.page.goto(url, wait_until="domcontentloaded")
                # Try to query generic job card anchors
                jobs = await self.page.evaluate(
                    """
                    () => {
                      const anchors = Array.from(document.querySelectorAll('a[href*="/job/"]'));
                      return anchors.slice(0, 100).map(a => ({ url: a.href, title: a.textContent?.trim() || '' }));
                    }
                    """
                )
                for j in jobs:
                    try:
                        await self.page.goto(j["url"], wait_until="domcontentloaded")
                        desc = await self.page.evaluate(
                            "() => (document.querySelector('main') || document.body).innerText"
                        )
                        if kw and not any(k.lower() in (desc or '').lower() for k in kw):
                            continue
                        results.append(
                            {
                                "source": "workday",
                                "url": j["url"],
                                "title": j.get("title") or "",
                                "company": comp,
                                "location": None,
                                "description": desc,
                            }
                        )
                    except Exception:
                        continue
            except Exception as e:
                logger.warning("Workday fetch error for %s: %s", comp, str(e))
        return results

    async def _fetch_from_smartrecruiters(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from SmartRecruiters-hosted career pages for configured companies.

        Uses SMARTRECRUITERS_COMPANIES (csv) of company slugs, e.g., 'spotify,bolt'.
        Tries public JSON endpoints and falls back to DOM scraping.
        """
        companies_csv = getattr(settings, "SMARTRECRUITERS_COMPANIES", None)
        if not companies_csv:
            logger.info("No SMARTRECRUITERS_COMPANIES configured")
            return []
        companies = [c.strip() for c in companies_csv.split(",") if c.strip()]
        import httpx
        kw = set(json.loads(search.keywords) if search.keywords else [])
        results: List[Dict[str, Any]] = []
        async with httpx.AsyncClient(timeout=15) as client:
            for comp in companies:
                try:
                    # Try public API: https://api.smartrecruiters.com/v1/companies/{comp}/postings
                    url = f"https://api.smartrecruiters.com/v1/companies/{comp}/postings"
                    r = await client.get(url)
                    if r.status_code == 200:
                        data = r.json()
                        postings = data.get("content", []) if isinstance(data, dict) else []
                        for p in postings[:100]:
                            title = (p.get("name") or "").strip()
                            job_url = (p.get("ref") or {}).get("jobAd") or (p.get("ref") or {}).get("landingPage") or ""
                            location = None
                            try:
                                loc = p.get("location", {})
                                location = ", ".join(filter(None, [loc.get("city"), loc.get("region"), loc.get("country")])) or None
                            except Exception:
                                location = None
                            # Optional detail fetch
                            text = title
                            if job_url:
                                try:
                                    d = await client.get(job_url)
                                    if d.status_code == 200:
                                        html = d.text
                                        # crude keyword filter on HTML
                                        text = html
                                except Exception:
                                    pass
                            if kw and not any(k.lower() in (text or '').lower() for k in kw):
                                continue
                            results.append({
                                "source": "smartrecruiters",
                                "url": job_url,
                                "title": title,
                                "company": comp,
                                "location": location,
                                "description": text,
                            })
                        continue
                    # Fallback: scrape board
                    try:
                        board = f"https://careers.smartrecruiters.com/{comp}"
                        await self.page.goto(board, wait_until="networkidle")
                        jobs = await self.page.evaluate(
                            """
                            () => Array.from(document.querySelectorAll('a[href*="/job/"], a[href*="/positions/"]')).slice(0,100).map(a=>({
                              url: a.href,
                              title: a.textContent?.trim() || ''
                            }))
                            """
                        )
                        for j in jobs:
                            try:
                                await self.page.goto(j["url"], wait_until="domcontentloaded")
                                desc = await self.page.evaluate('() => (document.querySelector("main") || document.body).innerText')
                                if kw and not any(k.lower() in (desc or '').lower() for k in kw):
                                    continue
                                results.append({
                                    "source": "smartrecruiters",
                                    "url": j["url"],
                                    "title": j.get("title") or "",
                                    "company": comp,
                                    "location": None,
                                    "description": desc,
                                })
                            except Exception:
                                continue
                    except Exception:
                        pass
                except Exception as e:
                    logger.warning("SmartRecruiters fetch error for %s: %s", comp, str(e))
        return results

    async def _fetch_from_taleo(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from Taleo-hosted career portals for configured companies.

        Uses TALEO_COMPANIES (csv) of hostnames or slugs; Taleo instances vary widely.
        We attempt a generic pattern and filter by keywords.
        """
        companies_csv = getattr(settings, "TALEO_COMPANIES", None)
        if not companies_csv:
            logger.info("No TALEO_COMPANIES configured")
            return []
        companies = [c.strip() for c in companies_csv.split(",") if c.strip()]
        kw = set(json.loads(search.keywords) if search.keywords else [])
        results: List[Dict[str, Any]] = []
        for comp in companies:
            try:
                # Common public path (varies a lot): https://{comp}.taleo.net/careersection/ + listings
                base = f"https://{comp}.taleo.net"
                await self.page.goto(base, wait_until="domcontentloaded")
                # crawl a few anchors that look like job postings
                jobs = await self.page.evaluate(
                    """
                    () => Array.from(document.querySelectorAll('a[href*="/jobdetail"], a[href*="/jobsearch"], a[href*="/job/"], a[href*="/careersection/"]')).slice(0,50).map(a => ({
                      url: a.href,
                      title: a.textContent?.trim() || ''
                    }))
                    """
                )
                for j in jobs:
                    try:
                        await self.page.goto(j["url"], wait_until="domcontentloaded")
                        desc = await self.page.evaluate('() => (document.querySelector("main, #content, #pageContent") || document.body).innerText')
                        if kw and not any(k.lower() in (desc or '').lower() for k in kw):
                            continue
                        results.append({
                            "source": "taleo",
                            "url": j["url"],
                            "title": j.get("title") or "",
                            "company": comp,
                            "location": None,
                            "description": desc,
                        })
                    except Exception:
                        continue
            except Exception as e:
                logger.warning("Taleo fetch error for %s: %s", comp, str(e))
        return results

    async def _fetch_from_ashby(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from Ashby-hosted boards for configured companies.

        Uses ASHBY_COMPANIES (csv) of board slugs, e.g., 'linear,veepee'.
        """
        companies_csv = getattr(settings, "ASHBY_COMPANIES", None)
        if not companies_csv:
            logger.info("No ASHBY_COMPANIES configured")
            return []
        companies = [c.strip() for c in companies_csv.split(",") if c.strip()]
        kw = set(json.loads(search.keywords) if search.keywords else [])
        results: List[Dict[str, Any]] = []
        for comp in companies:
            try:
                board = f"https://jobs.ashbyhq.com/{comp}"
                await self.page.goto(board, wait_until="networkidle")
                jobs = await self.page.evaluate(
                    """
                    () => Array.from(document.querySelectorAll('a[href*="/jobs/"]')).slice(0, 100).map(a => ({
                      url: a.href,
                      title: a.textContent?.trim() || ''
                    }))
                    """
                )
                for j in jobs:
                    try:
                        await self.page.goto(j["url"], wait_until="networkidle")
                        desc = await self.page.evaluate(
                            '() => (document.querySelector("[data-testid=\\"job-posting-content\\"]") || document.body).innerText'
                        )
                        if kw and not any(k.lower() in (desc or '').lower() for k in kw):
                            continue
                        results.append({
                            "source": "ashby",
                            "url": j["url"],
                            "title": j.get("title") or "",
                            "company": comp,
                            "location": None,
                            "description": desc,
                        })
                    except Exception:
                        continue
            except Exception as e:
                logger.warning("Ashby fetch error for %s: %s", comp, str(e))
        return results
    
    async def _fetch_from_linkedin(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from LinkedIn."""
        keywords = json.loads(search.keywords) if search.keywords else []
        location = search.location or ""
        
        # Build LinkedIn search URL
        search_query = " ".join(keywords) if keywords else "software engineer"
        search_url = f"https://www.linkedin.com/jobs/search/?keywords={search_query}"
        if location:
            search_url += f"&location={location}"

        logger.info("Fetching from LinkedIn: %s", search_url)
        
        try:
            await self.page.goto(search_url, wait_until="networkidle")
            
            # Wait for job listings to load
            await self.page.wait_for_selector(".job-search-card", timeout=10000)
            
            # Extract job listings
            jobs = await self.page.evaluate("""
                () => {
                    const jobCards = document.querySelectorAll('.job-search-card');
                    return Array.from(jobCards).slice(0, 20).map(card => {
                        const titleElement = card.querySelector('.job-search-card__title');
                        const companyElement = card.querySelector('.job-search-card__subtitle');
                        const locationElement = card.querySelector('.job-search-card__location');
                        const linkElement = card.querySelector('a');
                        
                        return {
                            title: titleElement ? titleElement.textContent.trim() : '',
                            company: companyElement ? companyElement.textContent.trim() : '',
                            location: locationElement ? locationElement.textContent.trim() : '',
                            url: linkElement ? linkElement.href : '',
                            raw_html: card.outerHTML
                        };
                    });
                }
            """)
            
            # Fetch detailed descriptions for each job
            detailed_jobs = []
            for job in jobs[:10]:  # Limit to 10 for performance
                try:
                    await self.page.goto(job["url"], wait_until="networkidle")
                    await asyncio.sleep(1)  # Rate limiting
                    
                    description = await self.page.evaluate("""
                        () => {
                            const descElement = document.querySelector('.description__text');
                            return descElement ? descElement.textContent.trim() : '';
                        }
                    """)
                    
                    job["description"] = description
                    job["source"] = "linkedin"
                    detailed_jobs.append(job)
                    
                except Exception as e:
                    logger.warning("Error fetching job details %s: %s", job["url"], str(e))
                    continue
            
            return detailed_jobs
            
        except Exception as e:
            logger.error("Error fetching from LinkedIn: %s", str(e))
            return []
    
    async def _fetch_from_indeed(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from Indeed."""
        keywords = json.loads(search.keywords) if search.keywords else []
        location = search.location or ""
        
        # Build Indeed search URL
        search_query = " ".join(keywords) if keywords else "software engineer"
        search_url = f"https://www.indeed.com/jobs?q={search_query}"
        if location:
            search_url += f"&l={location}"

        logger.info("Fetching from Indeed: %s", search_url)
        
        try:
            await self.page.goto(search_url, wait_until="networkidle")
            
            # Wait for job listings to load
            await self.page.wait_for_selector("[data-jk]", timeout=10000)
            
            # Extract job listings
            jobs = await self.page.evaluate("""
                () => {
                    const jobCards = document.querySelectorAll('[data-jk]');
                    return Array.from(jobCards).slice(0, 20).map(card => {
                        const titleElement = card.querySelector('h2 a');
                        const companyElement = card.querySelector('[data-testid="company-name"]');
                        const locationElement = card.querySelector('[data-testid="job-location"]');
                        
                        return {
                            title: titleElement ? titleElement.textContent.trim() : '',
                            company: companyElement ? companyElement.textContent.trim() : '',
                            location: locationElement ? locationElement.textContent.trim() : '',
                            url: titleElement ? 'https://www.indeed.com' + titleElement.getAttribute('href') : '',
                            raw_html: card.outerHTML
                        };
                    });
                }
            """)
            
            # Fetch detailed descriptions for each job
            detailed_jobs = []
            for job in jobs[:10]:  # Limit to 10 for performance
                try:
                    await self.page.goto(job["url"], wait_until="networkidle")
                    await asyncio.sleep(1)  # Rate limiting
                    
                    description = await self.page.evaluate("""
                        () => {
                            const descElement = document.querySelector('#jobDescriptionText');
                            return descElement ? descElement.textContent.trim() : '';
                        }
                    """)
                    
                    job["description"] = description
                    job["source"] = "indeed"
                    detailed_jobs.append(job)
                    
                except Exception as e:
                    logger.warning("Error fetching job details %s: %s", job["url"], str(e))
                    continue
            
            return detailed_jobs
            
        except Exception as e:
            logger.error("Error fetching from Indeed: %s", str(e))
            return []
    
    async def _fetch_from_greenhouse(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from Greenhouse public boards for configured companies.

        Uses GREENHOUSE_COMPANIES (csv) of board subdomains, e.g., 'airbnb,openai'.
        Scrapes listing pages with Playwright and pulls details.
        """
        companies_csv = getattr(settings, "GREENHOUSE_COMPANIES", None)
        if not companies_csv:
            logger.info("No GREENHOUSE_COMPANIES configured")
            return []
        companies = [c.strip() for c in companies_csv.split(",") if c.strip()]
        results: List[Dict[str, Any]] = []
        kw = set(json.loads(search.keywords) if search.keywords else [])
        for comp in companies:
            try:
                board_url = f"https://boards.greenhouse.io/{comp}"
                await self.page.goto(board_url, wait_until="networkidle")
                jobs = await self.page.evaluate("""
                    () => Array.from(document.querySelectorAll('div.opening a')).slice(0, 50).map(a => ({
                        url: a.href,
                        title: a.textContent.trim(),
                        company: document.title.replace(/ - Greenhouse$/, '')
                    }))
                """)
                for j in jobs:
                    try:
                        await self.page.goto(j["url"], wait_until="networkidle")
                        desc = await self.page.evaluate("""
                            () => (document.querySelector('.content') || document.body).innerText
                        """)
                        if kw and not any(k.lower() in (desc or '').lower() for k in kw):
                            continue
                        results.append({
                            "source": "greenhouse",
                            "url": j["url"],
                            "title": j["title"],
                            "company": j.get("company") or comp,
                            "location": None,
                            "description": desc,
                        })
                    except Exception:
                        continue
            except Exception as e:
                logger.warning("Greenhouse fetch error for %s: %s", comp, str(e))
        return results
    
    async def _fetch_from_lever(self, search: SavedSearch) -> List[Dict[str, Any]]:
        """Fetch jobs from Lever public API for configured companies.

        Uses LEVER_COMPANIES (csv) of company slugs, e.g., 'vercel,netlify'.
        """
        companies_csv = getattr(settings, "LEVER_COMPANIES", None)
        if not companies_csv:
            logger.info("No LEVER_COMPANIES configured")
            return []
        companies = [c.strip() for c in companies_csv.split(",") if c.strip()]
        import httpx
        kw = set(json.loads(search.keywords) if search.keywords else [])
        results: List[Dict[str, Any]] = []
        async with httpx.AsyncClient(timeout=15) as client:
            for comp in companies:
                try:
                    # Public API (no key) for job postings
                    url = f"https://api.lever.co/v0/postings/{comp}?mode=json"
                    r = await client.get(url)
                    if r.status_code != 200:
                        continue
                    postings = r.json() if isinstance(r.json(), list) else []
                    for p in postings[:100]:
                        text = (p.get("text") or "") + "\n" + "\n".join([c.get("content", "") for c in p.get("content", [])])
                        if kw and not any(k.lower() in text.lower() for k in kw):
                            continue
                        results.append({
                            "source": "lever",
                            "url": p.get("hostedUrl") or p.get("applyUrl") or "",
                            "title": p.get("text") or p.get("title") or "",
                            "company": comp,
                            "location": (p.get("categories") or {}).get("location"),
                            "description": text,
                        })
                except Exception as e:
                    logger.warning("Lever fetch error for %s: %s", comp, str(e))
        return results


async def fetch_jobs_for_user(db: Session, user_id: int) -> List[Dict[str, Any]]:
    """Fetch jobs for all active searches of a user."""
    searches = db.query(SavedSearch).filter(
        SavedSearch.user_id == user_id,
        SavedSearch.is_active == True
    ).all()
    
    all_jobs = []
    async with JobFetcher(db) as fetcher:
        for search in searches:
            jobs = await fetcher.fetch_jobs_for_search(search)
            all_jobs.extend(jobs)
    
    return all_jobs

