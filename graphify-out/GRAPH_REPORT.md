# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 107 files · ~28,966 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1033 nodes · 2129 edges · 62 communities (48 shown, 14 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 64 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `70378492`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- auth.py
- conftest.py
- package.json
- backend
- LoginView.vue
- 7. Implementation milestones
- PRNT.CZ
- services
- compilerOptions
- models/__init__.py
- compilerOptions
- services/designs.py
- main.py
- tsconfig.json
- CLAUDE.md
- .claude/CLAUDE.md
- evals/README.md
- knowledge/README.md
- prnt-backend
- services/identity.py
- test_chat.py
- services/catalog.py
- DesignerView.vue
- DesignerCanvas.vue
- get_settings
- Principal
- App.vue
- api/chat.py
- submit
- ApiStatus.vue
- CatalogView.vue
- ChatWidget.vue
- db.py
- llm.py
- services/chat.py
- test_ai_units.py
- sqlalchemy
- observability.py
- services/assets.py
- environment
- upload
- deps.py
- backend
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- postgres
- ADR 0003 — prnter chat: LLM adapter, streaming and tracing
- Milestone checklist
- LocalStorage
- healthcheck
- ADR 0001 — Stack and milestone order
- M1 — Catalog, identity, designer, feedback
- prnter_v1.md
- M2 — prnter chat + tracing
- qdrant

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 53 edges
2. `Principal` - 35 edges
3. `Completion` - 21 edges
4. `run_turn()` - 21 edges
5. `Base` - 20 edges
6. `post()` - 19 edges
7. `post_message()` - 17 edges
8. `FakeLLM` - 15 edges
9. `new_conv()` - 15 edges
10. `environment` - 15 edges

## Surprising Connections (you probably didn't know these)
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `Decisions` --references--> `AnthropicLLM`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/app/ai/llm.py
- `Decisions` --references--> `FakeLLM`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/app/ai/llm.py
- `Decisions` --references--> `start_observation()`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/tests/test_ai_units.py
- `Decisions` --references--> `LLM`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/app/ai/llm.py

## Import Cycles
- None detected.

## Communities (62 total, 14 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.26
Nodes (10): Credentials, ensure_guest_session(), login(), logout(), Me, _me(), me(), register() (+2 more)

### Community 1 - "conftest.py"
Cohesion: 0.09
Nodes (23): get_engine(), admin(), app(), db(), guest(), migrated_db(), new_client(), png_bytes() (+15 more)

