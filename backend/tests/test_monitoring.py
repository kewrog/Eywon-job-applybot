import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test basic health check endpoint."""
    response = client.get("/api/v1/monitoring/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert data["service"] == "JobPilot AI"
    assert data["version"] == "0.1.0"


def test_detailed_health_endpoint():
    """Test detailed health check endpoint."""
    response = client.get("/api/v1/monitoring/health/detailed")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "status" in data
    assert "timestamp" in data
    assert "checks" in data
    assert "database" in data["checks"]
    assert "system" in data["checks"]


def test_metrics_endpoint_format():
    """Test metrics endpoint returns Prometheus format."""
    response = client.get("/api/v1/monitoring/metrics")
    
    assert response.status_code in [200, 500]
    
    assert "text/plain" in response.headers.get("content-type", "")
    
    content = response.text
    assert "# HELP jobpilot_users_total" in content
    assert "# TYPE jobpilot_users_total gauge" in content
    assert "jobpilot_users_total" in content
    
    assert "# HELP jobpilot_uptime_seconds" in content
    assert "jobpilot_uptime_seconds" in content
    
    assert "# HELP jobpilot_db_healthy" in content
    assert "jobpilot_db_healthy" in content


def test_metrics_endpoint_content_type():
    """Test metrics endpoint has correct Content-Type header."""
    response = client.get("/api/v1/monitoring/metrics")
    
    content_type = response.headers.get("content-type", "")
    
    assert "text/plain" in content_type
    assert "version=0.0.4" in content_type
