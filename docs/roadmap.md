# TaskFlow API Roadmap

## Goal

Build a portfolio-ready SaaS API for task management with authentication, roles, CRUD features, background jobs, caching, rate limiting, and production-friendly tooling.

## Milestones

### 1. Foundation

- Set up FastAPI project structure with API versioning.
- Add centralized configuration for app, database, Redis, JWT, rate limits, and SMTP.
- Prepare PostgreSQL and Redis connections.
- Add lifecycle management, logging, Docker services, and dependency-aware health check.

### 2. Authentication and Authorization

- Create user model and database migrations.
- Implement registration, login, refresh token rotation, and password hashing.
- Add role-based permissions for `admin` and `user`.

### 3. Core Domain

- Create projects and tasks modules.
- Add CRUD endpoints for users, projects, and tasks.
- Model ownership, assignment, and project membership rules.

### 4. API Quality

- Add filtering, sorting, and pagination for list endpoints.
- Introduce request validation and consistent error responses.
- Improve Swagger/OpenAPI descriptions for interview demos.

### 5. Reliability and Performance

- Add Redis caching for expensive reads.
- Add rate limiting for public/auth endpoints.
- Introduce structured application logs.

### 6. Background Processing

- Configure Celery with Redis broker.
- Add email notifications for registration and task updates.
- Move slow or non-critical work to background jobs.

### 7. Delivery

- Add Alembic migrations, tests, and CI-friendly commands.
- Finalize Docker Compose for local development.
- Prepare demo scenarios and interview talking points.

## Talking Points

- The project was built in milestones to mirror real product evolution.
- Infrastructure and observability were added before business logic.
- Each next feature reused the shared foundation instead of adding ad-hoc code.
