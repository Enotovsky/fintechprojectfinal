# Credit Scoring and Credit Risk Prediction MVP

Production-minded monorepo MVP for loan application decisioning.

## Stack

- **Backend:** Python 3.11, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL, Pydantic v2, JWT auth, scikit-learn, pandas, numpy, joblib, pytest
- **Frontend:** Next.js, TypeScript, Tailwind, React Query, Axios, React Hook Form, Zod
- **Infra/Tooling:** Docker, docker-compose, .env, ruff, black, isort, mypy

## Functional Scope

- Auth with roles: `APPLICANT`, `CREDIT_MANAGER`, `RISK_ANALYST`, `ADMIN`
- Applicant profile
- Credit application CRUD + submission
- Document upload
- Scoring pipeline with hard rules + ML PD model
- Decision engine with configurable thresholds
- Admin dashboard APIs/UI for review, manual decisions, and auditability
- Full audit logs for critical actions

## Monorepo Structure

- `backend/` — FastAPI app + ML + Alembic + tests
- `frontend/` — Next.js dashboard and applicant portal
- `docker-compose.yml` — local orchestration

## Quick Start

1. Copy env file:

```bash
cp .env.example .env
```

2. Run services:

```bash
docker compose up --build
```

3. Backend API docs:

- http://localhost:8000/docs

4. Frontend:

- http://localhost:3000

## Demo Accounts

After seeding demo data:

- `admin@credit.local` / `AdminPass123!`
- `manager@credit.local` / `ManagerPass123!`
- `analyst@credit.local` / `AnalystPass123!`
- `applicant@credit.local` / `ApplicantPass123!`

## Backend Commands

Inside backend container:

```bash
alembic upgrade head
python scripts/seed_demo_data.py
python -m app.ml.train_model
pytest -q
```

## Core Flow

1. Applicant registers and creates a profile.
2. Applicant creates a draft application.
3. Applicant uploads at least one document.
4. Applicant submits the application.
5. Platform validates, builds features, runs hard rules, then ML inference.
6. Decision, score artifacts, feature snapshots, and audit logs are persisted.
7. Admins and risk users inspect `/admin/applications/{id}` and can set manual decisions.

## Decision Thresholds

Configurable via env:

- `DECISION_THRESH_APPROVE=0.08`
- `DECISION_THRESH_MANUAL=0.20`

Decision mapping:

- `PD < APPROVE` => `APPROVE`
- `APPROVE <= PD <= MANUAL` => `MANUAL_REVIEW`
- `PD > MANUAL` => `REJECT`

## Security Notes

- Change `JWT_SECRET_KEY` before any non-local usage.
- Uploaded files are stored server-side with randomized names.
- Role checks are enforced on sensitive endpoints.
- All decisioning and manual review actions are audited.
