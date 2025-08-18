 AI-Powered Job Application Automation Platform

An intelligent system that automatically fetches, analyzes, and applies to relevant job postings using AI-powered resume tailoring and browser automation.

Updates in this workspace snapshot:
- Added live fetchers for Workday, Ashby, SmartRecruiters, and Taleo (feature-flagged via env).
- Google OAuth login flow with frontend callback at `/oauth/callback`.
- Usage API now returns optional 7‑day history (visible on Usage page).
- CD workflow includes a Trivy security scan job.

## 🚀 Features

- **Smart Job Fetching**: Automatically retrieves job postings from LinkedIn, Greenhouse, Lever, Indeed, and company career sites
- **AI-Powered Analysis**: Parses job descriptions to extract requirements and score fit using LLMs
- **ATS-Optimized Tailoring**: Generates tailored resumes and cover letters optimized for Applicant Tracking Systems
- **Browser Automation**: Automatically fills and submits job applications using Playwright
- **Application Tracking**: Comprehensive tracking of application status and interview follow-ups
- **Time-Window Operation**: Runs within user-defined time windows (e.g., 8am–6pm daily)

## 🏗️ Architecture

### Frontend
- **React 18** + **TypeScript** + **Vite**
- **Tailwind CSS** for styling
- **React Router** for navigation
- **React Query** for server state management
- **React Hook Form** for form handling

### Backend
- **FastAPI** + **SQLAlchemy** + **Alembic**
- **Playwright** for browser automation
- **OpenAI/Anthropic/Ollama** for AI models
- **APScheduler** for task scheduling
- **Structlog** for structured logging

### Database
- **SQLite** (development) / **PostgreSQL + PGVector** (production)
- **17 tables** covering users, jobs, applications, embeddings, and telemetry

## 📋 MVP Roadmap

### ✅ Phase 0: Project Scaffold
- [x] FastAPI backend setup
- [x] React frontend setup
- [x] Basic project structure
- [x] Development environment configuration

### ✅ Phase 1: Storage Schema + Migrations
- [x] Database models (17 tables)
- [x] Alembic migrations
- [x] SQLAlchemy ORM setup
- [x] Database connection and session management

### ✅ Phase 2: Job fetch → filter → dedup
- [x] **Job Fetcher Service**: Scrapes jobs from LinkedIn, Indeed, etc.
- [x] **Job Filter Service**: Filters jobs by location, salary, job type, etc.
- [x] **Job Deduplicator Service**: Removes duplicate jobs across sources
- [x] **Job Pipeline Service**: Orchestrates the complete fetch→filter→dedup process
- [x] **API Endpoints**: Updated jobs and searches endpoints
- [x] **Database Migration**: Complete schema with all job-related tables

### ✅ Phase 3: JD Parser + Fit Scoring
- [x] AI-powered job description parsing (mock-first, robust JSON parsing)
- [x] Skill extraction and requirement analysis
- [x] Job-fit scoring algorithm (deterministic embeddings)
- [x] Profile-to-job matching

### ✅ Phase 4: Tailoring Engine
- [x] Resume tailoring (ATS text + structured answers)
- [x] Cover letter generation (mock-first)
- [x] ATS optimization artifacts persisted

### ✅ Phase 5: Apply Agent
- [x] Browser automation prefill-and-pause (Playwright optional)
- [x] Screenshot artifact capture and persistence
- [x] Multi-step handling scaffold

### ✅ Phase 6: Providers & Policies
- [x] Encrypted provider connections (AES-GCM)
- [x] Provider policies CRUD and filtering
- [x] Test connection endpoint
- [x] Frontend Providers page (list/create/test connections; list/create policies)

### 📋 Phase 7: Application Tracker
- [ ] Application status tracking
- [ ] Email monitoring
- [ ] Follow-up automation

### 📋 Phase 8: Telemetry & Security
- [ ] Usage analytics
- [ ] Security hardening
- [ ] Performance monitoring

## 🧪 Testing Phase 2

To test the completed Phase 2 functionality:

### 1. Setup the Environment
```bash
# Clone and setup the project
git clone <repository-url>
cd job-application-automation

# Run the setup script
python setup.py
```

