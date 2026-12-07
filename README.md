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
design/     Juice design sources (HTML mockups, homepage image script)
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
| Database browser (Adminer, dev only) | http://127.0.0.1:8090 (`ADMINER_PORT`) after `docker compose --profile tools up -d adminer`; system PostgreSQL, server `postgres`, user/password/db `prnt` |

Stop everything: `docker compose down` (add `-v` to also delete the database and uploads).

Product mockup photos: put `<color>-<side>.png` into `shirtsImages/`, then regenerate the web
versions with `backend/.venv/Scripts/python scripts/build_mockups.py` (see ADR 0002).

Homepage images (`frontend/public/home/`) are our real mockups with a sample logo; rebuild them
with `cd design/juice; uv run --project ../../backend python make_assets.py`.

Roles (M14, ADR 0012): guest (no account), user (registered customer), worker (orders only),
admin (the whole admin; gives user/worker) and super admin (also manages admins). The first
super admin is created from the CLI; later roles are given in the admin ("Uživatelé",
`/admin/users`) or from the CLI. Never via the assistant:

```powershell
cd backend; uv run python -m app.cli create-admin you@example.com --super
uv run python -m app.cli set-role someone@example.com worker
```

## AI assistant (prnter)

The chat in the bottom-right corner streams answers from Claude (`claude-opus-5-5`, effort `low`).

- **Dev (Option B):** sign in once with `ant auth login` (or set `ANTHROPIC_API_KEY` in `.env`).
- **Docker (Option A):** the container can't see the `ant` profile — set `ANTHROPIC_API_KEY` in `.env`.
- **No key at all:** set `LLM_PROVIDER=fake` in `.env` for an offline echo bot (UI work only).
- **Tracing:** create a free Langfuse Cloud project and set `LANGFUSE_PUBLIC_KEY` /
  `LANGFUSE_SECRET_KEY`. Without them tracing is off. Emails, phones and card numbers are
  masked before export; user ids are pseudonymous hashes.

The system prompt lives in `backend/app/ai/prompts/prnter_v6.md` (versioned; every stored answer
and trace records `prnter@v6#<hash>`).

**Caching (M6, see ADR 0007).** Tools, system prompt and a catalog summary (codes only, no
prices) form a stable prefix cached by the provider for 5 minutes; agent steps reuse the previous
step's prefix. A 3-turn priced conversation costs about half as much ($0.167 → $0.081).
Measure with `cd backend; uv run python -m app.ai.cachebench` (live, ~$0.35). `LLM_PROMPT_CACHE`
turns it off.

**Prompt-injection defence (M5, see ADR 0006).** Injection attempts are flagged in traces; an
answer that leaks the system prompt or a secret is replaced by a refusal; poisoned knowledge
documents are rejected at ingest. `uv run python -m app.ai.evals --judge` adds LLM-judge verdicts.

**Tools (M4, see ADR 0005).** prnter calls server tools for live data: catalog, stock, price
quotes (`calculate_quote`, the only source of prices) and the design open in the designer. It
can *propose* a design change; the customer applies it with the "Použít / Apply" button in the
chat. Prices come from a **demo price list** (`PRICE_LIST`, quotes valid `QUOTE_TTL_DAYS=30`),
so every quote is marked indicative. The same quotes are available at `POST /api/v1/quotes`.

