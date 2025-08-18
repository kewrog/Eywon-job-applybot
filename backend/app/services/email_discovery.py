from __future__ import annotations

import re
from typing import List, Dict
from urllib.parse import urlparse, urljoin

from bs4 import BeautifulSoup  # type: ignore
import requests
from sqlalchemy.orm import Session

from app.models.job import JobClean, JobRaw


EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def _base_domain(hostname: str | None) -> str | None:
    if not hostname:
        return None
    parts = hostname.split(".")
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return hostname


def find_emails_for_job(db: Session, job_id: int) -> List[Dict]:
    """Extract likely contact emails for a job using stored HTML/description and domain heuristics.

    Returns a list of { email, source, confidence }.
    """
    results: list[dict] = []
    seen: set[str] = set()

    job: JobClean | None = db.query(JobClean).filter(JobClean.id == job_id).first()
    if not job:
        return []

    raw: JobRaw | None = db.query(JobRaw).filter(JobRaw.id == job.job_raw_id).first()

    # 1) From raw HTML: mailto links
    if raw and raw.raw_html:
        try:
            soup = BeautifulSoup(raw.raw_html, "html.parser")
            for a in soup.find_all("a"):
                href = a.get("href") or ""
                if href.lower().startswith("mailto:"):
                    email = href.split(":", 1)[1].split("?", 1)[0].strip()
                    if EMAIL_RE.fullmatch(email) and email not in seen:
                        seen.add(email)
                        results.append({
                            "email": email,
                            "source": "mailto_link",
                            "confidence": 0.9,
        })
        except Exception:
            pass

    # 2) Regex from description and raw_html text
    candidates_text = " ".join([
        (job.description or ""),
        (raw.raw_html if raw and raw.raw_html else ""),
    ])
    for match in EMAIL_RE.findall(candidates_text):
        email = match.strip().strip(".,;)")
        if email not in seen:
            seen.add(email)
            results.append({
                "email": email,
                "source": "text_regex",
                "confidence": 0.6,
            })

    # 3) One-hop crawl for contact/about on same domain
    def fetch_page(url: str) -> str:
        try:
            r = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
            if r.ok and ("text/html" in r.headers.get("Content-Type", "")):
                return r.text
        except Exception:
            return ""
        return ""

    if raw and raw.source_url:
        try:
            parsed = urlparse(raw.source_url)
            base_url = f"{parsed.scheme}://{parsed.netloc}"
            html = fetch_page(raw.source_url)
            if html:
                soup = BeautifulSoup(html, "html.parser")
                for a in soup.find_all("a"):
                    text = (a.get_text() or "").strip().lower()
                    href = a.get("href") or ""
                    if any(k in text for k in ["contact", "about", "team"]):
                        link = urljoin(base_url, href)
                        sub_html = fetch_page(link)
                        for match in EMAIL_RE.findall(sub_html):
                            email = match.strip().strip(".,;)")
                            if email not in seen:
                                seen.add(email)
                                results.append({
                                    "email": email,
                                    "source": "contact_page",
                                    "confidence": 0.7,
                                })
        except Exception:
            pass

    # 4) Domain-based guesses
    url = job.application_url or (raw.source_url if raw else None)
    host = urlparse(url).hostname if url else None
    base = _base_domain(host)
    if base:
        local_parts = ["careers", "jobs", "hr", "recruiting", "talent", "people"]
        for lp in local_parts:
            guess = f"{lp}@{base}"
            if guess not in seen:
                seen.add(guess)
                results.append({
                    "email": guess,
                    "source": "domain_guess",
                    "confidence": 0.3,
                })

    # Order by confidence desc
    results.sort(key=lambda x: x.get("confidence", 0), reverse=True)
    return results
