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
```

### Option A — everything in Docker (simplest)

```powershell
docker compose up -d --build
```

Open **http://localhost:8080** (nginx serves the built frontend and proxies the API).
After code changes, run the same command again to rebuild.

### Option B — development with hot reload

```powershell
docker compose up -d postgres qdrant          # infra only (stop the Docker backend/frontend if running)
cd backend;  uv sync; uv run alembic upgrade head; uv run python -m app.cli seed; uv run uvicorn app.main:app --reload
cd frontend; npm install; npm run dev        # second terminal
```

Open **http://localhost:5173** (Vite dev server, proxies `/api` to :8000).

> Don't run both options at once: the Docker backend and `uvicorn --reload` both want port 8000.

### Useful URLs

| What | URL |
|---|---|
| Shop (Docker) | http://localhost:8080 |
| Shop (dev) | http://localhost:5173 |
| API docs | http://127.0.0.1:8000/docs |
| Readiness | http://127.0.0.1:8000/health/ready |
| Qdrant dashboard | http://127.0.0.1:6333/dashboard |

Stop everything: `docker compose down` (add `-v` to also delete the database and uploads).

Product mockup photos: put `<color>-<side>.png` into `shirtsImages/`, then regenerate the web
versions with `backend/.venv/Scripts/python scripts/build_mockups.py` (see ADR 0002).

Admin accounts are created only from the CLI (never via the API or the assistant):

```powershell
cd backend; uv run python -m app.cli create-admin you@example.com
```

## AI assistant (prnter)

The chat in the bottom-right corner streams answers from Claude (`claude-opus-5-5`, effort `low`).

- **Dev (Option B):** sign in once with `ant auth login` (or set `ANTHROPIC_API_KEY` in `.env`).
- **Docker (Option A):** the container can't see the `ant` profile — set `ANTHROPIC_API_KEY` in `.env`.
- **No key at all:** set `LLM_PROVIDER=fake` in `.env` for an offline echo bot (UI work only).
- **Tracing:** create a free Langfuse Cloud project and set `LANGFUSE_PUBLIC_KEY` /
  `LANGFUSE_SECRET_KEY`. Without them tracing is off. Emails, phones and card numbers are
  masked before export; user ids are pseudonymous hashes.

The system prompt lives in `backend/app/ai/prompts/prnter_v1.md` (versioned; every stored answer
and trace records `prnter@v1#<hash>`). Live evals (real API calls, ~$0.07 per run):

```powershell
cd backend; uv run python -m app.ai.evals     # cases: evals/cases/prnter_m2.json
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
