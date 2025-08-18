# AI Talent Match

> AI-powered recruiter ↔ candidate matchmaking platform

[![CI](https://github.com/usamasohail-git/ai-talent-match/actions/workflows/ci.yml/badge.svg)](https://github.com/usamasohail-git/ai-talent-match/actions/workflows/ci.yml)

## Overview

AI Talent Match is a two-sided hiring marketplace that uses AI to connect candidates with their ideal roles and help recruiters find top talent. The platform features:

- **AI-Powered Matching** — Multi-layer matching engine (hard filters → semantic similarity → weighted scoring)
- **Smart Resume Parsing** — Upload PDF/DOCX and our AI extracts skills, experience, and generates a rich persona
- **Natural Language Search** — Semantic search powered by Sentence Transformers and pgvector
- **LLM-Powered Personas** — Generate candidate and job personas using OpenAI, Anthropic, or OpenRouter
- **Explainable Matches** — Every match comes with score breakdowns and human-readable reasons
- **Real-Time Notifications** — In-app notification system for matches, applications, and updates

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.13, FastAPI, SQLAlchemy 2.x (async), Pydantic v2 |
| **Frontend** | React 18, TypeScript, Vite, TailwindCSS, Zustand |
| **Database** | PostgreSQL 16 + pgvector |
| **Queue** | Celery + Redis |
| **AI/ML** | Sentence Transformers, OpenAI, Anthropic, OpenRouter |
| **Storage** | AWS S3 / MinIO (local dev) |
| **Infrastructure** | Docker, Terraform, AWS ECS Fargate |
| **CI/CD** | GitHub Actions |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for frontend dev)
- Python 3.13+ (for backend dev without Docker)

### Running Locally

```bash
# Clone the repo
git clone https://github.com/usamasohail-git/ai-talent-match.git
cd ai-talent-match

# Copy environment file
cp .env.example .env

# Start all services
docker compose up -d

# Run migrations
docker compose exec backend alembic upgrade head

# The API is now available at http://localhost:8000
# API docs at http://localhost:8000/docs

# For frontend development
cd frontend
npm install
npm run dev
# Frontend at http://localhost:5173
```

### Running Without Docker

```bash
# Backend
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login |
| POST | `/api/v1/auth/refresh` | Refresh token |
| GET | `/api/v1/auth/me` | Current user |
| GET/POST | `/api/v1/candidates/me` | Candidate profile |
| GET/POST | `/api/v1/companies/` | Company CRUD |
| GET/POST | `/api/v1/jobs/` | Job listings |
| POST | `/api/v1/resumes/upload` | Upload resume |
| GET | `/api/v1/matching/matches/me` | My matches |
| POST | `/api/v1/matching/apply` | Apply to job |
| POST | `/api/v1/search/jobs` | Semantic job search |
| POST | `/api/v1/search/candidates` | Semantic candidate search |
| GET | `/api/v1/notifications/` | Notifications |
| GET | `/api/v1/admin/stats` | Platform stats |

Full API documentation available at `/docs` (Swagger UI) or `/redoc`.

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────────┐
│   Frontend   │────▶│   FastAPI    │────▶│  Service Layer   │
│  React/Vite  │     │   API v1     │     │  Business Logic  │
└──────────────┘     └──────────────┘     └────────┬─────────┘
                                                   │
                     ┌─────────────────────────────┼────────────────────┐
                     │                             │                    │
               ┌─────▼──────┐            ┌─────────▼──────┐    ┌───────▼──────┐
               │ PostgreSQL  │            │  Redis/Celery  │    │  S3/MinIO    │
               │ + pgvector  │            │  Task Queue    │    │  Storage     │
               └────────────┘            └────────────────┘    └──────────────┘
                                                   │
                                          ┌────────▼─────────┐
                                          │   AI Services    │
                                          │ Embeddings, LLM  │
                                          │ Matching Engine  │
                                          └──────────────────┘
```

## Project Structure

```
.
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Security, middleware, logging
│   │   ├── db/             # Models, repositories, migrations
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic, AI services
│   │   └── main.py         # Application entry
│   ├── workers/            # Celery tasks
│   └── tests/              # Backend tests
├── frontend/               # React frontend
│   └── src/
│       ├── components/     # Reusable components
│       ├── pages/          # Page components
│       ├── stores/         # Zustand stores
│       └── lib/            # API client, utilities
├── infrastructure/         # Terraform, Docker
├── .github/workflows/      # CI/CD pipelines
└── docs/                   # Documentation
```

## Testing

```bash
# Backend tests
cd backend
python -m pytest tests/ -v --tb=short

# With coverage
python -m pytest tests/ -v --cov=app --cov-report=html
```

## Deployment

The infrastructure is defined with Terraform for AWS ECS Fargate. See `infrastructure/terraform/main.tf`.

```bash
cd infrastructure/terraform
terraform init
terraform plan
terraform apply
```

## License

MIT
