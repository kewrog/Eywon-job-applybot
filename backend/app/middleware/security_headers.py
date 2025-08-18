from __future__ import annotations

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.core.config import settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Adds common security headers.

    For SPA + API, we disable CSP by default to avoid breaking dev; add your own CSP in prod.
    """

    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        # Basic clickjacking and XSS protection headers
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy",
            "geolocation=(), microphone=(), camera=(), fullscreen=(self), payment=()",
        )
        # Add a reasonable CSP in production; allow API and self assets
        if settings.ENVIRONMENT == "production":
            csp = (
                "default-src 'self'; "
                + f"connect-src 'self' {settings.BACKEND_URL} {settings.FRONTEND_URL}; "
                + "img-src 'self' data: blob:; "
                + "style-src 'self'; "
                + "script-src 'self'; "
                + "font-src 'self' data:; "
                + "frame-ancestors 'none';"
            )
            response.headers.setdefault("Content-Security-Policy", csp)
        return response
