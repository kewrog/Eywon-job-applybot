from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Job Application Automation Platform"

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days

    # CORS
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Database
    DATABASE_URL: str = "sqlite:///./job_automation.db"

    # AI Models
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # Default AI Model Settings
    DEFAULT_LLM_PROVIDER: str = "mock"  # mock, openai, anthropic, ollama
    DEFAULT_LLM_MODEL: str = "stub"

    # Storage
    STORAGE_TYPE: str = "local"  # local, s3
    STORAGE_PATH: str = "./storage"

    # S3 Configuration (if using S3)
    S3_BUCKET: Optional[str] = None
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None
    S3_REGION: Optional[str] = None
    S3_ENDPOINT_URL: Optional[str] = None

    # Job Board APIs
    LINKEDIN_EMAIL: Optional[str] = None
    LINKEDIN_PASSWORD: Optional[str] = None
    INDEED_API_KEY: Optional[str] = None
    GREENHOUSE_API_KEY: Optional[str] = None
    LEVER_API_KEY: Optional[str] = None

    # Browser Automation
    PLAYWRIGHT_HEADLESS: bool = True
    PLAYWRIGHT_TIMEOUT: int = 30000
    PLAYWRIGHT_USER_AGENT: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    APPLY_AUTOMATION_ENABLED: bool = False

    # Scheduling
    SCHEDULER_ENABLED: bool = True
    SCHEDULER_TIMEZONE: str = "UTC"
    DEFAULT_SEARCH_INTERVAL: int = 3600  # 1 hour
    MAX_DAILY_APPLICATIONS: int = 50
    MAX_DAILY_SCRAPES: int = 100

    # Fetcher mode: 'mock' (no browser/network) or 'live'
    FETCHER_MODE: str = "mock"
    GREENHOUSE_COMPANIES: Optional[str] = None
    LEVER_COMPANIES: Optional[str] = None
    WORKDAY_COMPANIES: Optional[str] = None
    ASHBY_COMPANIES: Optional[str] = None
    SMARTRECRUITERS_COMPANIES: Optional[str] = None
    TALEO_COMPANIES: Optional[str] = None

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000

    # Email
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_USE_TLS: bool = True
    SMTP_FROM_EMAIL: Optional[str] = None

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json, console

    # Billing/Payments
    BILLING_PROVIDER: str = "mock"  # mock, stripe
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    STRIPE_PRICE_PRO: Optional[str] = None
    STRIPE_PRICE_TEAM: Optional[str] = None

    # URLs (used for CORS and Stripe redirects)
    FRONTEND_URL: str = "http://localhost:3000"
    BACKEND_URL: str = "http://localhost:8000"
    # OAuth
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_REDIRECT_URI: Optional[str] = None
    LINKEDIN_CLIENT_ID: Optional[str] = None
    LINKEDIN_CLIENT_SECRET: Optional[str] = None
    LINKEDIN_REDIRECT_URI: Optional[str] = None
    # Caching/Queues
    REDIS_URL: Optional[str] = None

    # Development
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # pydantic v2 settings config (replaces class Config)
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # --- Validators (pydantic v2) ---
    @classmethod
    def _split_csv(cls, v: str) -> List[str]:
        return [i.strip() for i in v.split(",") if i.strip()]

    @classmethod
    def __get_pydantic_core_schema__(cls, *args, **kwargs):  # pragma: no cover
        # no special core schema; keep default
        return super().__get_pydantic_core_schema__(*args, **kwargs)

    @staticmethod
    def _coerce_db_url(v: Optional[str]) -> str:
        return v if isinstance(v, str) and v else "sqlite:///./job_automation.db"

    @staticmethod
    def _coerce_hosts(v) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        if isinstance(v, list):
            return v
        if isinstance(v, str):
            return [v]
        raise ValueError("Invalid ALLOWED_HOSTS value")

    # Field-level validators (v2)
    @classmethod
    def model_construct_validators(cls):
        from pydantic import field_validator

        @field_validator("DATABASE_URL", mode="before")
        def _db_url(cls_, v):
            return Settings._coerce_db_url(v)

        @field_validator("ALLOWED_HOSTS", mode="before")
        def _allowed_hosts(cls_, v):
            return Settings._coerce_hosts(v)

        return []


# Global settings instance
settings = Settings()
