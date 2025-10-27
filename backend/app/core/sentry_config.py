import os
from typing import Optional

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration


def init_sentry(
    dsn: Optional[str] = None,
    environment: str = "development",
    traces_sample_rate: float = 0.1,
    profiles_sample_rate: float = 0.1,
) -> None:
    """Initialize Sentry error tracking."""
    
    sentry_dsn = dsn or os.getenv("SENTRY_DSN")
    
    if not sentry_dsn:
        print("Sentry DSN not configured. Error tracking disabled.")
        return
    
    sentry_sdk.init(
        dsn=sentry_dsn,
        environment=environment,
        traces_sample_rate=traces_sample_rate,
        profiles_sample_rate=profiles_sample_rate,
        integrations=[
            FastApiIntegration(transaction_style="endpoint"),
            SqlalchemyIntegration(),
        ],
        send_default_pii=False,
        attach_stacktrace=True,
        before_send=before_send_handler,
    )


def before_send_handler(event, hint):
    """Filter or modify events before sending to Sentry."""
    
    if "exc_info" in hint:
        exc_type, exc_value, tb = hint["exc_info"]
        
        if isinstance(exc_value, KeyboardInterrupt):
            return None
    
    return event


def capture_exception(error: Exception, extra: Optional[dict] = None) -> None:
    """Capture an exception and send to Sentry."""
    if extra:
        sentry_sdk.set_context("extra_info", extra)
    sentry_sdk.capture_exception(error)


def capture_message(message: str, level: str = "info") -> None:
    """Capture a message and send to Sentry."""
    sentry_sdk.capture_message(message, level=level)
