# Operations runbook

Single-host Docker Compose deployment (Postgres, Qdrant, API, nginx + SPA). Commands run from
the repository root unless noted.

## Release gates

A release goes out only when all of these hold:

1. CI green on the commit:
   - ruff and pytest, including the migration round trip;
   - ESLint, vue-tsc and Vitest;
   - eval fixture checks.
2. Prompt, model or tool changes: the live eval suites affected are at or above the last
   baseline in `evals/README.md` (`cd backend; uv run python -m app.ai.evals ...`). Record the
   new baseline and its cost.
3. Caching or prompt-layout changes: `python -m app.ai.cachebench` shows no cost regression
   (ADR 0007).
4. A fresh backup exists (`scripts/backup.sh`) and its restore test passes
   (`scripts/restore.sh <dump>`).
5. `docs/milestones.md` and the ADRs describe the change. Secrets stay out of Git.

## Deploy and rollback

```sh
git pull && docker compose up -d --build backend frontend   # migrations run on API start
curl -s http://127.0.0.1:8000/health/ready                  # "knowledge": "starting" -> "ok"
```

Rollback, if a release misbehaves:
1. Check out the previous tag and rebuild: `docker compose up -d --build`.
2. If the release added a migration, downgrade it **before** starting the old code:
   `docker compose run --rm backend alembic downgrade -1`. CI tests every migration both ways.
3. If data is damaged: restore the backup taken before the release (below).

## Backups

```sh
scripts/backup.sh                         # backups/prnt-<ts>.dump + -uploads.tar.gz
scripts/restore.sh backups/prnt-<ts>.dump # restore TEST into a scratch DB, compares row counts
```

Live restore (replaces the data):

```sh
docker compose stop backend
CONFIRM=yes scripts/restore.sh backups/prnt-<ts>.dump --live backups/prnt-<ts>-uploads.tar.gz
docker compose start backend
```

- Backups contain customer data. Keep them off Git (`backups/` is ignored), encrypted, and copy
  them off the host.
- Qdrant needs no backup: it is rebuilt from `knowledge/` on start.

## Data retention and erasure

- Automatic: a daily purge inside the API (ADR 0009 lists the periods; settings
  `CHAT_RETENTION_DAYS`, `QUOTE_RETENTION_DAYS`, `FEEDBACK_RETENTION_DAYS`,
  `RETENTION_INTERVAL_HOURS`).
- Manual: `docker compose exec backend python -m app.cli cleanup --dry-run`, then without
  `--dry-run`.
- Customer request by email: ask them to use "Moje data" in the app (it verifies who they are).
  If they cannot, verify ownership of the email first, then
  `docker compose exec backend python -m app.cli erase-user <email>` (writes a `data.erased`
  audit event).

## Monitoring

- `GET /health` (liveness) and `GET /health/ready` (Postgres critical; Qdrant and knowledge
  degrade only).
- `GET /api/v1/admin/ai-metrics?days=7` (admin session) returns:
  - error rate;
  - p50/p95 latency and time to first token;
  - cost per conversation and cache-read share;
  - guard blocks;
  - tool errors.
- Langfuse: per-turn traces, WARNING level for refusals and guard events.
- What to watch:
  - `error_rate` > 5 %;
  - p95 latency > 20 s;
  - `cost_usd.per_conversation` well above the cachebench figure (~$0.08);
  - any `guard.blocked`;
  - tool `denied` that does not come from a test.

## Incident playbooks

| Symptom | Likely cause | Action |
|---|---|---|
| Chat errors `busy` / `unavailable` | Anthropic rate limit or outage | Check status.anthropic.com; the shop works without chat; nothing to restart |
| Chat errors `not_configured` | API key missing/revoked | Set `ANTHROPIC_API_KEY` in `.env`, `docker compose up -d backend` |
| Chat errors `bad_request` everywhere | Credit balance empty or a bad model id | Console billing; `LLM_MODEL` |
| Answers without company facts | Qdrant down or knowledge sync failed (`knowledge: unavailable`) | `docker compose logs backend`; fix `knowledge/`; restart backend |
| `/health/ready` 503 | Postgres down | `docker compose ps`, `docker compose logs postgres`; restore from backup if the volume is lost |
| Suspected key leak | Key in logs/Git/answer | Revoke the key in the Anthropic/Langfuse console, set the new one, restart; the output guard blocks keys in answers (ADR 0006) |
| Guard blocks or injection flags spike | An attack or a false positive | Read the traces (WARNING), add the case to `evals/cases/prnter_m5.json` |
