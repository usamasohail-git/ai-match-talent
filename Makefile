.PHONY: help dev up down migrate test lint format

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Development ──────────────────────────────────────────────────

dev: ## Start all services for local development
	docker compose up -d

up: dev ## Alias for dev

down: ## Stop all services
	docker compose down

restart: ## Restart all services
	docker compose down && docker compose up -d

logs: ## Tail logs for all services
	docker compose logs -f

logs-backend: ## Tail backend logs
	docker compose logs -f backend

logs-worker: ## Tail Celery worker logs
	docker compose logs -f celery-worker

# ── Database ─────────────────────────────────────────────────────

migrate: ## Run database migrations
	docker compose exec backend alembic upgrade head

migrate-create: ## Create a new migration (usage: make migrate-create MSG="description")
	docker compose exec backend alembic revision --autogenerate -m "$(MSG)"

migrate-down: ## Rollback last migration
	docker compose exec backend alembic downgrade -1

# ── Testing ──────────────────────────────────────────────────────

test: ## Run backend tests
	cd backend && python -m pytest tests/ -v --tb=short

test-cov: ## Run backend tests with coverage
	cd backend && python -m pytest tests/ -v --cov=app --cov-report=html --cov-report=term

# ── Code Quality ─────────────────────────────────────────────────

lint: ## Run linters
	cd backend && ruff check .
	cd backend && mypy app/

format: ## Format code
	cd backend && ruff format .

# ── Utilities ────────────────────────────────────────────────────

shell: ## Open a shell in the backend container
	docker compose exec backend bash

psql: ## Open PostgreSQL shell
	docker compose exec postgres psql -U postgres -d ai_talent_match

redis-cli: ## Open Redis CLI
	docker compose exec redis redis-cli

create-bucket: ## Create the S3 bucket in MinIO
	docker compose exec minio mc alias set local http://localhost:9000 minioadmin minioadmin
	docker compose exec minio mc mb local/ai-talent-match-uploads --ignore-existing
