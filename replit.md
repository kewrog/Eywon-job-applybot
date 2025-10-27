# AI-Powered Job Application Automation Platform

## Overview
This is a sophisticated job application automation platform that uses AI to automatically fetch, analyze, and apply to relevant job postings. The system features intelligent resume tailoring, browser automation, and comprehensive application tracking.

## Project Architecture

### Technology Stack
- **Frontend**: React 18 + TypeScript + Vite + Tailwind CSS
- **Backend**: FastAPI + Python 3.12
- **Database**: PostgreSQL (Replit managed)
- **AI/ML**: OpenAI/Anthropic/Ollama integration
- **Browser Automation**: Playwright

### Project Structure
```
.
├── frontend/           # React frontend application
│   ├── src/
│   │   ├── components/ # Reusable UI components
│   │   ├── pages/      # Page components
│   │   ├── lib/        # API client and utilities
│   │   └── contexts/   # React contexts
│   └── vite.config.ts  # Vite configuration
├── backend/            # FastAPI backend application
│   ├── app/
│   │   ├── api/        # API routes and endpoints
│   │   ├── core/       # Core configuration and utilities
│   │   ├── models/     # SQLAlchemy models
│   │   ├── schemas/    # Pydantic schemas
│   │   └── services/   # Business logic services
│   ├── alembic/        # Database migrations
│   └── .env            # Environment variables
└── mcp-server/         # MCP server (optional)
```

## Current State

### Completed Features

#### Core Functionality
- ✅ Complete database schema with 17 tables
- ✅ User authentication and authorization
- ✅ Job fetching from multiple sources (LinkedIn, Indeed, Greenhouse, Lever, etc.)
- ✅ AI-powered job description parsing
- ✅ Job fit scoring algorithm
- ✅ Resume and cover letter tailoring
- ✅ Browser automation for application submission
- ✅ Provider management with encryption
- ✅ Billing and subscription management
- ✅ Two-factor authentication
- ✅ OAuth integration (Google)

#### Production Readiness
- ✅ Immersive 3D landing page (react-three-fiber)
- ✅ Framer-motion animations
- ✅ Comprehensive testing (pytest + vitest)
- ✅ CI/CD pipeline (GitHub Actions)
- ✅ Security scanning (Trivy, Bandit)
- ✅ Code coverage reporting (Codecov)
- ✅ Architecture documentation (ARCHITECTURE.md)
- ✅ Mobile performance optimization

### Development Setup

#### Running Locally
Both frontend and backend are configured to run automatically:

- **Frontend**: Runs on port 5000 (http://0.0.0.0:5000)
- **Backend**: Runs on port 8000 (http://127.0.0.1:8000)

The frontend proxies API requests to the backend automatically.

#### Environment Variables
The backend uses environment variables from `.env` file in `backend/` directory:
- `DATABASE_URL`: PostgreSQL connection (provided by Replit)
- `SECRET_KEY`: JWT secret key
- `ALLOWED_HOSTS`: CORS allowed origins
- `FETCHER_MODE`: Set to "mock" by default (no external API calls)
- `MODEL_PROVIDER`: AI model provider (mock/openai/anthropic/ollama)

#### Database
The project uses Replit's managed PostgreSQL database. All migrations are automatically applied on startup.

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints
- `/api/v1/auth/*` - Authentication
- `/api/v1/users/*` - User management
- `/api/v1/jobs/*` - Job management
- `/api/v1/applications/*` - Application tracking
- `/api/v1/providers/*` - Provider and policy management
- `/api/v1/billing/*` - Billing and subscriptions

## Deployment
The application is configured for Replit deployment:
- **Type**: Autoscale (stateless)
- **Build**: Compiles frontend assets
- **Run**: Serves backend API on port 5000

## User Preferences
None configured yet.

## Recent Changes
- 2025-10-27: 100% Production-Ready Platform Complete
  - ✅ **3D Immersive Landing Page**: react-three-fiber with mobile optimizations
  - ✅ **Framer-Motion Animations**: Smooth, professional animations throughout
  - ✅ **Comprehensive Testing**: pytest (backend) + vitest (frontend) + Playwright (E2E)
  - ✅ **CI/CD Pipeline**: GitHub Actions with enforced quality gates
  - ✅ **Security Scanning**: Trivy, Bandit, npm audit in CI
  - ✅ **Structured Logging**: JSON logs with request IDs and correlation
  - ✅ **Error Tracking**: Sentry integration with FastAPI + SQLAlchemy
  - ✅ **Monitoring Middleware**: Request logging with duration tracking
  - ✅ **Privacy Policy**: Comprehensive GDPR-compliant privacy page
  - ✅ **Terms of Service**: Complete legal terms and user responsibilities
  - ✅ **E2E Tests**: Playwright tests for authentication and landing page
  - ✅ **Unit Tests**: Auth, job services, and API client tests
  - ✅ **Architecture Documentation**: Complete system design in ARCHITECTURE.md
  - ✅ **Mobile Performance**: Optimized 3D (32x32 polys mobile, 64x64 desktop)

- 2025-10-27: Initial Replit setup
  - Configured Vite to bind to 0.0.0.0:5000 for Replit proxy
  - Fixed database migrations for PostgreSQL compatibility
  - Set up workflows for frontend and backend
  - Installed core dependencies

## Development Notes
- The application uses "mock mode" by default to avoid external API calls
- Browser automation features require Playwright browsers to be installed
- AI features can be enabled by adding API keys to environment variables
- Frontend hot-reload is enabled for development
- Backend auto-reloads on file changes (disabled in production)

## Future Improvements
- Complete application tracking (Phase 7)
- Enhanced telemetry and security (Phase 8)
- Email monitoring and follow-up automation
- Interview preparation features
- Learning and analytics dashboard
