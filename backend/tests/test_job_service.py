import pytest
from app.services.job_service import JobService
from app.models.job import Job
from app.models.user import User
from datetime import datetime, timedelta


@pytest.fixture
def test_user(db_session):
    """Create a test user."""
    user = User(
        email="testuser@example.com",
        hashed_password="hashed",
        full_name="Test User"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_create_job(db_session, test_user):
    """Test creating a job."""
    job_service = JobService(db_session)
    
    job_data = {
        "title": "Software Engineer",
        "company": "Tech Corp",
        "location": "San Francisco, CA",
        "description": "Build amazing software",
        "url": "https://example.com/job/123",
        "source": "LinkedIn",
        "posted_date": datetime.utcnow()
    }
    
    job = job_service.create_job(job_data, test_user.id)
    
    assert job.title == "Software Engineer"
    assert job.company == "Tech Corp"
    assert job.user_id == test_user.id


def test_get_jobs_for_user(db_session, test_user):
    """Test retrieving jobs for a user."""
    job_service = JobService(db_session)
    
    for i in range(3):
        job_data = {
            "title": f"Job {i}",
            "company": f"Company {i}",
            "location": "Remote",
            "description": f"Description {i}",
            "url": f"https://example.com/job/{i}",
            "source": "Indeed"
        }
        job_service.create_job(job_data, test_user.id)
    
    jobs = job_service.get_jobs(user_id=test_user.id, skip=0, limit=10)
    
    assert len(jobs) == 3


def test_search_jobs(db_session, test_user):
    """Test searching jobs by keyword."""
    job_service = JobService(db_session)
    
    jobs_data = [
        {"title": "Python Developer", "company": "A", "description": "Python coding", "url": "http://a.com/1", "source": "test"},
        {"title": "JavaScript Developer", "company": "B", "description": "JS coding", "url": "http://b.com/1", "source": "test"},
        {"title": "Python Engineer", "company": "C", "description": "Backend Python", "url": "http://c.com/1", "source": "test"},
    ]
    
    for data in jobs_data:
        job_service.create_job(data, test_user.id)
    
    python_jobs = job_service.search_jobs(query="Python", user_id=test_user.id)
    
    assert len(python_jobs) >= 2


def test_filter_jobs_by_location(db_session, test_user):
    """Test filtering jobs by location."""
    job_service = JobService(db_session)
    
    jobs_data = [
        {"title": "Dev 1", "company": "A", "location": "San Francisco", "description": "Test", "url": "http://a.com/1", "source": "test"},
        {"title": "Dev 2", "company": "B", "location": "New York", "description": "Test", "url": "http://b.com/2", "source": "test"},
        {"title": "Dev 3", "company": "C", "location": "San Francisco", "description": "Test", "url": "http://c.com/3", "source": "test"},
    ]
    
    for data in jobs_data:
        job_service.create_job(data, test_user.id)
    
    sf_jobs = job_service.get_jobs(user_id=test_user.id, location="San Francisco")
    
    assert len(sf_jobs) == 2


def test_mark_job_as_applied(db_session, test_user):
    """Test marking a job as applied."""
    job_service = JobService(db_session)
    
    job_data = {
        "title": "Test Job",
        "company": "Test Co",
        "description": "Test",
        "url": "http://test.com/job/1",
        "source": "test"
    }
    
    job = job_service.create_job(job_data, test_user.id)
    
    assert job.applied is False
    
    updated_job = job_service.mark_as_applied(job.id)
    
    assert updated_job.applied is True
    assert updated_job.applied_at is not None
