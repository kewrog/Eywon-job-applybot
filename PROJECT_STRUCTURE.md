# Project Structure

## Overview
This is a full-stack AI-powered job application automation platform with a FastAPI backend and React frontend.

## Directory Structure

```
job-application-automation/
├── README.md                    # Main project documentation
├── PROJECT_STRUCTURE.md         # This file - detailed structure
├── setup.py                     # Automated setup script
├── backend/                     # FastAPI backend application
│   ├── requirements.txt         # Python dependencies
│   ├── .env.example            # Environment variables template
│   ├── alembic.ini             # Database migration config
│   ├── app/                    # Main application package
│   │   ├── __init__.py
│   │   ├── main.py             # FastAPI app entry point
│   │   ├── core/               # Core configuration and utilities
│   │   │   ├── __init__.py
│   │   │   ├── config.py       # Settings and configuration
│   │   │   ├── database.py     # Database connection and session
│   │   │   └── logging.py      # Structured logging setup
│   │   ├── models/             # SQLAlchemy database models
│   │   │   ├── __init__.py
│   │   │   ├── user.py         # User and profile models
│   │   │   ├── job.py          # Job-related models
│   │   │   ├── application.py  # Application tracking models
│   │   │   ├── embedding.py    # Vector embedding models
│   │   │   └── telemetry.py    # Usage and event tracking
│   │   ├── schemas/            # Pydantic request/response models
│   │   │   ├── __init__.py
│   │   │   ├── auth.py         # Authentication schemas
│   │   │   ├── profile.py      # Profile schemas
│   │   │   ├── job.py          # Job schemas
│   │   │   ├── application.py  # Application schemas
│   │   │   ├── search.py       # Search schemas
│   │   │   └── telemetry.py    # Telemetry schemas
│   │   ├── api/                # API routes and endpoints
│   │   │   ├── __init__.py
│   │   │   ├── deps.py         # API dependencies
│   │   │   └── v1/             # API version 1
│   │   │       ├── __init__.py
│   │   │       ├── api.py      # Main API router
│   │   │       └── endpoints/  # Individual endpoint modules
│   │   │           ├── __init__.py
│   │   │           ├── auth.py      # Authentication endpoints
│   │   │           ├── users.py     # User management
│   │   │           ├── profiles.py  # Profile management
│   │   │           ├── jobs.py      # Job management
│   │   │           ├── applications.py # Application tracking
│   │   │           ├── searches.py  # Saved searches
│   │   │           └── telemetry.py # Usage analytics
│   │   ├── services/           # Business logic services (future)
│   │   ├── agents/             # AI agents (future)
│   │   └── utils/              # Utility functions (future)
│   └── alembic/                # Database migrations
│       ├── env.py              # Migration environment
│       ├── script.py.mako      # Migration template
│       └── versions/           # Migration files
├── frontend/                   # React frontend application
│   ├── package.json            # Node.js dependencies
│   ├── vite.config.ts          # Vite configuration
│   ├── tailwind.config.js      # Tailwind CSS config
│   ├── postcss.config.js       # PostCSS configuration
│   ├── index.html              # Main HTML file
│   └── src/                    # Source code
│       ├── main.tsx            # React entry point
│       ├── App.tsx             # Main App component
│       ├── index.css           # Global styles
│       ├── lib/                # Utility libraries
│       │   └── api.ts          # API client configuration
│       ├── contexts/           # React contexts
│       │   └── AuthContext.tsx # Authentication context
│       ├── components/         # Reusable components
│       │   ├── Layout.tsx      # Main layout with sidebar
│       │   └── ProtectedRoute.tsx # Route protection
│       └── pages/              # Page components
│           ├── Dashboard.tsx   # Dashboard overview
│           ├── Login.tsx       # Login page
│           ├── Register.tsx    # Registration page
│           ├── Profile.tsx     # Profile management
│           ├── Jobs.tsx        # Job browsing
│           ├── Applications.tsx # Application tracking
│           └── Searches.tsx    # Saved searches
└── docs/                       # Documentation (future)
	docker-compose.prod.yml       # Production stack with Postgres + Nginx
```