### 2. Initialize the Database
```bash
cd backend
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head
```

### 3. Test the Job Pipeline
```bash
# Run the Phase 2 test script
python test_phase2.py
```

This will:
- Create a test user and saved search
- Run the complete job pipeline (fetch → filter → dedup)
- Verify the results in the database
- Clean up test data

### 4. Manual Testing via API
```powershell
# Backend (PowerShell)
cd backend
if (Test-Path .venv312\Scripts\Activate.ps1) { . .\.venv312\Scripts\Activate.ps1 }
$env:PYTHONPATH = (Get-Location).Path
python -m alembic upgrade head
python -m uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd ../frontend
pnpm install
pnpm run dev -- --host 127.0.0.1 --port 3000 --strictPort
```

Then visit:
- Backend API docs: http://localhost:8000/docs
- Frontend: http://localhost:3000

If you plan to use automation features (Agent, Auto Apply) locally, install Playwright browsers:

```powershell
cd backend
python -m playwright install
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the `backend` directory:

```env
# Database
DATABASE_URL=sqlite:///./job_automation.db

# Security
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=11520

# AI Models
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
OLLAMA_BASE_URL=http://localhost:11434

# Providers (mock-first defaults)
FETCHER_MODE=mock
MODEL_PROVIDER=mock

# Live fetchers (optional)
# Comma-separated lists
GREENHOUSE_COMPANIES=airbnb,openai
LEVER_COMPANIES=vercel,netlify
WORKDAY_COMPANIES=
ASHBY_COMPANIES=
SMARTRECRUITERS_COMPANIES=
TALEO_COMPANIES=

# Browser Automation
PLAYWRIGHT_HEADLESS=true
PLAYWRIGHT_TIMEOUT=30000
APPLY_AUTOMATION_ENABLED=false

# Job Board APIs (optional)
LINKEDIN_EMAIL=your_linkedin_email
LINKEDIN_PASSWORD=your_linkedin_password
INDEED_API_KEY=your_indeed_api_key

# Storage
STORAGE_TYPE=local
STORAGE_PATH=./storage

# Optional S3 storage
# S3_BUCKET=your-bucket
# S3_ACCESS_KEY=...
# S3_SECRET_KEY=...
# S3_REGION=...
# S3_ENDPOINT_URL=https://s3.your-cloud.example

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Optional Redis cache/queue
# REDIS_URL=redis://redis:6379/0

