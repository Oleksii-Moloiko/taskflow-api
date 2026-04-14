# TaskFlow API

TaskFlow API is a production-style FastAPI backend for a task management SaaS product. It covers authentication, authorization, project and task workflows, background jobs, caching, rate limiting, migrations, Dockerized local infrastructure, and automated tests.

## Status

The project is currently at MVP stage and is ready for local demo, portfolio presentation, or further feature work.

## Tech Stack

- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Redis
- Celery
- MailHog
- Docker Compose
- Pytest

## Features

- JWT authentication with access and refresh tokens
- User registration, login, token refresh, and current-user endpoint
- Role-based access control with `admin` and `user`
- Project CRUD endpoints
- Task CRUD endpoints with filtering, sorting, and pagination
- Redis-backed caching for list endpoints
- Redis-backed rate limiting for public/auth routes
- Celery background jobs for email notifications
- Health check endpoint for database and Redis
- Swagger documentation at `/docs`

## Project Structure

```text
app/
  api/        # Routers and dependencies
  core/       # Settings, security, logging, rate limiting, cache
  db/         # Database, Redis, session management
  models/     # SQLAlchemy models
  schemas/    # Pydantic schemas
  services/   # Business logic
  tasks/      # Celery app and background jobs
tests/
alembic/
docs/
```

## Quick Start

1. Copy `.env.example` to `.env`.
2. Start the local stack:

```bash
docker-compose up --build
```

3. Apply database migrations:

```bash
docker-compose exec app alembic upgrade head
```

4. Open local services:

- API docs: `http://localhost:8000/docs`
- MailHog: `http://localhost:8025`

## Local Development

Install dependencies locally if you want to run the app or tests without Docker:

```bash
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn app.main:app --reload
```

Run tests:

```bash
pytest
```

## Main Endpoints

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `GET /api/v1/auth/me`
- `GET /api/v1/users`
- `POST /api/v1/projects`
- `GET /api/v1/projects`
- `POST /api/v1/tasks`
- `GET /api/v1/tasks`
- `GET /api/v1/health`

## Architecture Notes

- Routers handle HTTP concerns only.
- Services hold business logic and database workflows.
- Schemas define request and response contracts.
- Redis is used for throttling and caching.
- Celery moves slow side effects out of the request-response cycle.

## Tests

Current automated coverage includes:

- auth flow
- current user endpoint
- refresh token validation
- project CRUD flow
- admin user listing
- task CRUD and filtering

## Interview Pitch

I built a production-style FastAPI backend for a task management SaaS product. It includes JWT auth with refresh tokens, role-based access control, PostgreSQL with SQLAlchemy, Redis for caching and rate limiting, Celery for background jobs, Dockerized infrastructure, migrations, and automated tests.
