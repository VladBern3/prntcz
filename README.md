# PRNT.CZ

Merchandise customization (prints & embroidery) with an AI assistant **prnter** in the
bottom-right corner. Pet project focused on AI engineering best practices.

- Roadmap: [`PRNT_DEVELOPMENT_PLAN.md`](PRNT_DEVELOPMENT_PLAN.md)
- Decisions & milestone order: [`docs/adr/0001-stack.md`](docs/adr/0001-stack.md)
- Progress: [`docs/milestones.md`](docs/milestones.md)

## Layout

```text
frontend/   Vue 3 + Vite + TypeScript SPA
backend/    FastAPI (app/), Alembic (migrations/), pytest (tests/)
knowledge/  approved documents for RAG (M3)
evals/      AI evaluation fixtures (M2+)
docs/       ADRs and milestone checklist
compose.yaml  Postgres + Qdrant (+ backend container)
```

## Prerequisites

Docker Desktop (running), [uv](https://docs.astral.sh/uv/), Node 24+.

## Start locally

```powershell
copy .env.example .env

# Option A: everything in Docker (backend without hot reload)
docker compose up -d --build

# Option B: infra in Docker, app locally with hot reload
docker compose up -d postgres qdrant
cd backend;  uv sync; uv run alembic upgrade head; uv run python -m app.cli seed; uv run uvicorn app.main:app --reload
cd frontend; npm install; npm run dev
```

- Frontend: http://localhost:5173
- API docs: http://127.0.0.1:8000/docs
- Readiness: http://127.0.0.1:8000/health/ready
- Qdrant dashboard: http://127.0.0.1:6333/dashboard

Admin accounts are created only from the CLI (never via the API or the assistant):

```powershell
cd backend; uv run python -m app.cli create-admin you@example.com
```

## Tests

```powershell
cd backend
uv run ruff check . ; uv run ruff format --check .
uv run pytest   # needs `docker compose up -d postgres qdrant`; uses a separate <db>_test database

cd frontend
npm run lint ; npm run typecheck ; npm test ; npm run build
```

## Security notes

- Never commit `.env` or real credentials; use synthetic data only.
- Postgres and Qdrant ports are bound to `127.0.0.1`. Any non-local Qdrant needs an API key and TLS.
- The browser talks only to the backend — never directly to the LLM, Qdrant or the database.
