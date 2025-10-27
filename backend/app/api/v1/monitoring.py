from fastapi import APIRouter, Depends, Response
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db
from datetime import datetime
import psutil
import os
import time

router = APIRouter()

_start_time = time.time()


@router.get("/health")
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "JobPilot AI",
        "version": "0.1.0"
    }


@router.get("/health/detailed")
async def detailed_health_check(db: Session = Depends(get_db)):
    """Detailed health check with database and system metrics."""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {}
    }
    
    try:
        db.execute(text("SELECT 1"))
        health_status["checks"]["database"] = {"status": "healthy"}
    except Exception as e:
        health_status["checks"]["database"] = {"status": "unhealthy", "error": str(e)}
        health_status["status"] = "degraded"
    
    try:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        health_status["checks"]["system"] = {
            "status": "healthy",
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "disk_percent": disk.percent
        }
    except Exception as e:
        health_status["checks"]["system"] = {"status": "unknown", "error": str(e)}
    
    return health_status


@router.get("/metrics", response_class=PlainTextResponse)
async def metrics(db: Session = Depends(get_db)):
    """Prometheus-style metrics endpoint."""
    
    db_healthy = True
    try:
        user_count = db.execute(text("SELECT COUNT(*) FROM users")).scalar()
    except Exception:
        user_count = 0
        db_healthy = False
    
    try:
        job_count = db.execute(text("SELECT COUNT(*) FROM jobs")).scalar()
    except Exception:
        job_count = 0
        db_healthy = False
    
    try:
        application_count = db.execute(text("SELECT COUNT(*) FROM applications")).scalar()
    except Exception:
        application_count = 0
        db_healthy = False
    
    uptime_seconds = time.time() - _start_time
    
    metrics_text = f"""# HELP jobpilot_users_total Total number of registered users
# TYPE jobpilot_users_total gauge
jobpilot_users_total {user_count}

# HELP jobpilot_jobs_total Total number of jobs in database
# TYPE jobpilot_jobs_total gauge
jobpilot_jobs_total {job_count}

# HELP jobpilot_applications_total Total number of applications submitted
# TYPE jobpilot_applications_total gauge
jobpilot_applications_total {application_count}

# HELP jobpilot_uptime_seconds Application uptime in seconds since startup
# TYPE jobpilot_uptime_seconds gauge
jobpilot_uptime_seconds {uptime_seconds:.2f}

# HELP jobpilot_db_healthy Database connection health (1=healthy, 0=unhealthy)
# TYPE jobpilot_db_healthy gauge
jobpilot_db_healthy {1 if db_healthy else 0}
"""
    
    if not db_healthy:
        return PlainTextResponse(
            content=metrics_text,
            status_code=500,
            media_type="text/plain; version=0.0.4; charset=utf-8"
        )
    
    return PlainTextResponse(
        content=metrics_text,
        media_type="text/plain; version=0.0.4; charset=utf-8"
    )
