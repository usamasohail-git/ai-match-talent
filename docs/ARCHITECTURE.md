# AI Talent Match — Architecture

## Overview

AI Talent Match is a modular monolith designed to evolve into microservices.

## System Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   Frontend   │────▶│   API Layer  │────▶│   Services   │
│  React/Vite  │     │   FastAPI    │     │   Business   │
└─────────────┘     └──────────────┘     │    Logic     │
                                          └──────┬───────┘
                                                 │
                    ┌────────────────────────────┼────────────────────────┐
                    │                            │                        │
              ┌─────▼─────┐             ┌────────▼────────┐      ┌───────▼───────┐
              │ PostgreSQL │             │  Redis/Celery   │      │  S3 Storage   │
              │ + pgvector │             │  Task Queue     │      │  (MinIO dev)  │
              └───────────┘             └─────────────────┘      └───────────────┘
```

## Service Modules

| Service | Responsibility |
|---------|---------------|
| `api` | HTTP endpoints, request validation, auth |
| `matching_engine` | Multi-layer candidate-job matching |
| `embedding_service` | Vector embedding generation |
| `document_parser` | Resume PDF/DOCX extraction |
| `persona_service` | LLM-powered persona generation |
| `recommendation_service` | AI-powered recommendations |
| `notification_service` | User notifications |
| `search_service` | Semantic and keyword search |

## Tech Stack

- **Backend**: Python 3.13, FastAPI, SQLAlchemy 2.x
- **Frontend**: React, TypeScript, Vite, TailwindCSS
- **Database**: PostgreSQL 16 with pgvector
- **Queue**: Celery + Redis
- **AI/ML**: Sentence Transformers, OpenAI/Anthropic/OpenRouter
- **Infrastructure**: AWS ECS Fargate
