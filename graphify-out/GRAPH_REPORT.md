# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 193 files · ~87,923 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 2043 nodes · 4785 edges · 124 communities (100 shown, 24 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 279 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `44cc5827`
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
- session.ts
- api/chat.py
- pydantic
- test_agent.py
- test_rag.py
- ChatWidget.vue
- run_agent
- feedback.py
- shop.py
- test_guards.py
- sqlalchemy
- observability.py
- services/assets.py
- environment
- base.py
- upload
- backend
- services/identity.py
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
- services/pricing.py
- evals.py
- AdminOrderView.vue
- ProposalCard.vue
- Principal
- test_retention.py
- AdminOrdersView.vue
- prnter_v3.md
- prnter_v2.md
- health.py
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- ProposalCard.spec.ts
- test_health.py
- test_quotes.py
- prnter_v4.md
- base.py
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- adminer
- StudioView.spec.ts
- ApiStatus.vue
- StudioView.vue
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- M3 — RAG (Qdrant)
- M5 — Prompt-injection defence + evals
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- get_settings
- create_app
- main.py
- re
- Operations runbook
- RateLimiter
- M6 — Caching
- LocalStorage
- M8 — Production hardening, part 1
- prnter_v6.md
- M9 — Orders + admin order desk
- ToolContext
- ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics
- OriginCheckMiddleware
- restore.sh
- ADR 0010 — Orders and the admin order desk
- backup.sh
- api/orders.py
- _DomainTool
- M10 — My Studio
- M11 — Visual design (Juice homepage)
- M2 — prnter chat + tracing
- chat
- M7 — MCP server
- Milestone checklist
- scripts
- CheckoutView.spec.ts
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors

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
- `Threat model` --references--> `calculate_quote()`  [INFERRED]
  docs/adr/0006-prompt-injection-defence.md → backend/app/ai/tools/shop.py
- `AI assistant (prnter)` --references--> `calculate_quote()`  [INFERRED]
  README.md → backend/app/ai/tools/shop.py
- `Measurement (`python -m app.ai.cachebench`, 2026-12-07)` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0007-caching.md → backend/app/ai/tools/shop.py
- `Plan` --references--> `get_catalog()`  [INFERRED]
  docs/milestones.md → backend/app/ai/tools/shop.py

## Import Cycles
- None detected.

## Communities (124 total, 24 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.13
Nodes (26): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+18 more)

### Community 1 - "conftest.py"
Cohesion: 0.11
Nodes (13): main(), hash_password(), get_engine(), get_session(), _session_factory(), admin(), app(), db() (+5 more)

