# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 191 files · ~87,144 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 2024 nodes · 4751 edges · 121 communities (98 shown, 23 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 278 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ab39e1d1`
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
- types.ts
- services/orders.py
- tsconfig.json
- CLAUDE.md
- .claude/CLAUDE.md
- evals/README.md
- knowledge/README.md
- prnt-backend
- DesignDocument
- test_chat.py
- services/catalog.py
- DesignerView.vue
- DesignerCanvas.vue
- test_mcp.py
- test_designs.py
- ChatWidget.spec.ts
- api/chat.py
- pydantic
- test_agent.py
- test_rag.py
- ChatWidget.vue
- services/chat.py
- feedback.py
- test_guards.py
- guards.py
- sqlalchemy
- observability.py
- api/chat.py
- environment
- base.py
- upload
- backend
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
- milestones.md
- Artwork preparation and approval
- Catalogue and customers
- shop.py
- evals.py
- documents.py
- ProposalCard.vue
- Principal
- test_retention.py
- sync
- prnter_v3.md
- prnter_v2.md
- App.vue
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- embeddings.py
- test_health.py
- test_quotes.py
- prnter_v4.md
- get_llm
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- adminer
- prompts/__init__.py
- ApiStatus.vue
- AdminOrderView.vue
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- M3 — RAG (Qdrant)
- M5 — Prompt-injection defence + evals
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- get_settings
- get_ai_metrics
- base.py
- re
- Operations runbook
- RateLimiter
- M6 — Caching
- LocalStorage
- M8 — Production hardening, part 1
- prnter_v6.md
- M9 — Orders + admin order desk
- llm.py
- ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics
- QueryCache
- restore.sh
- ADR 0010 — Orders and the admin order desk
- backup.sh
- api/orders.py
- normalize_phone
- M10 — My Studio
- M11 — Visual design (Juice homepage)
- M2 — prnter chat + tracing
- chat
- M7 — MCP server
- Milestone checklist
- chat
- _Empty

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
- `AI assistant (prnter)` --references--> `calculate_quote()`  [INFERRED]
  README.md → backend/app/ai/tools/shop.py
- `Consequences` --references--> `evaluate()`  [INFERRED]
  docs/adr/0004-rag-knowledge-base.md → backend/app/ai/rag/evaluate.py

## Import Cycles
- None detected.

## Communities (121 total, 23 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.07
Nodes (41): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+33 more)

### Community 1 - "conftest.py"
Cohesion: 0.10
Nodes (10): check_database(), get_engine(), get_session(), _session_factory(), app(), guest(), migrated_db(), new_client() (+2 more)

