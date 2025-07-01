# AI Talent Match

AI-powered recruiter ↔ candidate matchmaking platform.

## Status

🚧 Under Development

## Overview

AI Talent Match is a two-sided hiring marketplace that leverages modern AI to connect candidates with recruiters through intelligent matching, persona generation, and explainable recommendations.

## Tech Stack

- **Backend**: Python 3.13, FastAPI, SQLAlchemy 2.x, Celery
- **Frontend**: React, TypeScript, Vite, TailwindCSS
- **Database**: PostgreSQL with pgvector
- **Queue**: Celery + Redis
- **AI**: Sentence Transformers, LLM abstraction layer
- **Infrastructure**: AWS ECS Fargate

## Getting Started

See [LOCAL_DEVELOPMENT.md](docs/LOCAL_DEVELOPMENT.md) for setup instructions.
