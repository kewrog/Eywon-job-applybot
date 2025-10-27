# Architecture Documentation

## System Overview

JobPilot AI is a comprehensive job application automation platform that leverages AI to streamline the job search process. The system automatically discovers relevant job postings, analyzes them for fit, tailors application materials, and submits applications through browser automation.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Landing    │  │  Dashboard   │  │   Settings   │         │
│  │  (3D Hero)   │  │    Pages     │  │    Pages     │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS/JSON
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Backend API (FastAPI)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │     Auth     │  │     Jobs     │  │Applications  │         │
│  │   Service    │  │   Service    │  │   Service    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Provider   │  │    Billing   │  │   AI/LLM     │         │
│  │   Service    │  │   Service    │  │   Service    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Data Layer (PostgreSQL)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │    Users     │  │     Jobs     │  │Applications  │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Providers  │  │   Billing    │  │    Logs      │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘

External Integrations:
├── AI Providers (OpenAI, Anthropic, Ollama)
├── Job Boards (LinkedIn, Indeed, Greenhouse, Lever)
├── Email Services (SMTP, Gmail API)
└── Payment Processing (Stripe)
```

## Technology Stack

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **3D Graphics**: react-three-fiber + three.js
- **Animations**: framer-motion
- **State Management**: React Context API + React Query
- **Form Handling**: react-hook-form + Zod validation
- **Routing**: React Router v6

### Backend
- **Framework**: FastAPI (Python 3.12)
- **ORM**: SQLAlchemy 2.0
- **Database Migrations**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **HTTP Client**: httpx (async)
- **Browser Automation**: Playwright
- **Validation**: Pydantic v2

### Infrastructure
- **Database**: PostgreSQL 15+
- **Deployment**: Replit Autoscale
- **CI/CD**: GitHub Actions
- **Monitoring**: Structured logging (JSON)
- **Security**: CORS, rate limiting, encryption at rest

## Core Services

### 1. Authentication Service (`app/api/v1/auth.py`)
- **Responsibilities**: User registration, login, JWT token management, OAuth
- **Key Features**:
  - Email/password authentication
  - OAuth2 (Google integration)
  - Two-factor authentication (TOTP)
  - Password reset flows
- **Security**: bcrypt hashing, secure token generation, rate limiting

### 2. Job Service (`app/services/job_*.py`)
- **Responsibilities**: Job discovery, parsing, scoring, deduplication
- **Components**:
  - **Fetchers**: Multi-source job aggregation (LinkedIn, Indeed, ATS systems)
  - **Parser**: AI-powered job description analysis
  - **Scorer**: Candidate-job fit calculation
  - **Deduplicator**: Cross-platform job matching

### 3. Application Service (`app/services/application_*.py`)
- **Responsibilities**: Application submission, tracking, retry logic
- **Features**:
  - Browser automation (Playwright)
  - Resume tailoring (AI-generated)
  - Cover letter generation
  - Application status tracking
  - Failure recovery and retries

### 4. Provider Service (`app/services/provider_*.py`)
- **Responsibilities**: ATS integration, credential management
- **Supported Providers**:
  - Greenhouse, Lever, Workday, Ashby
  - LinkedIn, Indeed, Glassdoor
  - Custom ATS systems
- **Security**: Encrypted credential storage (Fernet)

### 5. AI/LLM Service (`app/services/ai_service.py`)
- **Responsibilities**: Resume tailoring, job analysis, email generation
- **Provider Support**:
  - OpenAI (GPT-4)
  - Anthropic (Claude)
  - Ollama (local models)
  - Mock mode (testing)
- **Features**: Prompt templates, usage tracking, rate limiting

### 6. Billing Service (`app/services/billing_*.py`)
- **Responsibilities**: Subscription management, usage tracking
- **Integration**: Stripe (planned)
- **Features**: Plan limits, overage tracking, invoice generation

## Database Schema

### Core Tables (17 total)

#### User Management
- `users`: User accounts, profiles, preferences
- `user_sessions`: Active login sessions
- `user_2fa`: Two-factor authentication settings

#### Job & Applications
- `jobs`: Discovered job postings
- `applications`: Application tracking and history
- `application_logs`: Detailed submission logs
- `application_retries`: Retry attempts for failed applications

#### Providers
- `providers`: ATS/job board configurations
- `user_providers`: User-specific provider credentials
- `provider_policies`: Application submission policies

#### Billing & Usage
- `subscriptions`: User subscription plans
- `usage_logs`: API/credit consumption tracking
- `invoices`: Billing history

#### Supporting Tables
- `email_templates`: Customizable email templates
- `contact_outreach`: Hiring manager outreach tracking
- `api_keys`: Third-party API credentials
- `audit_logs`: Security and compliance logging

## Security Architecture

### Authentication
- JWT tokens with short expiration (15 min access, 7 day refresh)
- Secure password hashing (bcrypt, 12 rounds)
- Optional 2FA (TOTP)
- OAuth2 integration (Google)

### Authorization
- Role-based access control (RBAC)
- Resource-level permissions
- API key scoping

### Data Protection
- Encryption at rest (database-level)
- Sensitive field encryption (Fernet for credentials)
- HTTPS-only communication
- CORS configuration
- Input validation (Pydantic)

### Compliance
- GDPR-compliant data deletion
- Privacy policy and terms of service
- Audit logging for sensitive operations
- Rate limiting and abuse prevention

## API Design

### REST Principles
- Resource-based URLs (`/api/v1/jobs`, `/api/v1/applications`)
- HTTP verb semantics (GET, POST, PUT, DELETE)
- Consistent error responses
- Pagination for list endpoints
- Filtering and sorting support

### Versioning
- URL-based versioning (`/api/v1/...`)
- Backward compatibility guarantee
- Deprecation warnings

### Documentation
- OpenAPI/Swagger spec auto-generated
- Interactive docs at `/docs`
- ReDoc alternative at `/redoc`

## Frontend Architecture

### Component Structure
```
src/
├── components/       # Reusable UI components
│   ├── Hero3D.tsx   # 3D landing hero
│   ├── AnimatedSection.tsx
│   └── ...
├── pages/           # Page-level components
│   ├── Landing.tsx  # Public landing page
│   ├── Dashboard.tsx
│   └── ...
├── contexts/        # React contexts
│   ├── AuthContext.tsx
│   └── ...
├── lib/             # Utilities and API client
│   ├── api.ts       # Axios instance
│   └── utils.ts
└── tests/           # Component tests
```

### State Management
- **Global State**: React Context (auth, theme)
- **Server State**: React Query (caching, refetching)
- **Local State**: useState, useReducer
- **Form State**: react-hook-form

### Performance Optimizations
- Code splitting (React.lazy)
- Image optimization
- 3D rendering optimizations (LOD, on-demand)
- Memoization (useMemo, React.memo)

## Deployment Architecture

### Development
- Frontend: Vite dev server (port 5000)
- Backend: Uvicorn with hot reload (port 8000)
- Database: Replit PostgreSQL

### Production (Replit Autoscale)
- **Build**: Compile frontend assets
- **Run**: Serve backend API on port 5000
- **Database**: Managed PostgreSQL with backups
- **Scaling**: Automatic horizontal scaling
- **Monitoring**: Structured JSON logs

### CI/CD Pipeline
1. **Code Push** → GitHub
2. **CI Tests** → GitHub Actions
   - Backend: pytest, flake8, black, isort
   - Frontend: vitest, eslint, build
   - Security: dependency audit, Bandit, Trivy
3. **Build Artifacts** → Frontend dist bundle
4. **Deploy** → Replit (manual or auto-deploy)

## Testing Strategy

### Backend Testing
- **Unit Tests**: Service-level logic (pytest)
- **Integration Tests**: API endpoints (TestClient)
- **E2E Tests**: Full user flows (pytest + database)
- **Coverage Target**: 80%+

### Frontend Testing
- **Component Tests**: React Testing Library
- **Integration Tests**: API mocking (MSW)
- **E2E Tests**: Playwright (user flows)
- **Coverage Target**: 70%+

### Test Environments
- **Unit/Integration**: SQLite in-memory
- **E2E**: PostgreSQL test database
- **CI**: Isolated environment per job

## Monitoring & Observability

### Logging
- **Format**: Structured JSON logs
- **Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Context**: Request ID, user ID, correlation IDs

### Metrics (Planned)
- Request latency (p50, p95, p99)
- Error rates
- Job fetch success rates
- Application submission success rates
- AI credit consumption

### Error Tracking (Planned)
- Sentry integration
- User-facing error messages
- Admin error notifications

## Scalability Considerations

### Current State
- Single-instance deployment
- PostgreSQL connection pooling
- Async I/O (FastAPI + httpx)

### Future Scaling
- **Horizontal Scaling**: Stateless API design
- **Database**: Read replicas, connection pooling
- **Caching**: Redis for sessions and job data
- **Queue**: Celery/RQ for background jobs
- **CDN**: Frontend asset distribution

## Development Workflow

### Local Setup
1. Clone repository
2. Install dependencies (pip + npm)
3. Configure environment variables
4. Run migrations
5. Start dev servers

### Git Workflow
- **main**: Production-ready code
- **develop**: Integration branch
- **feature/***: Feature branches
- **Pull Requests**: Required for merges

### Code Quality
- **Linting**: flake8, black, isort (Python); ESLint (TypeScript)
- **Type Checking**: mypy (Python); TypeScript
- **Pre-commit Hooks**: Format and lint checks

## Configuration Management

### Environment Variables
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT signing key
- `ALLOWED_HOSTS`: CORS origins
- `FETCHER_MODE`: mock | live
- `MODEL_PROVIDER`: mock | openai | anthropic | ollama
- `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`: AI provider keys
- `SMTP_*`: Email configuration

### Feature Flags
- Mock mode for external APIs
- AI provider selection
- OAuth provider toggling

## Future Enhancements

### Phase 7: Application Tracking
- Real-time status updates
- Interview scheduling
- Offer management

### Phase 8: Security & Telemetry
- Advanced monitoring
- Audit trails
- Compliance certifications

### Phase 9: Advanced Features
- Interview preparation (AI coach)
- Salary negotiation insights
- Learning analytics dashboard
- Email monitoring and auto-response

## References

- **API Docs**: `/docs` (Swagger UI)
- **Code Repository**: [GitHub](https://github.com/...)
- **User Guide**: `README.md`
- **Change Log**: `CHANGELOG.md`
