from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import structlog

from app.core.config import settings
from app.api.v1.api import api_router
from app.core.logging import setup_logging
from app.core.config import settings
from app.services.scheduler import JobScheduler
from app.core.database import SessionLocal
from sqlalchemy import inspect
from app.models.billing import Plan
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.middleware.logging import LoggingMiddleware
from app.core.sentry_config import init_sentry
import os
from alembic import command as alembic_command
from alembic.config import Config as AlembicConfig

# Setup structured logging
setup_logging()
logger = structlog.get_logger()

# Initialize Sentry for error tracking (if configured)
init_sentry(
    environment=settings.ENVIRONMENT,
    traces_sample_rate=0.1 if settings.ENVIRONMENT == "production" else 1.0
)

app = FastAPI(
    title="Job Application Automation Platform",
    description="AI-powered job application automation system",
    version="0.1.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted host middleware for security
app.add_middleware(
    TrustedHostMiddleware,
    # Allow any host in non-production to ease local/testing (includes 'testserver')
    allowed_hosts=["*"] if settings.ENVIRONMENT != "production" else settings.ALLOWED_HOSTS,
)

# Add middlewares in order: logging -> security -> rate limit
app.add_middleware(LoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Job Application Automation Platform")
    # Initialize resources here
    scheduler = None
    if settings.SCHEDULER_ENABLED:
        try:
            scheduler = JobScheduler()
            scheduler.start()
            logger.info("Scheduler started")
        except Exception as e:
            logger.warning("Scheduler failed to start: %s", str(e))
    try:
        # Ensure DB migrations are applied (especially for local/tests with SQLite)
        try:
            db = SessionLocal()
            inspector = inspect(db.bind)
            # Run migrations if alembic_version table missing or in dev/test always for SQLite
            needs_migration = 'alembic_version' not in inspector.get_table_names()
            if needs_migration or (settings.ENVIRONMENT != "production" and settings.DATABASE_URL.startswith("sqlite")):
                # Resolve alembic.ini located under the backend folder
                alembic_ini = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'alembic.ini')
                alembic_ini = os.path.abspath(alembic_ini)
                cfg = AlembicConfig(alembic_ini)
                # Set SQLAlchemy URL dynamically (override if env differs)
                cfg.set_main_option('sqlalchemy.url', settings.DATABASE_URL)
                alembic_command.upgrade(cfg, 'head')
        except Exception as e:
            logger.warning("DB migration step skipped/failed: %s", str(e))
        # Seed default billing plans if table exists and empty
        try:
            db = SessionLocal()
            inspector = inspect(db.bind)
            if 'plans' in inspector.get_table_names():
                count = db.query(Plan).count()
                if count == 0:
                    db.add_all([
                        Plan(name="Free", code="free", price_monthly=0.0, currency="USD", features_json='{"jobs_per_day": 10, "emails_per_day": 5, "ai_tokens": 5000}'),
                        Plan(name="Pro", code="pro", price_monthly=19.0, currency="USD", features_json='{"jobs_per_day": 100, "emails_per_day": 50, "ai_tokens": 100000}'),
                        Plan(name="Team", code="team", price_monthly=49.0, currency="USD", features_json='{"jobs_per_day": 500, "emails_per_day": 250, "ai_tokens": 500000}')
                    ])
                    db.commit()
        except Exception:
            pass
        yield
    finally:
        logger.info("Shutting down Job Application Automation Platform")
        # Cleanup resources here
        if scheduler:
            try:
                scheduler.shutdown()
            except Exception:
                pass

app.router.lifespan_context = lifespan

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Job Application Automation Platform API",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}
