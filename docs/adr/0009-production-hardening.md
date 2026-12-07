# ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics

- Status: accepted
- Date: 2026-12-07

## Context

Plan M7 ("production hardening") asks for measured latency and cost, monitoring, backups with
restore tests, retention and deletion workflows, release gates and runbooks. Payment, legal and
an operational review before a public launch are outside this step.

## Decisions

**Start-up without downtime.** The container used to run the knowledge sync before uvicorn, so
the API was unreachable for the whole sync, and for minutes on the first start while the
embedding model downloaded. Now only migrations and the seed run first. A background thread
(`app/ai/rag/warmup.py`, `KNOWLEDGE_SYNC_ON_START=true` in Docker) loads the model and syncs
Qdrant.
- Meanwhile `/health/ready` reports `knowledge: starting` ("degraded", still 200), and the chat
  answers without knowledge instead of waiting (`retrieve(wait_for_model=False)`).
- `get_embedder()` is now thread-safe, so the model is never loaded twice.
- An empty or missing `knowledge/` fails the sync instead of wiping the index.
- Measured: API up 16 s after container start, knowledge ready at 22 s.

**Retention** (`app/services/retention.py`). The periods are defaults in settings, to be
confirmed by the owner's privacy review:

| Data | Kept |
|---|---|
| guest content (designs, uploads, chats, quotes) | until the guest session expires (7 days) |
| conversations | 90 days after the last message |
| quotes | 365 days |
| contact requests (name, email, phone) | 365 days |
| sessions | until expiry |
| audit events | kept (no customer content) |

`python -m app.cli cleanup [--dry-run]`, plus a daily run inside the API (one process; with
several replicas this becomes a scheduled job). Uploaded files are deleted with their rows. Every
run writes a `retention.purge` audit event with counts only. Langfuse traces follow the
retention set in the Langfuse project; they hold pseudonymous ids and masked text (M2).

**"Delete my data"** (`POST /api/v1/auth/erase`, page "Moje data").
- A guest deletes everything the session owns, plus its contact requests.
- A customer must confirm with their password and deletes the account, so everything owned by
  it goes too.
- Audit events stay but lose the link to the user; a `data.erased` event records counts only.
- Admin accounts are refused (operator task), so nobody locks out the shop by accident.
- The browser forgets the chat id and starts fresh.

**Backups** (`scripts/backup.sh`, `scripts/restore.sh`).
- `pg_dump -Fc` plus a tar of the uploads volume. Qdrant is derived data and is not backed up.
- The default restore mode is a **restore test**: it loads the dump into a scratch database,
  compares row counts with the live one, prints the schema revision and drops the scratch
  database.
- A live restore needs `CONFIRM=yes` and a stopped API.
- Verified on the dev stack (2026-12-07): all 9 tables matched, uploads archive complete.

**AI metrics** (`GET /api/v1/admin/ai-metrics?days=7`, admin only). Computed from stored turn
metadata, never from customer text:
- turns and conversations;
- outcomes and error rate;
- p50/p95 latency and time to first token;
- tokens and cache-read share;
- estimated cost per conversation and per turn;
- fallbacks, guard blocks and flags;
- retrieval status;
- per-tool calls, errors and denials.

Langfuse keeps the per-trace detail. No separate monitoring stack for one process.

**Runbook** (`docs/operations.md`): release gates, rollback, backups, incident playbooks.

## Consequences

- Retention periods and the privacy text on the "Moje data" page must change together. The
  settings are the source; the page text is static for now.
- The in-process scheduler and the in-memory rate limiter assume one API process. Scaling out
  needs a scheduled job and a shared store (already noted in M2).
- Restore tests are manual. A scheduled restore test belongs to real hosting, together with
  off-site, encrypted backup storage.
- Not covered yet: Playwright end-to-end tests in CI, alerting, payment and legal review.
