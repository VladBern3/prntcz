# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 186 files · ~77,110 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1963 nodes · 4601 edges · 114 communities (88 shown, 26 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 167 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5e51f97a`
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
- request_id.py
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
- test_mcp.py
- test_auth.py
- test_designs.py
- ChatWidget.spec.ts
- api/chat.py
- config.py
- test_agent.py
- AdminOrderView.vue
- ChatWidget.vue
- not_found
- server.py
- schemas/designs.py
- test_guards.py
- sqlalchemy
- observability.py
- authz.py
- environment
- base.py
- shop.py
- backend
- StudioView.vue
- test_quotes.py
- postgres
- ToolContext
- Milestone checklist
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
- services/chat.py
- test_disconnect_mid_answer_stores_partial
- ProposalCard.vue
- Principal
- test_retention.py
- test_rag.py
- prnter_v3.md
- prnter_v2.md
- api/assets.py
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- embeddings.py
- test_health.py
- health.py
- prnter_v4.md
- ai_metrics.py
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- qdrant
- FakeLLM
- OriginCheckMiddleware
- ApiStatus.vue
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- calculate_quote
- chat
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- get_settings
- get_ai_metrics
- main.py
- _FakeStream
- Operations runbook
- RateLimiter
- submit
- LocalStorage
- _DomainTool
- prnter_v6.md
- _system_blocks
- ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics
- build_mockups.py
- restore.sh
- ADR 0010 — Orders and the admin order desk
- backup.sh
- services/orders.py
- ConversationOutdatedError

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 97 edges
2. `Principal` - 69 edges
3. `Completion` - 37 edges
4. `run_turn()` - 31 edges
5. `FakeLLM` - 30 edges
6. `ToolContext` - 28 edges
7. `Toolset` - 27 edges
8. `Base` - 26 edges
9. `run_agent()` - 25 edges
10. `Retrieval` - 24 edges

## Surprising Connections (you probably didn't know these)
- `AI assistant (prnter)` --references--> `calculate_quote()`  [INFERRED]
  README.md → backend/app/ai/tools/shop.py
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `Plan` --references--> `get_catalog()`  [INFERRED]
  docs/milestones.md → backend/app/ai/tools/shop.py
- `Threat model` --references--> `calculate_quote()`  [INFERRED]
  docs/adr/0006-prompt-injection-defence.md → backend/app/ai/tools/shop.py
- `Consequences` --references--> `evaluate()`  [INFERRED]
  docs/adr/0004-rag-knowledge-base.md → backend/app/ai/rag/evaluate.py

## Import Cycles
- None detected.

## Communities (114 total, 26 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.10
Nodes (28): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+20 more)

### Community 1 - "conftest.py"
Cohesion: 0.11
Nodes (11): get_engine(), get_session(), _session_factory(), admin(), app(), db(), guest(), migrated_db() (+3 more)