### Community 2 - "package.json"
Cohesion: 0.06
Nodes (41): konva@^10.13.0, devDependencies, eslint@^10.16.0, @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @tailwindcss/vite@^4.3.5 (+33 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.09
Nodes (26): dependencies, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, api(), ApiError, Options (+18 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.20
Nodes (10): 7. Implementation milestones, M0 — Foundation, M1 — Catalog and identity, M2 — Visual merchandise designer, M3 — Quotes, checkout and fulfillment, M4 — AI assistant and Qdrant RAG, M5 — Agent tools and designer integration, M6 — MCP integration (+2 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.20
Nodes (10): AI assistant (prnter), Layout, Option A — everything in Docker (simplest), Option B — development with hot reload, Prerequisites, PRNT.CZ, Security notes, Start locally (+2 more)

### Community 7 - "services"
Cohesion: 0.18
Nodes (10): build, depends_on, ports, name, services, frontend, volumes, pg_data (+2 more)

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.12
Nodes (12): Base, PrintArea, Product, Variant, Asset, Design, Feedback, OwnedMixin (+4 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "services/designs.py"
Cohesion: 0.09
Nodes (29): create(), get(), _invalid(), list_mine(), update(), DesignCreate, DesignDocument, DesignOut (+21 more)

### Community 12 - "main.py"
Cohesion: 0.05
Nodes (18): check_database(), check_qdrant(), get_checks(), liveness(), readiness(), OriginCheckMiddleware, RequestIdMiddleware, create_app() (+10 more)

### Community 22 - "services/identity.py"
Cohesion: 0.16
Nodes (14): hash_token(), new_session_token(), verify_password(), User, create_session(), EmailTakenError, _hand_over(), InvalidCredentialsError (+6 more)

### Community 23 - "test_chat.py"
Cohesion: 0.07
Nodes (31): FakeLLM, LLMError, _map_error(), _close_when_idle(), _Boom, _delta(), events(), _FakeStream (+23 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.18
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.07
Nodes (32): Asset, Design, DesignDocument, FieldError, Me, Role, Variant, initialPlacement() (+24 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.10
Nodes (28): Placement, PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage() (+20 more)

### Community 27 - "get_settings"
Cohesion: 0.16
Nodes (5): load(), Prompt, get_settings(), get_storage(), test_prompt_renders_phone_and_is_versioned()

### Community 29 - "Principal"
Cohesion: 0.15
Nodes (16): ensure_owner(), is_owner(), not_found(), owner_fields(), Principal, DesignRevision, create_design(), DesignValidationError (+8 more)

### Community 30 - "App.vue"
Cohesion: 0.12
Nodes (9): @vue/test-utils@^2.6.0, locales, session, { t, locale }, i18n, Locale, messages, vitest (+1 more)

### Community 31 - "api/chat.py"
Cohesion: 0.12
Nodes (13): LLM, ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), MessageIn, MessageOut (+5 more)

### Community 32 - "submit"
Cohesion: 0.22
Nodes (3): FeedbackAck, FeedbackIn, submit()

### Community 33 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 34 - "CatalogView.vue"
Cohesion: 0.21
Nodes (10): Product, formatPrice(), useLocalized(), catalogImage(), failed, image(), loc, products (+2 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.11
Nodes (23): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+15 more)

### Community 36 - "db.py"
Cohesion: 0.18
Nodes (5): main(), hash_password(), get_session(), get_session_factory(), _session_factory()

### Community 37 - "llm.py"
Cohesion: 0.15
Nodes (11): check(), main(), AnthropicLLM, Completion, estimate_cost_usd(), Turn, Settings, test_cost_estimate() (+3 more)

### Community 38 - "services/chat.py"
Cohesion: 0.17
Nodes (12): _sse(), ChatMessage, Conversation, add_user_message(), ConversationFullError, ConversationOutdatedError, create_conversation(), Event (+4 more)

### Community 40 - "test_ai_units.py"
Cohesion: 0.14
Nodes (6): mask(), redact(), RateLimiter, test_mask_is_recursive(), test_rate_limiter_windows(), test_redact()

### Community 41 - "sqlalchemy"
Cohesion: 0.12
Nodes (3): downgrade(), upgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.15
Nodes (8): _client(), Generation, pseudonym(), shutdown(), start_generation(), test_pseudonym_is_stable_and_opaque(), test_tracing_disabled_is_noop(), test_tracing_records_generation()

### Community 43 - "services/assets.py"
Cohesion: 0.18
Nodes (6): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage, Storage

### Community 44 - "environment"
Cohesion: 0.13
Nodes (15): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, LANGFUSE_HOST, LANGFUSE_PUBLIC_KEY (+7 more)

### Community 45 - "upload"
Cohesion: 0.22
Nodes (3): AssetOut, content(), upload()

### Community 46 - "deps.py"
Cohesion: 0.29
Nodes (3): admin_principal(), current_principal(), optional_principal()

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "PRNT.CZ — Product and Engineering Development Plan"
Cohesion: 0.22
Nodes (9): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 8. Definition of done and documentation, 9. First Claude Code task, Assumptions requiring owner approval (+1 more)

### Community 49 - "6. AI agent design"
Cohesion: 0.22
Nodes (9): 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP, 6.4 Agent execution and conversational UI, 6.5 Permissions and security, 6.6 Cache, 6.7 Traces and observability, 6.8 AI evaluations (+1 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "ADR 0003 — prnter chat: LLM adapter, streaming and tracing"
Cohesion: 0.29
Nodes (3): ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences, Context

### Community 52 - "Milestone checklist"
Cohesion: 0.25
Nodes (8): Known limitations / open business decisions, M0 — Foundation ✅, M3 — RAG (Qdrant), M4 — Tools + permissions, M5 — Prompt-injection defence + evals, M6 — Caching, M7 — MCP + WhatsApp (mock), Milestone checklist

### Community 54 - "healthcheck"
Cohesion: 0.53
Nodes (6): interval, retries, test, timeout, healthcheck, healthcheck

### Community 55 - "ADR 0001 — Stack and milestone order"
Cohesion: 0.33
Nodes (6): ADR 0001 — Stack and milestone order, Consequences, Context, Decisions, Milestone order (AI-first, replaces plan §7 ordering), Readiness policy

### Community 56 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 57 - "prnter_v1.md"
Cohesion: 0.40
Nodes (4): How to answer, Off-topic questions, Safety, What the app offers today

### Community 59 - "M2 — prnter chat + tracing"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M2 — prnter chat + tracing, Plan

### Community 61 - "qdrant"
Cohesion: 0.50
Nodes (4): image, ports, volumes, qdrant

## Knowledge Gaps
- **2 isolated node(s):** `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 442 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `conftest.py`, `db.py`, `llm.py`, `services/chat.py`, `test_ai_units.py`, `sqlalchemy`, `observability.py`, `services/assets.py`, `main.py`, `upload`, `deps.py`, `services/identity.py`, `test_chat.py`, `api/chat.py`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Principal` (e.g. with `_me()` and `admin_principal()`) actually correct?**
  _`Principal` has 20 INFERRED edges - model-reasoned connections that need verification._
- **What connects `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0859465737514518 - nodes in this community are weakly interconnected._
- **Why does `FakeLLM` connect `test_chat.py` to `M2 — prnter chat + tracing`, `llm.py`, `api/chat.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `run_turn()` (e.g. with `.refused()` and `LLM`) actually correct?**
  _`run_turn()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.06342494714587738 - nodes in this community are weakly interconnected._