## Key Components

### Backend (FastAPI)

#### Core Modules
- **config.py**: Centralized configuration management using Pydantic Settings
- **database.py**: SQLAlchemy database connection and session management
- **logging.py**: Structured logging with structlog

#### Database Models
- **User/Profile**: User authentication and professional profile data
- **Job Models**: Raw job data, cleaned jobs, parsed jobs, and fit scoring
- **Application Models**: Application tracking and automation logs
- **Embedding Models**: Vector storage for semantic search
- **Telemetry Models**: Usage tracking and analytics

#### API Structure
- **Authentication**: JWT-based auth with OAuth2 support
- **User Management**: Profile CRUD operations
- **Job Management**: Job fetching, parsing, and fit scoring
- **Application Tracking**: Application lifecycle management
- **Search Management**: Saved search criteria and scheduling
- **Telemetry**: Usage analytics and monitoring

### Frontend (React + TypeScript)

#### Core Features
- **Authentication**: Login/register with JWT token management
- **Responsive Layout**: Sidebar navigation with mobile support
- **Form Handling**: React Hook Form with validation
- **State Management**: React Query for server state
- **Styling**: Tailwind CSS with custom components

#### Pages
- **Dashboard**: Overview with statistics and quick actions
- **Authentication**: Login and registration forms
- **Profile**: Professional profile management (placeholder)
- **Jobs**: Job browsing and analysis (placeholder)
- **Applications**: Application tracking (placeholder)
- **Searches**: Saved search management (placeholder)

## Database Schema

### Core Tables
1. **users**: User authentication and basic info
2. **profiles**: Professional profile data
3. **skills**: User skills and competencies
4. **projects**: Work experience and projects
5. **certifications**: Professional certifications

### Job Tables
6. **saved_searches**: User search criteria and scheduling
7. **jobs_raw**: Raw scraped job data
8. **jobs_clean**: Standardized job information
9. **parsed_jobs**: AI-extracted job requirements
10. **job_fit**: Job fit scoring for users

### Application Tables
11. **applications**: Application tracking
12. **application_steps**: Individual automation steps
13. **artifacts**: Files and documents

### Analytics Tables
14. **embeddings_profile**: User profile vectors
15. **embeddings_jobs**: Job description vectors
16. **llm_usage**: AI model usage tracking
17. **events**: System event logging

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **Alembic**: Database migrations
- **Pydantic**: Data validation and settings
- **Playwright**: Browser automation
- **OpenAI/Anthropic**: AI model integration
- **APScheduler**: Task scheduling

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type safety
- **Vite**: Build tool and dev server
- **Tailwind CSS**: Utility-first styling
- **React Router**: Client-side routing
- **React Query**: Server state management
- **React Hook Form**: Form handling

### Development Tools
- **ESLint**: Code linting
- **Prettier**: Code formatting
- **Husky**: Git hooks (future)

## Development Workflow

1. **Setup**: Run `python setup.py` to initialize the project
2. **Backend**: Start with `cd backend && uvicorn app.main:app --reload`
3. **Frontend**: Start with `cd frontend && npm run dev`
4. **Database**: Migrations handled by Alembic
5. **Testing**: Unit and integration tests (future)

## Next Steps (MVP Roadmap)

### Phase 1: Storage Schema ✅
- Database models and migrations
- Basic CRUD operations

### Phase 2: Job Fetching
- Web scraping infrastructure
- Job board integrations
- Deduplication logic

### Phase 3: AI Integration
- Job description parsing
- Fit scoring algorithms
- Resume tailoring

### Phase 4: Automation
- Browser automation setup
- Application submission
- Status tracking

### Phase 5: Scheduling
- Automated job searches
- Time window management
- Rate limiting

## Security Considerations

- JWT token authentication
- Password hashing with bcrypt
- CORS configuration
- Input validation with Pydantic
- Rate limiting
- Environment variable management
- API key encryption (future)

## Deployment

### Development
- SQLite database
- Local file storage
- Development server

### Production
- PostgreSQL with pgvector
- S3-compatible storage
- Docker containerization
- Environment-specific configs