### Community 2 - "package.json"
Cohesion: 0.07
Nodes (40): konva@^10.13.0, devDependencies, eslint@^10.16.0, @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @tailwindcss/vite@^4.3.5 (+32 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.06
Nodes (37): dependencies, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, api(), ApiError, Options (+29 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.20
Nodes (10): 7. Implementation milestones, M0 — Foundation, M1 — Catalog and identity, M2 — Visual merchandise designer, M3 — Quotes, checkout and fulfillment, M4 — AI assistant and Qdrant RAG, M5 — Agent tools and designer integration, M6 — MCP integration (+2 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.15
Nodes (13): AI assistant (prnter), Layout, MCP server (M7, see ADR 0008), Operations (M8, see ADR 0009 and `docs/operations.md`), Option A — everything in Docker (simplest), Option B — development with hot reload, Orders and admin (M9, see ADR 0010), Prerequisites (+5 more)

### Community 7 - "services"
Cohesion: 0.29
Nodes (6): build, depends_on, ports, name, services, frontend

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.12
Nodes (16): Base, PrintArea, Product, Variant, Asset, Design, DesignRevision, Feedback (+8 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.06
Nodes (34): AdminOrderDetail, AdminOrderSummary, Asset, DeliveryMethod, FieldError, Me, OrderStatus, Pricing (+26 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/identity.py"
Cohesion: 0.16
Nodes (15): hash_password(), hash_token(), new_session_token(), verify_password(), User, create_session(), EmailTakenError, _hand_over() (+7 more)

### Community 23 - "test_chat.py"
Cohesion: 0.16
Nodes (19): _Boom, events(), new_conv(), send(), test_assistant_meta_recorded(), test_catalog_block_is_deterministic_and_has_no_prices(), test_conversation_full(), test_conversation_survives_sign_up() (+11 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (26): applyDesign(), area, areaCode, areaPlacements, busy, canOrder, colorHex, colors (+18 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.10
Nodes (29): Placement, PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage() (+21 more)

### Community 27 - "test_mcp.py"
Cohesion: 0.20
Nodes (9): build_server(), call(), owner(), same_session(), test_discovery_lists_only_approved_tools_with_strict_schemas(), test_invalid_and_injected_arguments_are_rejected(), test_quote_through_mcp_matches_the_chat_tool_and_is_owned(), test_role_filter_is_the_registry_one() (+1 more)

### Community 29 - "test_designs.py"
Cohesion: 0.14
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 30 - "ChatWidget.spec.ts"
Cohesion: 0.06
Nodes (25): vitest@^5.1.2, @vue/test-utils@^2.6.0, locales, session, { t, locale }, i18n, Locale, messages (+17 more)

### Community 31 - "api/chat.py"
Cohesion: 0.09
Nodes (18): LLM, ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_retriever(), get_toolset() (+10 more)

### Community 32 - "config.py"
Cohesion: 0.12
Nodes (3): judge(), Settings, test_judge_uses_structured_output()

### Community 33 - "test_agent.py"
Cohesion: 0.20
Nodes (17): FakeStep, ask(), _Empty, events(), make_design(), principal_of(), test_design_change_is_proposed_not_applied(), test_design_tools_without_open_design() (+9 more)

### Community 34 - "AdminOrderView.vue"
Cohesion: 0.09
Nodes (26): Product, formatPrice(), useLocalized(), catalogImage(), areas, assetUrl(), busy, error (+18 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.10
Nodes (29): DesignDocument, busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log (+21 more)

### Community 36 - "not_found"
Cohesion: 0.13
Nodes (9): not_found(), admin_asset(), admin_get(), admin_list(), admin_update(), get_mine(), _production(), _summary() (+1 more)

### Community 37 - "server.py"
Cohesion: 0.17
Nodes (4): main(), IdentityError, principal_for(), test_unknown_or_missing_identity_refuses_to_start()

### Community 38 - "schemas/designs.py"
Cohesion: 0.22
Nodes (11): create(), delete(), get(), _invalid(), list_mine(), update(), DesignCreate, DesignDocument (+3 more)

### Community 40 - "test_guards.py"
Cohesion: 0.06
Nodes (27): _amount(), _amounts_in(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm(), OutputCheck (+19 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.09
Nodes (6): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.11
Nodes (15): Completion, _client(), Generation, mask(), pseudonym(), redact(), shutdown(), start_generation() (+7 more)

### Community 43 - "authz.py"
Cohesion: 0.14
Nodes (7): main(), Role, AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "base.py"
Cohesion: 0.12
Nodes (15): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), check(), _error() (+7 more)

### Community 46 - "shop.py"
Cohesion: 0.17
Nodes (11): ToolError, ToolResult, check_stock(), _current_design(), DesignChangeInput, get_current_design(), _move(), NoInput (+3 more)

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "StudioView.vue"
Cohesion: 0.12
Nodes (17): Order, areaName(), canOrder(), colorOf(), designs, error, isGuest, loading (+9 more)

### Community 49 - "test_quotes.py"
Cohesion: 0.27
Nodes (12): quote(), test_discount_tiers(), test_foreign_design_link_is_404(), test_invalid_requests(), test_method_not_allowed(), test_price_fields_cannot_be_sent(), test_print_has_no_setup_fee_and_each_embroidered_area_has_one(), test_quantity_bounds() (+4 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "ToolContext"
Cohesion: 0.24
Nodes (9): Tool, ToolContext, Toolset, test_role_filter_hides_and_denies(), test_step_usage_is_recorded_per_model_call(), test_tool_timeout_and_bounded_output(), slow(), test_tools_not_run_after_refusal_or_truncation() (+1 more)

### Community 52 - "Milestone checklist"
Cohesion: 0.04
Nodes (49): Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests (+41 more)

### Community 53 - "retention.py"
Cohesion: 0.13
Nodes (11): AuditEvent, _delete_owned(), erase(), EraseRefused, _now(), purge(), _remove_files(), start_scheduler() (+3 more)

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
Cohesion: 0.13
Nodes (22): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+14 more)

### Community 64 - "services/chat.py"
Cohesion: 0.07
Nodes (33): main(), run_config(), eval_guest(), main(), make_design(), _retrieval(), run_case(), run_suite() (+25 more)

### Community 65 - "test_disconnect_mid_answer_stores_partial"
Cohesion: 0.20
Nodes (5): _close_when_idle(), llm(), same_session(), _reset_limiter(), test_disconnect_mid_answer_stores_partial()

### Community 66 - "ProposalCard.vue"
Cohesion: 0.14
Nodes (16): Design, apply(), label(), named(), openDesign, props, qty(), design() (+8 more)

### Community 67 - "Principal"
Cohesion: 0.16
Nodes (15): ensure_owner(), is_owner(), owner_fields(), Principal, create_design(), delete_design(), DesignValidationError, get_design() (+7 more)

### Community 68 - "test_retention.py"
Cohesion: 0.17
Nodes (13): ChatMessage, Conversation, add_turn(), test_ai_metrics_summary(), count(), FakeStorage, make_design(), test_customer_erase_needs_password_and_removes_account() (+5 more)

### Community 69 - "test_rag.py"
Cohesion: 0.09
Nodes (24): Chunk, parse_document(), HashEmbedder, _existing_or_empty(), sync(), SyncReport, Hit, _ms() (+16 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "api/assets.py"
Cohesion: 0.22
Nodes (3): AssetOut, content(), upload()

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "embeddings.py"
Cohesion: 0.13
Nodes (8): Embedder, FastEmbedder, QueryCache, _cos(), evaluate(), main(), test_query_cache_reuses_vectors(), embed_query()

### Community 76 - "test_health.py"
Cohesion: 0.27
Nodes (7): _fail(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked(), test_knowledge_start_up_degrades_but_stays_ready(), test_qdrant_outage_degrades_but_stays_ready(), test_ready_when_all_components_ok()

### Community 77 - "health.py"
Cohesion: 0.20
Nodes (7): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), test_knowledge_check_follows_the_warm_up_state()

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 81 - "ADR 0008 — MCP server: a thin adapter over the tool registry"
Cohesion: 0.40
Nodes (4): ADR 0008 — MCP server: a thin adapter over the tool registry, Consequences, Context, Tests

### Community 82 - "qdrant"
Cohesion: 0.50
Nodes (4): image, ports, volumes, qdrant

### Community 85 - "FakeLLM"
Cohesion: 0.36
Nodes (7): FakeLLM, set_llm(), test_llm_error_event_and_recovery(), test_refusal_replaces_partial_output(), _send(), test_clean_answer_passes(), test_leaking_answer_is_replaced_and_logged()

### Community 87 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "calculate_quote"
Cohesion: 0.12
Nodes (20): calculate_quote(), _czk(), get_catalog(), ADR 0005 — prnter tools, agent loop and permissions, Consequences, Context, Decisions, ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors (+12 more)

### Community 90 - "chat"
Cohesion: 0.29
Nodes (3): chat(), _reset_limiter(), same_session()

### Community 91 - "PRNT.CZ — Product and Engineering Development Plan"
Cohesion: 0.22
Nodes (9): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 8. Definition of done and documentation, 9. First Claude Code task, Assumptions requiring owner approval (+1 more)

### Community 93 - "6. AI agent design"
Cohesion: 0.22
Nodes (9): 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP, 6.4 Agent execution and conversational UI, 6.5 Permissions and security, 6.6 Cache, 6.7 Traces and observability, 6.8 AI evaluations (+1 more)

### Community 94 - "get_settings"
Cohesion: 0.08
Nodes (24): canary(), load(), Prompt, DocumentError, load_directory(), flush(), parse_front_matter(), slugify() (+16 more)

### Community 96 - "main.py"
Cohesion: 0.18
Nodes (5): create_app(), lifespan(), make_client(), _make(), test_ready_against_real_services()

### Community 97 - "_FakeStream"
Cohesion: 0.25
Nodes (3): _delta(), _FakeStream, stream()

### Community 98 - "Operations runbook"
Cohesion: 0.25
Nodes (7): Backups, Data retention and erasure, Deploy and rollback, Incident playbooks, Monitoring, Operations runbook, Release gates

### Community 100 - "submit"
Cohesion: 0.29
Nodes (3): FeedbackAck, FeedbackIn, submit()

### Community 103 - "prnter_v6.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 106 - "ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics"
Cohesion: 0.40
Nodes (4): ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics, Consequences, Context, Decisions

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "ADR 0010 — Orders and the admin order desk"
Cohesion: 0.40
Nodes (4): ADR 0010 — Orders and the admin order desk, Consequences, Context, Decisions

### Community 111 - "services/orders.py"
Cohesion: 0.11
Nodes (18): get_order(), list_orders(), my_order(), my_orders(), order_asset(), place_order(), update_order(), OrderStatus (+10 more)

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 843 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `conftest.py`, `services/identity.py`, `test_chat.py`, `api/chat.py`, `config.py`, `test_agent.py`, `server.py`, `test_guards.py`, `sqlalchemy`, `observability.py`, `authz.py`, `base.py`, `ToolContext`, `retention.py`, `services/pricing.py`, `services/chat.py`, `test_rag.py`, `api/assets.py`, `embeddings.py`, `health.py`, `ai_metrics.py`, `FakeLLM`, `main.py`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 24 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10241545893719807 - nodes in this community are weakly interconnected._
- **Why does `Milestone checklist` connect `Milestone checklist` to `calculate_quote`, `milestones.md`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11375661375661375 - nodes in this community are weakly interconnected._