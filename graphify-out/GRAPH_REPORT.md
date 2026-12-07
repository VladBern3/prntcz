# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 203 files · ~90,706 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 2, .ini 1)

## Summary
- 2101 nodes · 4909 edges · 120 communities (95 shown, 25 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 281 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0847280d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- auth.py
- conftest.py
- package.json
- backend
- services/chat.py
- 7. Implementation milestones
- PRNT.CZ
- frontend
- compilerOptions
- models/__init__.py
- compilerOptions
- types.ts
- services/orders.py
- tsconfig.json
- CLAUDE.md
- .claude/CLAUDE.md
- evals/README.md
- knowledge/README.md
- prnt-backend
- services/orders.py
- test_chat.py
- services/catalog.py
- DesignerView.vue
- DesignerCanvas.vue
- test_mcp.py
- services/designs.py
- router.ts
- api/chat.py
- sync
- test_agent.py
- ingest.py
- ChatWidget.vue
- test_rag.py
- llm.py
- shop.py
- test_guards.py
- sqlalchemy
- observability.py
- get_settings
- environment
- base.py
- upload
- backend
- services/identity.py
- StudioView.vue
- postgres
- deps.py
- M1 — Catalog, identity, designer, feedback
- retention.py
- healthcheck
- ADR 0001 — Stack and milestone order
- Orders and fulfilment
- prnter_v1.md
- test_orders.py
- Cancellation, returns and complaints
- LoginView.vue
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- evals.py
- get_ai_metrics
- ProposalCard.vue
- patch_product
- test_retention.py
- vue-i18n
- prnter_v3.md
- prnter_v2.md
- health.py
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- vitest
- test_health.py
- prnter_v4.md
- _FakeStream
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- adminer
- QueryCache
- ApiStatus.vue
- StudioView.vue
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- M3 — RAG (Qdrant)
- M5 — Prompt-injection defence + evals
- get_client
- build_mockups.py
- documents.py
- main.py
- request_id.py
- ai_metrics.py
- Operations runbook
- RateLimiter
- M6 — Caching
- LocalStorage
- M8 — Production hardening, part 1
- prnter_v6.md
- M9 — Orders + admin order desk
- load_directory
- milestones.md
- Chunk
- restore.sh
- ADR 0010 — Orders and the admin order desk
- backup.sh
- Milestone checklist
- M10 — My Studio
- M11 — Visual design (Juice homepage)
- M2 — prnter chat + tracing
- M7 — MCP server
- calculate_quote
- scripts
- get_catalog

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 97 edges
2. `Principal` - 69 edges
3. `Completion` - 37 edges
4. `FakeLLM` - 32 edges
5. `run_turn()` - 31 edges
6. `ToolContext` - 28 edges
7. `Toolset` - 27 edges
8. `Base` - 26 edges
9. `run_agent()` - 25 edges
10. `Retrieval` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `Plan` --references--> `get_catalog()`  [INFERRED]
  docs/milestones.md → backend/app/ai/tools/shop.py
- `Threat model` --references--> `calculate_quote()`  [INFERRED]
  docs/adr/0006-prompt-injection-defence.md → backend/app/ai/tools/shop.py
- `Consequences` --references--> `evaluate()`  [INFERRED]
  docs/adr/0004-rag-knowledge-base.md → backend/app/ai/rag/evaluate.py
- `AI assistant (prnter)` --references--> `calculate_quote()`  [INFERRED]
  README.md → backend/app/ai/tools/shop.py

## Import Cycles
- None detected.

## Communities (120 total, 25 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.08
Nodes (30): AssetOut, content(), upload(), Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult (+22 more)

### Community 1 - "conftest.py"
Cohesion: 0.18
Nodes (6): admin(), app(), guest(), migrated_db(), new_client(), upload()

### Community 2 - "package.json"
Cohesion: 0.06
Nodes (44): dependencies, @fontsource/archivo@^5.3.1, @fontsource/arimo@^5.3.1, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1 (+36 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "services/chat.py"
Cohesion: 0.16
Nodes (9): _sse(), ConversationFullError, ConversationOutdatedError, create_conversation(), Event, get_conversation(), _history(), list_messages() (+1 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.07
Nodes (28): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP (+20 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.17
Nodes (12): Layout, MCP server (M7, see ADR 0008), Operations (M8, see ADR 0009 and `docs/operations.md`), Option A — everything in Docker (simplest), Option B — development with hot reload, Orders and admin (M9, see ADR 0010), Prerequisites, PRNT.CZ (+4 more)

### Community 7 - "frontend"
Cohesion: 0.29
Nodes (7): VITE_ADMIN_HOST, args, context, build, depends_on, ports, frontend

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.11
Nodes (14): Base, PrintArea, Product, Variant, Asset, Design, Feedback, OwnedMixin (+6 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.06
Nodes (36): AdminOrderDetail, AdminOrderSummary, Asset, DeliveryMethod, DesignDocument, FieldError, Me, Order (+28 more)

### Community 12 - "services/orders.py"
Cohesion: 0.07
Nodes (17): FeedbackAck, FeedbackIn, submit(), get_order(), list_orders(), my_order(), my_orders(), order_asset() (+9 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/orders.py"
Cohesion: 0.13
Nodes (18): not_found(), AuditEvent, OrderAsset, OrderStatus, Pricing, admin_asset(), admin_get(), admin_list() (+10 more)

### Community 23 - "test_chat.py"
Cohesion: 0.10
Nodes (27): _system_blocks(), _Boom, events(), llm(), same_session(), new_conv(), _reset_limiter(), send() (+19 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.24
Nodes (15): AdminProductPatch, AdminVariantPatch, DiscountTierOut, PrintAreaOut, ProductOut, VariantOut, admin_patch_product(), admin_patch_variant() (+7 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (27): initialPlacement(), applyDesign(), area, areaCode, areaPlacements, busy, canOrder, colorHex (+19 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (31): Placement, PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage() (+23 more)

### Community 27 - "test_mcp.py"
Cohesion: 0.07
Nodes (26): main(), build_server(), _DomainTool, IdentityError, _json(), principal_for(), call(), same_session() (+18 more)

### Community 29 - "services/designs.py"
Cohesion: 0.07
Nodes (44): create(), delete(), get(), _invalid(), list_mine(), update(), owner_fields(), DesignRevision (+36 more)

### Community 30 - "router.ts"
Cohesion: 0.05
Nodes (46): ADMIN_HOST, adminBase(), adminHref(), isAdminHost(), shopHref(), session, email, initial (+38 more)

### Community 31 - "api/chat.py"
Cohesion: 0.09
Nodes (16): LLM, _close_when_idle(), ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_toolset() (+8 more)

### Community 32 - "sync"
Cohesion: 0.21
Nodes (5): _existing_or_empty(), sync(), SyncReport, KnowledgeStore, point_id()

### Community 33 - "test_agent.py"
Cohesion: 0.13
Nodes (25): FakeLLM, FakeStep, ask(), chat(), _Empty, events(), make_design(), principal_of() (+17 more)

### Community 34 - "ingest.py"
Cohesion: 0.20
Nodes (6): get_embedder(), main(), get_store(), KnowledgeState, run(), start()

### Community 35 - "ChatWidget.vue"
Cohesion: 0.06
Nodes (44): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+36 more)

### Community 36 - "test_rag.py"
Cohesion: 0.23
Nodes (13): parse_document(), HashEmbedder, doc(), test_chat_does_not_wait_for_a_loading_model(), test_content_hash_changes_with_text(), test_model_change_rebuilds_collection(), test_parse_document_chunks_per_question(), test_parse_document_requires_front_matter() (+5 more)

### Community 37 - "llm.py"
Cohesion: 0.10
Nodes (6): customer_text(), _last_user_text(), LLMError, _map_error(), Settings, test_error_mapping()

### Community 38 - "shop.py"
Cohesion: 0.17
Nodes (12): ToolError, ToolResult, check_stock(), _current_design(), DesignChangeInput, get_current_design(), _move(), NoInput (+4 more)

### Community 40 - "test_guards.py"
Cohesion: 0.07
Nodes (24): _amount(), _amounts_in(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm(), OutputCheck (+16 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.14
Nodes (6): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.12
Nodes (15): Completion, estimate_cost_usd(), _client(), Generation, mask(), pseudonym(), redact(), shutdown() (+7 more)

### Community 43 - "get_settings"
Cohesion: 0.09
Nodes (12): canary(), judge(), load(), Prompt, FastEmbedder, _cos(), evaluate(), main() (+4 more)

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "base.py"
Cohesion: 0.10
Nodes (24): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), check(), ToolCall (+16 more)

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "services/identity.py"
Cohesion: 0.10
Nodes (19): main(), Principal, hash_password(), hash_token(), new_session_token(), AuthSession, Role, User (+11 more)

### Community 49 - "StudioView.vue"
Cohesion: 0.13
Nodes (16): areaName(), canOrder(), colorOf(), designs, error, isGuest, loading, loc (+8 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "deps.py"
Cohesion: 0.21
Nodes (5): admin_principal(), current_principal(), optional_principal(), get_session(), _session_factory()

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "retention.py"
Cohesion: 0.09
Nodes (15): ensure_owner(), is_owner(), AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage, _delete_owned() (+7 more)

### Community 54 - "healthcheck"
Cohesion: 0.27
Nodes (10): interval, retries, test, timeout, healthcheck, healthcheck, image, ports (+2 more)

### Community 55 - "ADR 0001 — Stack and milestone order"
Cohesion: 0.33
Nodes (6): ADR 0001 — Stack and milestone order, Consequences, Context, Decisions, Milestone order (AI-first, replaces plan §7 ordering), Readiness policy

### Community 56 - "Orders and fulfilment"
Cohesion: 0.13
Nodes (14): Are quantity discounts available?, Are wholesale prices available?, Can I request urgent production?, How do I place an order?, How is the price calculated?, How long does production take?, Is embroidery setup charged separately?, Orders and fulfilment (+6 more)

### Community 57 - "prnter_v1.md"
Cohesion: 0.40
Nodes (4): How to answer, Off-topic questions, Safety, What the app offers today

### Community 58 - "test_orders.py"
Cohesion: 0.18
Nodes (18): FakeStorage, make_design(), order_body(), place(), test_admin_desk_lists_details_and_production_spec(), test_admin_downloads_only_order_logos(), test_admin_endpoints_need_admin(), test_customer_erasure_keeps_the_order_snapshot() (+10 more)

### Community 59 - "Cancellation, returns and complaints"
Cohesion: 0.13
Nodes (14): Can I cancel my order?, Can I return personalized goods if I change my mind?, Can I use any logo?, Cancellation, returns and complaints, Care and customer support, FAQ and Customer Policies, How do I contact support?, How should I wash decorated clothing? (+6 more)

### Community 60 - "LoginView.vue"
Cohesion: 0.18
Nodes (9): busy, email, error, mode, password, route, router, session (+1 more)

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.13
Nodes (21): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+13 more)

### Community 64 - "evals.py"
Cohesion: 0.08
Nodes (33): main(), run_config(), eval_guest(), main(), make_design(), _retrieval(), run_case(), run_suite() (+25 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.12
Nodes (20): api(), ApiError, Options, Design, apply(), label(), named(), openDesign (+12 more)

### Community 67 - "patch_product"
Cohesion: 0.33
Nodes (5): get_product(), list_discount_tiers(), list_products(), patch_product(), patch_variant()

### Community 68 - "test_retention.py"
Cohesion: 0.17
Nodes (13): ChatMessage, Conversation, add_turn(), test_ai_metrics_summary(), count(), FakeStorage, make_design(), test_customer_erase_needs_password_and_removes_account() (+5 more)

### Community 69 - "vue-i18n"
Cohesion: 0.10
Nodes (18): locales, { t, locale }, Locale, isHome, route, { t }, year, busy (+10 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "health.py"
Cohesion: 0.18
Nodes (8): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), get_engine(), test_knowledge_check_follows_the_warm_up_state()

### Community 73 - "volumes"
Cohesion: 0.25
Nodes (7): name, services, volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "vitest"
Cohesion: 0.05
Nodes (33): design(), doc(), proposal, stub, i18n, messages, stub, useOpenDesign (+25 more)

### Community 76 - "test_health.py"
Cohesion: 0.27
Nodes (7): _fail(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked(), test_knowledge_start_up_degrades_but_stays_ready(), test_qdrant_outage_degrades_but_stays_ready(), test_ready_when_all_components_ok()

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 79 - "_FakeStream"
Cohesion: 0.25
Nodes (3): _delta(), _FakeStream, stream()

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 81 - "ADR 0008 — MCP server: a thin adapter over the tool registry"
Cohesion: 0.33
Nodes (5): ADR 0008 — MCP server: a thin adapter over the tool registry, Consequences, Context, Decisions, Tests

### Community 82 - "adminer"
Cohesion: 0.29
Nodes (7): depends_on, environment, image, ports, profiles, ADMINER_DEFAULT_SERVER, adminer

### Community 85 - "QueryCache"
Cohesion: 0.21
Nodes (4): Embedder, QueryCache, test_query_cache_reuses_vectors(), embed_query()

### Community 86 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 87 - "StudioView.vue"
Cohesion: 0.06
Nodes (34): DiscountTier, Product, formatPrice(), useLocalized(), areas, assetUrl(), busy, error (+26 more)

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "M3 — RAG (Qdrant)"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M3 — RAG (Qdrant), Plan

### Community 90 - "M5 — Prompt-injection defence + evals"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M5 — Prompt-injection defence + evals, Plan

### Community 94 - "documents.py"
Cohesion: 0.36
Nodes (5): DocumentError, flush(), parse_front_matter(), slugify(), _unique()

### Community 95 - "main.py"
Cohesion: 0.16
Nodes (6): RequestIdMiddleware, create_app(), lifespan(), make_client(), _make(), test_ready_against_real_services()

### Community 98 - "Operations runbook"
Cohesion: 0.25
Nodes (7): Backups, Data retention and erasure, Deploy and rollback, Incident playbooks, Monitoring, Operations runbook, Release gates

### Community 100 - "M6 — Caching"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M6 — Caching, Plan

### Community 102 - "M8 — Production hardening, part 1"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M8 — Production hardening, part 1, Plan

### Community 103 - "prnter_v6.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 104 - "M9 — Orders + admin order desk"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M9 — Orders + admin order desk, Plan

### Community 105 - "load_directory"
Cohesion: 0.29
Nodes (4): scan_document(), load_directory(), test_owner_documents_pass_the_injection_scan(), test_owner_knowledge_base_parses()

### Community 106 - "milestones.md"
Cohesion: 0.17
Nodes (7): ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences, Context, ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics, Consequences, Context, Decisions

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "ADR 0010 — Orders and the admin order desk"
Cohesion: 0.40
Nodes (4): ADR 0010 — Orders and the admin order desk, Consequences, Context, Decisions

### Community 111 - "Milestone checklist"
Cohesion: 0.50
Nodes (4): Known limitations / open business decisions, M0 — Foundation ✅, Milestone checklist, Not planned now

### Community 113 - "M10 — My Studio"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M10 — My Studio, Plan

### Community 114 - "M11 — Visual design (Juice homepage)"
Cohesion: 0.29
Nodes (7): Acceptance tests, Admin area (owner request), Checklist ✅, Follow-ups (not blocking), M11 — Visual design (Juice homepage), Plan, Round 2 (owner feedback)

### Community 115 - "M2 — prnter chat + tracing"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M2 — prnter chat + tracing, Plan

### Community 117 - "M7 — MCP server"
Cohesion: 0.50
Nodes (4): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M7 — MCP server

### Community 118 - "calculate_quote"
Cohesion: 0.25
Nodes (9): calculate_quote(), _czk(), Acceptance tests, Checklist ✅, Follow-ups (not blocking), M4 — Tools + permissions, Plan, Plan (+1 more)

### Community 119 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, lint, preview, test, typecheck

### Community 121 - "get_catalog"
Cohesion: 0.20
Nodes (11): get_catalog(), ADR 0005 — prnter tools, agent loop and permissions, Consequences, Context, Decisions, ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context (+3 more)

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 917 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `services/chat.py`, `models/__init__.py`, `test_chat.py`, `test_mcp.py`, `api/chat.py`, `test_agent.py`, `ingest.py`, `test_rag.py`, `llm.py`, `test_guards.py`, `sqlalchemy`, `observability.py`, `base.py`, `services/identity.py`, `deps.py`, `retention.py`, `services/pricing.py`, `evals.py`, `health.py`, `get_client`, `main.py`, `ai_metrics.py`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08295625942684766 - nodes in this community are weakly interconnected._
- **Why does `Milestone checklist` connect `Milestone checklist` to `M6 — Caching`, `M8 — Production hardening, part 1`, `M9 — Orders + admin order desk`, `milestones.md`, `M10 — My Studio`, `M11 — Visual design (Juice homepage)`, `M2 — prnter chat + tracing`, `M1 — Catalog, identity, designer, feedback`, `M7 — MCP server`, `calculate_quote`, `M3 — RAG (Qdrant)`, `M5 — Prompt-injection defence + evals`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.06105457909343201 - nodes in this community are weakly interconnected._