**Knowledge base (RAG, see ADR 0004 and 0011).** Answers are grounded in the published
knowledge documents, embedded locally with `google/embeddinggemma-300m` and stored in Qdrant.
Since M13 the documents live in Postgres and the owner edits them in the admin ("Znalosti",
`/admin/knowledge`): edit questions and answers, or upload a PDF that Claude converts into a
draft (a few cents), preview the changes, publish. Publishing re-embeds only the changed answers
(local model, free). On the first start the table is seeded from `knowledge/*.md` (generated
from the owner's PDFs in `CompanyDocumentsRAG/`). Docker syncs the index in the background on
every backend start; the first start downloads ~1.2 GB of model weights into the `models`
volume. Manually:

```powershell
cd backend
uv run python -m app.ai.rag.ingest                  # sync Qdrant with the published documents
uv run python -m app.ai.rag.ingest --import-files   # first add new knowledge/*.md to the database
uv run python -m app.ai.rag.ingest --dir ../knowledge --dry-run   # check the files only
uv run python -m app.ai.rag.evaluate --model google/embeddinggemma-300m -v   # retrieval hit@k
```

Live evals (real API calls, ~$0.8 per run of all suites; needs Postgres and Qdrant with the synced
knowledge; each case uses a throwaway guest session that is deleted afterwards):

```powershell
cd backend; uv run python -m app.ai.evals     # cases: evals/cases/prnter_*.json
```

## MCP server (M7, see ADR 0008)

The shop's catalog, stock and quote tools are also available to MCP clients such as Claude
Desktop or Claude Code. The server runs locally over stdio and acts for one registered account
(role and permissions from the database, same rules as the chat; nothing listens on the network):

```powershell
cd backend; uv run python -m app.cli create-admin you@example.com   # if you have no account yet
claude mcp add --transport stdio --env MCP_USER_EMAIL=you@example.com prnt-shop -- uv run --directory G:/path/to/prnt/backend python -m app.mcp
```

Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "prnt-shop": {
      "command": "uv",
      "args": ["run", "--directory", "G:/path/to/prnt/backend", "python", "-m", "app.mcp"],
      "env": { "MCP_USER_EMAIL": "you@example.com" }
    }
  }
}
```

It needs the running Postgres (Docker is fine) and reads the backend `.env`. Then ask e.g.
"Kolik stojí 30 černých triček s výšivkou na hrudi?".

## Tests

```powershell
cd backend
uv run ruff check . ; uv run ruff format --check .
uv run pytest   # needs `docker compose up -d postgres qdrant`; uses a separate <db>_test database

cd frontend
npm run lint ; npm run typecheck ; npm test ; npm run build
```

## Orders and admin (M9, see ADR 0010)

Customers order a saved design with the "Objednat" button (no online payment; personal pickup or
a Zásilkovna pickup point). Admins manage orders at http://localhost:8080/admin: list, design
preview, production sizes in mm with DPI, original logo download and the status workflow.
Customers see their designs and orders (with status) in "Moje studio" (`/studio`). Create
an admin with `uv run python -m app.cli create-admin you@example.com --super`, then sign in at
`/admin/login` (non-staff get a 404 on `/admin`; a worker sees only the orders).

The admin has its own layout (sidebar, no shop header and no prnter chat) and is ready for a
separate host: build the frontend with `VITE_ADMIN_HOST=admin.prnt.cz` and point that host at
the same nginx/SPA. Then the admin lives at the root of `admin.prnt.cz` (sign-in at `/login`,
non-admins are sent there) and `/admin` disappears from the shop. Session cookies are
host-only, so the admin host has its own sign-in. Try it locally: put
`VITE_ADMIN_HOST=admin.localhost` into `frontend/.env.local`, restart Vite and open
http://admin.localhost:5173 (Docker: `VITE_ADMIN_HOST=admin.localhost docker compose build frontend`).

"Chaty prnter" in the admin (`/admin/chats`, M12) shows customers' conversations with prnter,
the estimated cost of every answer and what happened behind it (tools, knowledge, guards), and
links to the customer's orders. Opening a conversation is audit-logged.

## Operations (M8, see ADR 0009 and `docs/operations.md`)

- The API starts right after migrations; the knowledge base syncs in the background
  (`/health/ready` shows `knowledge: starting` → `ok`).
- Data retention runs daily; manually: `uv run python -m app.cli cleanup --dry-run`.
- Customers delete their data on the "Moje data" page; operators: `app.cli erase-user <email>`.
- Backups: `scripts/backup.sh`, restore test: `scripts/restore.sh backups/<file>.dump`.
- prnter health and cost: `GET /api/v1/admin/ai-metrics?days=7` (admin session).

## Security notes

- Never commit `.env` or real credentials; use synthetic data only.
- Postgres and Qdrant ports are bound to `127.0.0.1`. Any non-local Qdrant needs an API key and TLS.
- The browser talks only to the backend — never directly to the LLM, Qdrant or the database.
