import os
import json
from typing import Dict

# Ensure mock mode and local SQLite for repeatable test
os.environ.setdefault("FETCHER_MODE", "mock")
os.environ.setdefault("DATABASE_URL", "sqlite:///./job_automation.db")

from fastapi.testclient import TestClient  # type: ignore

from app.main import app


def pretty(title: str, data: Dict):
    print(f"\n=== {title} ===")
    print(json.dumps(data, indent=2))


def run():
    client = TestClient(app)

    email = "demo@example.com"
    password = "Passw0rd!"

    # Register (ignore 400 if already exists)
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    if r.status_code not in (200, 400):
        raise RuntimeError(f"register failed: {r.status_code} {r.text}")
    if r.status_code == 200:
        pretty("Registered User", r.json())

    # Login (OAuth2 form)
    r = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    if r.status_code != 200:
        raise RuntimeError(f"login failed: {r.status_code} {r.text}")
    tok = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {tok}"}
    pretty("Token", {"access_token": tok[:16] + "..."})

    # Create saved search
    search_body = {
        "name": "Demo Search",
        "keywords": json.dumps(["python", "backend"]),
        "location": "Remote",
        "job_type": "full-time",
        "sources": json.dumps(["linkedin", "indeed"]),
    }
    r = client.post("/api/v1/searches/", headers=headers, json=search_body)
    if r.status_code != 200:
        raise RuntimeError(f"create search failed: {r.status_code} {r.text}")
    search = r.json()
    pretty("Created Search", search)

    # Run the search (pipeline; mock fetcher)
    r = client.post(f"/api/v1/searches/{search['id']}/run", headers=headers)
    if r.status_code != 200:
        raise RuntimeError(f"run search failed: {r.status_code} {r.text}")
    pretty("Pipeline Result", r.json())

    # List jobs
    r = client.get("/api/v1/jobs/", headers=headers)
    if r.status_code != 200:
        raise RuntimeError(f"list jobs failed: {r.status_code} {r.text}")
    jobs = r.json()
    pretty("Jobs", {"count": len(jobs), "sample": jobs[:2]})


if __name__ == "__main__":
    run()
