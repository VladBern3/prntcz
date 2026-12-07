# ADR 0001 — Stack and milestone order

- Status: accepted
- Date: 2026-12-06

## Context

PRNT.CZ is a pet project for a future print/embroidery business. The owner's goal is to practice
production-grade AI engineering (system prompt, RAG, MCP, permissions, prompt-injection defence,
caching, tracing) on an assistant called **prnter**. The shop itself is secondary.
`PRNT_DEVELOPMENT_PLAN.md` is the full roadmap; this ADR records deviations and choices.

## Decisions

| Area | Choice | Why |
|---|---|---|
| Frontend | **Vue 3 + Vite SPA** (not Nuxt), TypeScript, Vue Router, Pinia, vue-i18n (cs/en), Tailwind 4 | Owner's choice; simpler than Nuxt, SSR/SEO not needed yet. Migration to Nuxt later is feasible. |
| Backend | Python 3.13, FastAPI, Pydantic, SQLAlchemy 2, Alembic, psycopg 3 | As planned. Sync SQLAlchemy for simplicity; FastAPI runs sync endpoints in a threadpool. |
| Python tooling | `uv` (lockfile `uv.lock`), ruff, pytest | Fast, reproducible. |
| Database | PostgreSQL 18 | Source of truth for business data. |
| Vector store | Qdrant v1.20 | RAG knowledge base only — never prices, stock or orders. |
| LLM | Claude via official `anthropic` SDK, **own agent loop on the Messages API** (M2+) | Owner wants to implement permissions, RAG, cache and tracing explicitly; a hosted agent loop would hide them. |
| Embeddings | Local multilingual model via `fastembed` (M3) | Free, offline, supports Czech. Anthropic has no embedding endpoint. |
| Tracing | Langfuse **Cloud** free tier (changed in M2 from self-hosted: too heavy locally; see ADR 0003) | LLM-specific UI: prompts, tool calls, tokens, cost, retrieved chunks. PII masked before export. |
| WhatsApp | Mock adapter + explicit opt-in consent first (M7) | WhatsApp Business API and GDPR require prior consent for business-initiated messages; real Meta Cloud API needs business verification. |
| Catalog | T-shirt only; schema supports more products | Cap and hoodie later via seed data, no schema change. |

## Milestone order (AI-first, replaces plan §7 ordering)

| # | Scope | Covers |
|---|---|---|
| M0 | Foundation: scaffold, compose, health, CI, tests | infra |
| M1 | Minimal catalog (t-shirt), guest sessions + roles, simple designer, feedback form | basis for permissions |
| M2 | Chat widget, versioned **prnter** system prompt, SSE streaming, Langfuse tracing | system prompt, tracing |
| M3 | RAG: owner documents (PDF → Markdown), ingestion CLI, Qdrant retrieval, citations, threshold, off-topic → support contact (ADR 0004) | RAG |
| M4 | Typed tools (quote, stock, design patch), role-filtered toolset, service-level authz, limits | permissions |
| M5 | Prompt-injection defence (direct + retrieved), adversarial eval suite | security |
| M6 | Prompt caching (measured), embedding cache; Redis only if justified | cache |
| M7 | FastMCP server sharing the same tools/policies; WhatsApp mock with consent | MCP |
| M8+ | Full checkout, payments, hardening (plan M3/M7/M8) | — |

## Readiness policy

`/health` = liveness. `/health/ready`: Postgres down → 503; Qdrant down → 200 `degraded`
(the storefront must work without the assistant's knowledge base).

## Consequences

- No SSR: storefront SEO is limited until/unless we move to Nuxt.
- Checkout/payment are intentionally late; the agent's "draft order" tool will target a minimal order model.