### Community 2 - "package.json"
Cohesion: 0.05
Nodes (45): dependencies, @fontsource/archivo@^5.3.1, @fontsource/arimo@^5.3.1, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-router@^5.6.1, devDependencies (+37 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.18
Nodes (9): busy, email, error, mode, password, route, router, session (+1 more)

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
Nodes (13): Base, PrintArea, Product, Variant, Design, OwnedMixin, DeliveryMethod, Order (+5 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.08
Nodes (27): AdminOrderDetail, AdminOrderSummary, Asset, DeliveryMethod, DesignDocument, DiscountTier, FieldError, Me (+19 more)

### Community 12 - "services/orders.py"
Cohesion: 0.12
Nodes (19): not_found(), OrderStatus, AdminOrderPatch, AdminOrderSummary, OrderIn, OrderOut, Pricing, ProductionPlacement (+11 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "DesignDocument"
Cohesion: 0.24
Nodes (10): create(), delete(), get(), _invalid(), list_mine(), update(), DesignCreate, DesignOut (+2 more)

### Community 23 - "test_chat.py"
Cohesion: 0.06
Nodes (35): LLMError, _map_error(), _system_blocks(), _close_when_idle(), _Boom, _delta(), events(), _FakeStream (+27 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.12
Nodes (21): get_product(), list_discount_tiers(), list_products(), patch_product(), patch_variant(), get_ai_metrics(), AdminProductPatch, AdminVariantPatch (+13 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (26): applyDesign(), area, areaCode, areaPlacements, busy, canOrder, colorHex, colors (+18 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (32): Placement, PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage() (+24 more)

### Community 27 - "test_mcp.py"
Cohesion: 0.13
Nodes (13): main(), build_server(), IdentityError, principal_for(), call(), owner(), same_session(), test_discovery_lists_only_approved_tools_with_strict_schemas() (+5 more)

### Community 29 - "test_designs.py"
Cohesion: 0.15
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 30 - "session.ts"
Cohesion: 0.06
Nodes (35): isHome, locales, route, session, { t, locale }, year, email, initial (+27 more)

### Community 31 - "api/chat.py"
Cohesion: 0.09
Nodes (16): LLM, ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_retriever(), get_toolset() (+8 more)

### Community 32 - "pydantic"
Cohesion: 0.12
Nodes (5): judge(), Verdict, Settings, test_judge_uses_structured_output(), Decisions

### Community 33 - "test_agent.py"
Cohesion: 0.19
Nodes (21): FakeLLM, FakeStep, ask(), _Empty, events(), make_design(), principal_of(), test_design_change_is_proposed_not_applied() (+13 more)

### Community 34 - "test_rag.py"
Cohesion: 0.06
Nodes (35): scan_document(), Chunk, DocumentError, parse_document(), flush(), parse_front_matter(), slugify(), _unique() (+27 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.08
Nodes (35): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+27 more)

### Community 36 - "run_agent"
Cohesion: 0.21
Nodes (6): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent()

### Community 37 - "feedback.py"
Cohesion: 0.15
Nodes (4): FeedbackAck, FeedbackIn, submit(), normalize_phone()

### Community 38 - "shop.py"
Cohesion: 0.11
Nodes (26): ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput, get_catalog() (+18 more)

### Community 40 - "test_guards.py"
Cohesion: 0.10
Nodes (21): _amount(), _amounts_in(), canary(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm() (+13 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.14
Nodes (6): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.08
Nodes (24): main(), run_suite(), AnthropicLLM, Completion, estimate_cost_usd(), _client(), Generation, mask() (+16 more)

### Community 43 - "services/assets.py"
Cohesion: 0.31
Nodes (4): AssetRejectedError, clean_filename(), sanitize_image(), SanitizedImage

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "base.py"
Cohesion: 0.22
Nodes (10): check(), _error(), ToolOutcome, fail(), test_check_all_and_sources(), test_check_guard_flags(), test_check_rules(), test_check_tools_and_proposals() (+2 more)

### Community 46 - "upload"
Cohesion: 0.14
Nodes (4): logo(), shirt(), calibrate(), main()

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "services/identity.py"
Cohesion: 0.15
Nodes (14): hash_token(), new_session_token(), AuthSession, User, create_session(), EmailTakenError, _hand_over(), InvalidCredentialsError (+6 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "deps.py"
Cohesion: 0.11
Nodes (6): AssetOut, content(), upload(), admin_principal(), current_principal(), optional_principal()

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "retention.py"
Cohesion: 0.14
Nodes (11): Asset, AuditEvent, create_asset(), _delete_owned(), erase(), EraseRefused, _now(), purge() (+3 more)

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

### Community 63 - "services/pricing.py"
Cohesion: 0.15
Nodes (20): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+12 more)

### Community 64 - "evals.py"
Cohesion: 0.08
Nodes (29): main(), run_config(), eval_guest(), make_design(), _retrieval(), run_case(), as_messages(), customer_text() (+21 more)

### Community 65 - "AdminOrderView.vue"
Cohesion: 0.11
Nodes (19): areas, assetUrl(), busy, error, move(), note, order, patch() (+11 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.09
Nodes (28): api(), ApiError, Options, Msg, apply(), label(), named(), openDesign (+20 more)

### Community 67 - "Principal"
Cohesion: 0.14
Nodes (19): ensure_owner(), is_owner(), owner_fields(), Principal, DesignRevision, DesignDocument, create_design(), delete_design() (+11 more)

### Community 68 - "test_retention.py"
Cohesion: 0.12
Nodes (15): ChatMessage, Conversation, Feedback, list_messages(), add_turn(), test_ai_metrics_summary(), count(), FakeStorage (+7 more)

### Community 69 - "AdminOrdersView.vue"
Cohesion: 0.14
Nodes (12): vue-i18n@^11.4.26, OrderStatus, COLORS, { t }, error, loading, orders, q (+4 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "health.py"
Cohesion: 0.20
Nodes (7): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), test_knowledge_check_follows_the_warm_up_state()

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "ProposalCard.spec.ts"
Cohesion: 0.16
Nodes (5): Design, design(), doc(), proposal, useOpenDesign

### Community 76 - "test_health.py"
Cohesion: 0.27
Nodes (7): _fail(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked(), test_knowledge_start_up_degrades_but_stays_ready(), test_qdrant_outage_degrades_but_stays_ready(), test_ready_when_all_components_ok()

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

### Community 85 - "StudioView.spec.ts"
Cohesion: 0.25
Nodes (6): DESIGNS, doc, json(), ORDERS, PRODUCTS, server()

### Community 86 - "ApiStatus.vue"
Cohesion: 0.22
Nodes (9): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t } (+1 more)

### Community 87 - "StudioView.vue"
Cohesion: 0.06
Nodes (34): Product, formatPrice(), useLocalized(), money(), AREA_IMAGES, BENEFITS, EDITOR_STEPS, failed (+26 more)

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
Cohesion: 0.07
Nodes (20): load_directory(), Embedder, embedder_loaded(), FastEmbedder, get_embedder(), _cos(), evaluate(), main() (+12 more)

### Community 95 - "create_app"
Cohesion: 0.32
Nodes (4): create_app(), make_client(), _make(), test_ready_against_real_services()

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

### Community 105 - "ToolContext"
Cohesion: 0.22
Nodes (10): ToolCall, Tool, ToolContext, Toolset, test_role_filter_hides_and_denies(), test_step_usage_is_recorded_per_model_call(), test_tool_timeout_and_bounded_output(), slow() (+2 more)

### Community 106 - "ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics"
Cohesion: 0.40
Nodes (4): ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics, Consequences, Context, Decisions

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "ADR 0010 — Orders and the admin order desk"
Cohesion: 0.40
Nodes (4): ADR 0010 — Orders and the admin order desk, Consequences, Context, Decisions

### Community 111 - "api/orders.py"
Cohesion: 0.17
Nodes (8): get_order(), list_orders(), my_order(), my_orders(), order_asset(), place_order(), update_order(), AdminOrderDetail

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

### Community 119 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, lint, preview, test, typecheck

### Community 120 - "CheckoutView.spec.ts"
Cohesion: 0.33
Nodes (4): DESIGN, json(), QUOTE, server()

### Community 121 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.33
Nodes (5): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 891 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `conftest.py`, `models/__init__.py`, `test_chat.py`, `test_mcp.py`, `api/chat.py`, `pydantic`, `test_agent.py`, `test_rag.py`, `run_agent`, `test_guards.py`, `sqlalchemy`, `observability.py`, `services/assets.py`, `services/identity.py`, `deps.py`, `retention.py`, `services/pricing.py`, `evals.py`, `health.py`, `base.py`, `create_app`, `main.py`, `ToolContext`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `Milestone checklist` connect `Milestone checklist` to `M6 — Caching`, `shop.py`, `M8 — Production hardening, part 1`, `M9 — Orders + admin order desk`, `M10 — My Studio`, `M11 — Visual design (Juice homepage)`, `M2 — prnter chat + tracing`, `M1 — Catalog, identity, designer, feedback`, `M7 — MCP server`, `M3 — RAG (Qdrant)`, `M5 — Prompt-injection defence + evals`, `milestones.md`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1103448275862069 - nodes in this community are weakly interconnected._