### Community 2 - "package.json"
Cohesion: 0.05
Nodes (48): dependencies, @fontsource/archivo@^5.3.1, @fontsource/arimo@^5.3.1, konva@^10.13.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, devDependencies (+40 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.07
Nodes (29): api(), ApiError, Options, mountAs(), router, useSession, consentNeedsPhone, form (+21 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.20
Nodes (10): 7. Implementation milestones, M0 — Foundation, M1 — Catalog and identity, M2 — Visual merchandise designer, M3 — Quotes, checkout and fulfillment, M4 — AI assistant and Qdrant RAG, M5 — Agent tools and designer integration, M6 — MCP integration (+2 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.15
Nodes (13): AI assistant (prnter), Layout, MCP server (M7, see ADR 0008), Operations (M8, see ADR 0009 and `docs/operations.md`), Option A — everything in Docker (simplest), Option B — development with hot reload, Orders and admin (M9, see ADR 0010), Prerequisites (+5 more)

### Community 7 - "services"
Cohesion: 0.18
Nodes (10): build, depends_on, ports, name, image, ports, volumes, services (+2 more)

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.13
Nodes (13): Base, PrintArea, Product, Variant, Asset, Design, OwnedMixin, AuthSession (+5 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.08
Nodes (27): AdminOrderDetail, AdminOrderSummary, DeliveryMethod, Design, DesignDocument, FieldError, Me, Order (+19 more)

### Community 12 - "services/orders.py"
Cohesion: 0.13
Nodes (18): not_found(), Order, OrderStatus, Pricing, ProductionPlacement, admin_asset(), admin_get(), admin_list() (+10 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "DesignDocument"
Cohesion: 0.22
Nodes (11): create(), delete(), get(), _invalid(), list_mine(), update(), DesignCreate, DesignDocument (+3 more)

### Community 23 - "test_chat.py"
Cohesion: 0.07
Nodes (33): _system_blocks(), Hit, _close_when_idle(), _Boom, _delta(), events(), _FakeStream, llm() (+25 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (20): get_product(), list_discount_tiers(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, DiscountTierOut (+12 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (28): Asset, initialPlacement(), applyDesign(), area, areaCode, areaPlacements, busy, canOrder (+20 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (31): Placement, PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage() (+23 more)

### Community 27 - "test_mcp.py"
Cohesion: 0.07
Nodes (18): Tool, Toolset, main(), build_server(), _DomainTool, IdentityError, _json(), principal_for() (+10 more)

### Community 29 - "test_designs.py"
Cohesion: 0.15
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 30 - "ChatWidget.spec.ts"
Cohesion: 0.05
Nodes (33): pinia@^4.1.0, vitest@^5.1.2, @vue/test-utils@^2.6.0, design(), doc(), proposal, stub, i18n (+25 more)

### Community 31 - "api/chat.py"
Cohesion: 0.11
Nodes (11): ConversationOut, create_session(), get_messages(), get_retriever(), get_toolset(), MessageIn, MessageOut, post_message() (+3 more)

### Community 32 - "pydantic"
Cohesion: 0.24
Nodes (4): judge(), Verdict, test_judge_uses_structured_output(), Decisions

### Community 33 - "test_agent.py"
Cohesion: 0.24
Nodes (18): FakeLLM, FakeStep, ask(), events(), make_design(), principal_of(), test_design_change_is_proposed_not_applied(), test_design_tools_without_open_design() (+10 more)

### Community 34 - "test_rag.py"
Cohesion: 0.23
Nodes (13): parse_document(), HashEmbedder, retrieve(), doc(), test_chat_does_not_wait_for_a_loading_model(), test_content_hash_changes_with_text(), test_model_change_rebuilds_collection(), test_parse_document_chunks_per_question() (+5 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.10
Nodes (27): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+19 more)

### Community 36 - "services/chat.py"
Cohesion: 0.13
Nodes (8): LLM, _sse(), ConversationFullError, ConversationOutdatedError, Event, get_conversation(), _history(), run_turn()

### Community 37 - "feedback.py"
Cohesion: 0.16
Nodes (4): FeedbackAck, FeedbackIn, submit(), Feedback

### Community 38 - "test_guards.py"
Cohesion: 0.24
Nodes (12): check_output(), _send(), test_canary_leak_is_blocked(), test_clean_answer_passes(), test_external_links_are_flagged(), test_injection_signals(), test_invented_price_is_flagged(), test_leaking_answer_is_replaced_and_logged() (+4 more)

### Community 40 - "guards.py"
Cohesion: 0.15
Nodes (10): _amount(), _amounts_in(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm(), OutputCheck, scan_input() (+2 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.12
Nodes (6): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.09
Nodes (20): Completion, estimate_cost_usd(), _client(), Generation, mask(), pseudonym(), redact(), shutdown() (+12 more)

### Community 43 - "api/chat.py"
Cohesion: 0.10
Nodes (7): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage, get_storage(), Storage

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "base.py"
Cohesion: 0.13
Nodes (18): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), check(), _error() (+10 more)

### Community 46 - "upload"
Cohesion: 0.08
Nodes (7): AssetOut, content(), upload(), logo(), shirt(), calibrate(), main()

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "StudioView.vue"
Cohesion: 0.13
Nodes (16): areaName(), canOrder(), colorOf(), designs, error, isGuest, loading, loc (+8 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "deps.py"
Cohesion: 0.40
Nodes (3): admin_principal(), current_principal(), optional_principal()

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "retention.py"
Cohesion: 0.17
Nodes (8): main(), AuditEvent, _delete_owned(), erase(), EraseRefused, _now(), purge(), _remove_files()

### Community 54 - "healthcheck"
Cohesion: 0.53
Nodes (6): interval, retries, test, timeout, healthcheck, healthcheck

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

### Community 60 - "milestones.md"
Cohesion: 0.29
Nodes (3): ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences, Context

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "shop.py"
Cohesion: 0.06
Nodes (54): ToolContext, ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput (+46 more)

### Community 64 - "evals.py"
Cohesion: 0.13
Nodes (20): main(), run_config(), eval_guest(), make_design(), _retrieval(), run_case(), as_messages(), Turn (+12 more)

### Community 65 - "documents.py"
Cohesion: 0.17
Nodes (9): scan_document(), DocumentError, load_directory(), flush(), parse_front_matter(), slugify(), _unique(), test_owner_documents_pass_the_injection_scan() (+1 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.21
Nodes (12): apply(), label(), named(), openDesign, props, qty(), State, state (+4 more)

### Community 67 - "Principal"
Cohesion: 0.17
Nodes (15): ensure_owner(), is_owner(), owner_fields(), Principal, DesignRevision, create_conversation(), create_design(), delete_design() (+7 more)

### Community 68 - "test_retention.py"
Cohesion: 0.16
Nodes (15): ChatMessage, Conversation, add_user_message(), list_messages(), add_turn(), test_ai_metrics_summary(), count(), FakeStorage (+7 more)

### Community 69 - "sync"
Cohesion: 0.16
Nodes (7): Chunk, _existing_or_empty(), sync(), SyncReport, chunk_payload(), KnowledgeStore, point_id()

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "App.vue"
Cohesion: 0.11
Nodes (13): isHome, locales, route, session, { t, locale }, year, email, initial (+5 more)

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "embeddings.py"
Cohesion: 0.17
Nodes (6): Embedder, FastEmbedder, _cos(), evaluate(), main(), _ms()

### Community 76 - "test_health.py"
Cohesion: 0.12
Nodes (15): check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), _fail(), make_client(), _make() (+7 more)

### Community 77 - "test_quotes.py"
Cohesion: 0.27
Nodes (12): quote(), test_discount_tiers(), test_foreign_design_link_is_404(), test_invalid_requests(), test_method_not_allowed(), test_price_fields_cannot_be_sent(), test_print_has_no_setup_fee_and_each_embroidered_area_has_one(), test_quantity_bounds() (+4 more)

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 81 - "ADR 0008 — MCP server: a thin adapter over the tool registry"
Cohesion: 0.40
Nodes (4): ADR 0008 — MCP server: a thin adapter over the tool registry, Consequences, Context, Tests

### Community 82 - "adminer"
Cohesion: 0.29
Nodes (7): depends_on, environment, image, ports, profiles, ADMINER_DEFAULT_SERVER, adminer

### Community 85 - "prompts/__init__.py"
Cohesion: 0.29
Nodes (5): main(), run_suite(), canary(), load(), Prompt

### Community 86 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 87 - "AdminOrderView.vue"
Cohesion: 0.05
Nodes (45): DiscountTier, OrderStatus, Product, COLORS, { t }, formatPrice(), useLocalized(), error (+37 more)

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "M3 — RAG (Qdrant)"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M3 — RAG (Qdrant), Plan

### Community 90 - "M5 — Prompt-injection defence + evals"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M5 — Prompt-injection defence + evals, Plan

### Community 91 - "PRNT.CZ — Product and Engineering Development Plan"
Cohesion: 0.22
Nodes (9): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 8. Definition of done and documentation, 9. First Claude Code task, Assumptions requiring owner approval (+1 more)

### Community 93 - "6. AI agent design"
Cohesion: 0.22
Nodes (9): 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP, 6.4 Agent execution and conversational UI, 6.5 Permissions and security, 6.6 Cache, 6.7 Traces and observability, 6.8 AI evaluations (+1 more)

### Community 94 - "get_settings"
Cohesion: 0.13
Nodes (12): embedder_loaded(), get_embedder(), main(), get_client(), get_store(), KnowledgeState, run(), start() (+4 more)

### Community 96 - "base.py"
Cohesion: 0.08
Nodes (6): OriginCheckMiddleware, RequestIdMiddleware, create_app(), lifespan(), Role, test_ready_against_real_services()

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

### Community 105 - "llm.py"
Cohesion: 0.10
Nodes (13): AnthropicLLM, customer_text(), _last_user_text(), LLMError, _map_error(), ToolCall, _esc(), Settings (+5 more)

### Community 106 - "ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics"
Cohesion: 0.40
Nodes (4): ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics, Consequences, Context, Decisions

### Community 107 - "QueryCache"
Cohesion: 0.38
Nodes (3): QueryCache, test_query_cache_reuses_vectors(), embed_query()

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "ADR 0010 — Orders and the admin order desk"
Cohesion: 0.40
Nodes (4): ADR 0010 — Orders and the admin order desk, Consequences, Context, Decisions

### Community 111 - "api/orders.py"
Cohesion: 0.12
Nodes (13): get_order(), list_orders(), my_order(), my_orders(), order_asset(), place_order(), update_order(), DeliveryMethod (+5 more)

### Community 113 - "M10 — My Studio"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M10 — My Studio, Plan

### Community 114 - "M11 — Visual design (Juice homepage)"
Cohesion: 0.33
Nodes (6): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M11 — Visual design (Juice homepage), Plan, Round 2 (owner feedback)

### Community 115 - "M2 — prnter chat + tracing"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M2 — prnter chat + tracing, Plan

### Community 116 - "chat"
Cohesion: 0.29
Nodes (3): chat(), _reset_limiter(), same_session()

### Community 117 - "M7 — MCP server"
Cohesion: 0.50
Nodes (4): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M7 — MCP server

### Community 118 - "Milestone checklist"
Cohesion: 0.50
Nodes (4): Known limitations / open business decisions, M0 — Foundation ✅, Milestone checklist, Not planned now

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 886 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `conftest.py`, `models/__init__.py`, `test_chat.py`, `test_mcp.py`, `api/chat.py`, `pydantic`, `test_agent.py`, `test_rag.py`, `services/chat.py`, `guards.py`, `sqlalchemy`, `observability.py`, `api/chat.py`, `base.py`, `upload`, `deps.py`, `retention.py`, `shop.py`, `evals.py`, `test_retention.py`, `embeddings.py`, `test_health.py`, `get_llm`, `prompts/__init__.py`, `base.py`, `llm.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07459207459207459 - nodes in this community are weakly interconnected._
- **Why does `Milestone checklist` connect `Milestone checklist` to `M6 — Caching`, `M8 — Production hardening, part 1`, `M9 — Orders + admin order desk`, `M10 — My Studio`, `M11 — Visual design (Juice homepage)`, `M2 — prnter chat + tracing`, `M1 — Catalog, identity, designer, feedback`, `M7 — MCP server`, `M3 — RAG (Qdrant)`, `M5 — Prompt-injection defence + evals`, `milestones.md`, `shop.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._