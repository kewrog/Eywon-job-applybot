import os
import pathlib
import pytest
from fastapi.testclient import TestClient

# Force a clean, isolated SQLite DB for tests
TEST_DB_URL = "sqlite:///./test_job_automation.db"
os.environ["DATABASE_URL"] = TEST_DB_URL
os.environ.setdefault("FETCHER_MODE", "mock")

# Remove existing test DB file to avoid leftover state between runs
db_path = pathlib.Path("test_job_automation.db")
if db_path.exists():
    try:
        db_path.unlink()
    except Exception:
        pass

from app.main import app  # noqa: E402


@pytest.fixture(scope="function")
def client():
    # Remove DB to isolate each test
    db_path = pathlib.Path("test_job_automation.db")
    if db_path.exists():
        try:
            db_path.unlink()
        except Exception:
            pass
    # Use context manager to ensure startup/shutdown events (lifespan) run
    with TestClient(app) as c:
        yield c
