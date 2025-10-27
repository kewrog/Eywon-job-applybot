from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, profiles, jobs, applications, searches, telemetry
from app.api.v1.endpoints import jd, tailor, apply, admin, events, artifacts, email, scheduler, providers, billing, usage, sessions
from app.api.v1 import monitoring

api_router = APIRouter()

# Include monitoring/health check routers (no auth required)
api_router.include_router(monitoring.router, prefix="/monitoring", tags=["monitoring"])

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["profiles"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(applications.router, prefix="/applications", tags=["applications"])
api_router.include_router(searches.router, prefix="/searches", tags=["searches"])
api_router.include_router(telemetry.router, prefix="/telemetry", tags=["telemetry"])
api_router.include_router(jd.router, prefix="/jd", tags=["jd"])
api_router.include_router(tailor.router, prefix="/tailor", tags=["tailor"])
api_router.include_router(apply.router, prefix="/apply", tags=["apply"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(events.router, prefix="/events", tags=["events"])
api_router.include_router(artifacts.router, prefix="/artifacts", tags=["artifacts"])
api_router.include_router(email.router, prefix="/email", tags=["email"])
api_router.include_router(scheduler.router, prefix="/scheduler", tags=["scheduler"])
api_router.include_router(providers.router, prefix="/providers", tags=["providers"])
api_router.include_router(billing.router, prefix="/billing", tags=["billing"])
api_router.include_router(usage.router, prefix="/usage", tags=["usage"])
api_router.include_router(sessions.router, prefix="/sessions", tags=["sessions"])
