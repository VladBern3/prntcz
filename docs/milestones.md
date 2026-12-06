# Milestone checklist

Order and scope: see [ADR 0001](adr/0001-stack.md). Only mark items done when tests pass.

## M0 — Foundation ✅
- [x] Repository inspected; decisions recorded in ADR 0001
- [x] Backend scaffold (FastAPI, settings, DB engine, request-id middleware)
- [x] Alembic configured (URL from env), baseline migration
- [x] `/health` and `/health/ready` (Qdrant outage → degraded, DB outage → 503)
- [x] Frontend scaffold (Vue 3, Vite, TS, Router, Pinia, i18n cs/en, Tailwind) with API status page
- [x] Docker Compose: Postgres 18, Qdrant 1.20, backend (loopback-only ports)
- [x] Lint/format/test: ruff + pytest, ESLint + vue-tsc + Vitest
- [x] CI workflow (GitHub Actions) incl. migration round-trip and integration tests
- [x] `.env.example`, `.gitignore` (no secrets in Git), README with startup commands

## M1 — Catalog, identity, designer, feedback
- [ ] Guest sessions (unguessable, expiring), customer/admin roles, ownership checks
- [ ] Product/variant models, t-shirt seed (colors, sizes), catalog API + page
- [ ] Simple designer: upload logo (validated), place on front/back, persist design revisions
- [ ] Feedback form + `POST /api/v1/feedback` (with optional WhatsApp consent checkbox)

## M2 — prnter chat + tracing
## M3 — RAG (Qdrant)
## M4 — Tools + permissions
## M5 — Prompt-injection defence + evals
## M6 — Caching
## M7 — MCP + WhatsApp (mock)

## Known limitations / open business decisions
- Real support phone number (placeholder in `.env`)
- Real prices, decoration methods, print areas
- Contracts/policies text (synthetic documents will be used for development)