# OAuth (optional)
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=http://localhost:3000/oauth/callback
```

## 📚 API Documentation

### Job Pipeline Endpoints

#### Fetch Jobs
```http
POST /api/v1/jobs/fetch?search_id=1
```

#### Get Jobs
```http
GET /api/v1/jobs/?search_id=1&limit=50
```

#### Get Job Statistics
```http
GET /api/v1/jobs/stats/summary
```

#### Run Saved Search
```http
POST /api/v1/searches/{search_id}/run
```

#### Get Search Statistics
```http
GET /api/v1/searches/{search_id}/stats
```

### Saved Search Management

#### Create Search
```http
POST /api/v1/searches/
{
  "name": "Python Developer",
  "keywords": "[\"python\", \"software engineer\"]",
  "location": "San Francisco, CA",
  "salary_min": 100000,
  "salary_max": 200000,
  "job_type": "full-time",
  "remote_preference": "hybrid",
  "sources": "[\"linkedin\", \"indeed\"]"
}
```

### Providers

List connections
```http
GET /api/v1/providers/
```

Create connection
```http
POST /api/v1/providers/
{
  "provider_name": "openai",
  "account_label": "main-openai",
  "credentials": {"api_key": "sk-..."}
}
```

Test connection
```http
POST /api/v1/providers/test?connection_id=1
```

List policies
```http
GET /api/v1/providers/policies?connection_id=1
```

Create policy
```http
POST /api/v1/providers/policies
{
  "connection_id": 1,
  "policy_type": "usage_limit",
  "policy_json": {"daily_tokens": 100000}
}
```

## 🏃‍♂️ Quick Start

Windows (PowerShell) quick start:

1) Backend env and deps

```powershell
cd backend
Copy-Item .env.example .env -Force
if (Test-Path .venv312\Scripts\Activate.ps1) { . .\.venv312\Scripts\Activate.ps1 } else { python -m venv .venv312; . .\.venv312\Scripts\Activate.ps1 }
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m alembic upgrade head
```

2) Run servers

```powershell
# Backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Frontend (new terminal)
cd ../frontend
pnpm install
pnpm run dev -- --host 127.0.0.1 --port 3000 --strictPort
```

3) Verify
- API docs: http://127.0.0.1:8000/docs
- Frontend: http://127.0.0.1:3000

Optional single-command bootstrap: `backend/RUN.local.ps1`

### Stripe setup (optional)
- Set in `backend/.env`:
  - BILLING_PROVIDER=stripe
  - STRIPE_SECRET_KEY=sk_live_or_test...
  - STRIPE_PUBLISHABLE_KEY=pk_live_or_test...
  - STRIPE_WEBHOOK_SECRET=whsec_...
  - STRIPE_PRICE_PRO=price_...
  - STRIPE_PRICE_TEAM=price_...
- In Stripe Dashboard create prices for your Pro/Team plans and paste IDs.
- Expose webhook locally (optional): `stripe listen --forward-to localhost:8000/api/v1/billing/webhooks/stripe`

## 🧪 Production Deployment

Minimal single-host deployment (Docker):

1) Create `backend/.env` from `.env.example` and set production secrets.
2) Build and run backend container:

```powershell
docker compose up --build -d
```

3) Serve the frontend as static files (e.g., Vercel/Netlify) or a simple host:

```powershell
cd frontend
pnpm install
pnpm build
# Serve dist/ with any static host or copy behind Nginx
```

4) Configure reverse proxy (Nginx/Cloudflare) to route `/api/` to backend and all other paths to the frontend site.

Notes:
- Switch DATABASE_URL to Postgres for production.
- Set ALLOWED_HOSTS and FRONTEND_URL/BACKEND_URL appropriately.
- Add HTTPS and secrets rotation.

Docker (backend only) quick start:

```powershell
docker compose up --build -d
```

Production stack (Postgres + Nginx):

```powershell
docker compose -f docker-compose.prod.yml up --build -d
```

## 🤖 AI Agents

### MVP (6 agents)
1. **Profile Curator**: Manages user profiles and preferences
2. **Job Fetcher**: Scrapes job postings from various sources
3. **JD Parser**: Extracts requirements using LLMs
4. **Rank & Dedup**: Filters and deduplicates jobs
5. **Tailoring Agent**: Generates tailored resumes/cover letters
6. **Apply Agent**: Automates application submission

### Full Product (12 agents)
Adds: Outreach, Follow-up, Interview Coach, Learning Coach, Compliance Guard, Analytics

## 📊 Database Schema

### Core Tables
- **users**: User accounts and authentication
- **profiles**: Professional profiles with skills, experience
- **saved_searches**: User-defined job search criteria
- **jobs_raw**: Raw job postings from various sources
- **jobs_clean**: Cleaned and standardized job data
- **parsed_jobs**: AI-extracted job requirements and details
- **job_fit**: Calculated fit scores between jobs and profiles
- **applications**: Job application tracking
- **embeddings_***: Vector embeddings for semantic search
- **llm_usage**: AI model usage tracking
- **events**: System event logging

## 🔒 Security

- JWT-based authentication
- Password hashing with bcrypt
- CORS configuration
- Rate limiting
- Input validation with Pydantic
- SQL injection protection via SQLAlchemy

## 📈 Monitoring

- Structured logging with structlog
- LLM usage tracking and cost monitoring
- Application performance metrics
- Error tracking and alerting
- User activity analytics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This tool is for educational and personal use only. Please respect job sites' terms of service and robots.txt files. Use responsibly and in accordance with applicable laws and regulations.

## 🎯 Next Steps

Phase 2 is now complete! The job pipeline can:
- ✅ Fetch jobs from LinkedIn and Indeed
- ✅ Filter jobs by location, salary, job type, etc.
- ✅ Deduplicate jobs across sources
- ✅ Store clean job data in the database
- ✅ Provide API endpoints for job management

All core phases up to Providers & Policies are complete. Use the Providers page in the UI to add/test connections and manage usage policies.
