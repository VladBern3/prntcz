# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 184 files · ~75,521 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1923 nodes · 4554 edges · 115 communities (91 shown, 24 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 190 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0383ac90`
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
- services/designs.py
- ChatWidget.spec.ts
- api/chat.py
- base.py
- test_agent.py
- AdminOrderView.vue
- ChatWidget.vue
- ingest.py
- evals.py
- ChatMessage
- test_guards.py
- sqlalchemy
- observability.py
- config.py
- environment
- ToolContext
- shop.py
- backend
- guards.py
- test_quotes.py
- postgres
- Milestone checklist
- retention.py
- healthcheck
- ADR 0001 — Stack and milestone order
- Orders and fulfilment
- prnter_v1.md
- test_orders.py
- Cancellation, returns and complaints
- .stream
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- services/chat.py
- Retrieval
- ProposalCard.vue
- Principal
- test_retention.py
- test_rag.py
- prnter_v3.md
- prnter_v2.md
- documents.py
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- embeddings.py
- post
- health.py
- prnter_v4.md
- get_session_factory
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- qdrant
- AdminOrdersView.vue
- QueryCache
- ApiStatus.vue
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors
- pathlib
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- get_settings
- get_ai_metrics
- create_app
- _FakeStream
- Operations runbook
- Settings
- submit
- LocalStorage
- _DomainTool
- prnter_v6.md
- api
- services/pricing.py
- ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics
- build_mockups.py
- restore.sh
- ADR 0010 — Orders and the admin order desk
- backup.sh
- services/orders.py
- ConversationOutdatedError
- ADR 0005 — prnter tools, agent loop and permissions
- M4 — Tools + permissions

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 97 edges
2. `Principal` - 68 edges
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
- `Consequences` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0005-agent-tools-and-permissions.md → backend/app/ai/tools/shop.py
- `Measurement (`python -m app.ai.cachebench`, 2026-12-07)` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0007-caching.md → backend/app/ai/tools/shop.py

## Import Cycles
- None detected.

## Communities (115 total, 24 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.23
Nodes (13): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+5 more)

### Community 1 - "conftest.py"
Cohesion: 0.11
Nodes (12): main(), hash_password(), get_engine(), get_session(), _session_factory(), admin(), db(), guest() (+4 more)

### Community 2 - "package.json"
Cohesion: 0.06
Nodes (41): konva@^10.13.0, devDependencies, eslint@^10.16.0, @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @tailwindcss/vite@^4.3.5 (+33 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.07
Nodes (37): dependencies, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, Me, locales, session (+29 more)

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
Nodes (15): Base, PrintArea, Product, Variant, Asset, Design, OwnedMixin, AuthSession (+7 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.09
Nodes (25): AdminOrderDetail, AdminOrderSummary, Asset, DeliveryMethod, DesignDocument, FieldError, Order, Pricing (+17 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/identity.py"
Cohesion: 0.16
Nodes (14): hash_token(), new_session_token(), verify_password(), User, create_session(), EmailTakenError, _hand_over(), InvalidCredentialsError (+6 more)

### Community 23 - "test_chat.py"
Cohesion: 0.12
Nodes (26): LLMError, _map_error(), _system_blocks(), _Boom, events(), new_conv(), send(), set_llm() (+18 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (27): applyDesign(), area, areaCode, areaPlacements, busy, canOrder, colorHex, colors (+19 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.10
Nodes (28): Placement, PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage() (+20 more)

### Community 27 - "test_mcp.py"
Cohesion: 0.16
Nodes (11): main(), build_server(), IdentityError, principal_for(), call(), test_discovery_lists_only_approved_tools_with_strict_schemas(), test_invalid_and_injected_arguments_are_rejected(), test_quote_through_mcp_matches_the_chat_tool_and_is_owned() (+3 more)

### Community 29 - "services/designs.py"
Cohesion: 0.05
Nodes (47): AssetOut, content(), upload(), create(), get(), _invalid(), list_mine(), update() (+39 more)

### Community 30 - "ChatWidget.spec.ts"
Cohesion: 0.09
Nodes (11): @vue/test-utils@^2.6.0, json(), mountIt(), ORDER, PRODUCT, DESIGN, json(), QUOTE (+3 more)

### Community 31 - "api/chat.py"
Cohesion: 0.09
Nodes (17): LLM, _close_when_idle(), ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_retriever() (+9 more)

### Community 32 - "base.py"
Cohesion: 0.15
Nodes (11): check(), judge(), Verdict, test_check_all_and_sources(), test_check_guard_flags(), test_check_rules(), test_check_tools_and_proposals(), test_fixtures_are_well_formed() (+3 more)

### Community 33 - "test_agent.py"
Cohesion: 0.14
Nodes (23): FakeLLM, FakeStep, ask(), chat(), _Empty, events(), make_design(), _reset_limiter() (+15 more)

### Community 34 - "AdminOrderView.vue"
Cohesion: 0.09
Nodes (26): Product, formatPrice(), useLocalized(), catalogImage(), areas, assetUrl(), busy, error (+18 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.09
Nodes (29): ApiError, Options, busy, conversationId, error, errorKey(), input, KNOWN_ERRORS (+21 more)

### Community 36 - "ingest.py"
Cohesion: 0.14
Nodes (7): Chunk, _existing_or_empty(), sync(), SyncReport, chunk_payload(), KnowledgeStore, point_id()

### Community 38 - "ChatMessage"
Cohesion: 0.30
Nodes (8): ChatMessage, Conversation, add_user_message(), create_conversation(), get_conversation(), list_messages(), add_turn(), test_ai_metrics_summary()

### Community 40 - "test_guards.py"
Cohesion: 0.15
Nodes (13): check_output(), _decoded_b64(), OutputCheck, scan_input(), test_base64_hidden_instructions(), test_canary_leak_is_blocked(), test_external_links_are_flagged(), test_injection_signals() (+5 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.12
Nodes (6): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.11
Nodes (15): _client(), mask(), pseudonym(), redact(), shutdown(), start_generation(), RateLimiter, test_cost_estimate() (+7 more)

### Community 43 - "config.py"
Cohesion: 0.10
Nodes (5): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "ToolContext"
Cohesion: 0.14
Nodes (18): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), _error(), Tool (+10 more)

### Community 46 - "shop.py"
Cohesion: 0.15
Nodes (19): ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput, get_catalog() (+11 more)

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "guards.py"
Cohesion: 0.15
Nodes (9): _amount(), _amounts_in(), canary(), _grounded_amounts(), leaks_prompt(), _norm(), _words(), load() (+1 more)

### Community 49 - "test_quotes.py"
Cohesion: 0.27
Nodes (12): quote(), test_discount_tiers(), test_foreign_design_link_is_404(), test_invalid_requests(), test_method_not_allowed(), test_price_fields_cannot_be_sent(), test_print_has_no_setup_fee_and_each_embroidered_area_has_one(), test_quantity_bounds() (+4 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 52 - "Milestone checklist"
Cohesion: 0.05
Nodes (44): Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests (+36 more)

### Community 53 - "retention.py"
Cohesion: 0.18
Nodes (9): AuditEvent, _delete_owned(), erase(), EraseRefused, _now(), purge(), _remove_files(), get_storage() (+1 more)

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
Cohesion: 0.19
Nodes (17): FakeStorage, make_design(), order_body(), place(), test_admin_desk_lists_details_and_production_spec(), test_admin_downloads_only_order_logos(), test_admin_endpoints_need_admin(), test_customer_erasure_keeps_the_order_snapshot() (+9 more)

### Community 59 - "Cancellation, returns and complaints"
Cohesion: 0.13
Nodes (14): Can I cancel my order?, Can I return personalized goods if I change my mind?, Can I use any logo?, Cancellation, returns and complaints, Care and customer support, FAQ and Customer Policies, How do I contact support?, How should I wash decorated clothing? (+6 more)

### Community 60 - ".stream"
Cohesion: 0.33
Nodes (3): ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences, Context

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.13
Nodes (18): create(), get(), _invalid(), stock(), QuoteOut, QuoteRequest, StockLine, StockRequest (+10 more)

### Community 64 - "services/chat.py"
Cohesion: 0.08
Nodes (25): main(), run_config(), eval_guest(), main(), _retrieval(), run_case(), run_suite(), AnthropicLLM (+17 more)

### Community 65 - "Retrieval"
Cohesion: 0.14
Nodes (10): _esc(), render_context(), Retrieval, llm(), same_session(), _reset_limiter(), test_disconnect_mid_answer_stores_partial(), chat() (+2 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.13
Nodes (17): Design, apply(), label(), named(), openDesign, props, qty(), design() (+9 more)

### Community 67 - "Principal"
Cohesion: 0.19
Nodes (7): admin_principal(), current_principal(), optional_principal(), Principal, principal_of(), owner(), same_session()

### Community 68 - "test_retention.py"
Cohesion: 0.16
Nodes (10): Feedback, count(), FakeStorage, make_design(), test_customer_erase_needs_password_and_removes_account(), test_expired_guest_content_is_purged_with_files(), test_guest_can_erase_everything(), test_inactive_conversations_old_quotes_and_feedback() (+2 more)

### Community 69 - "test_rag.py"
Cohesion: 0.19
Nodes (16): parse_document(), HashEmbedder, Hit, _ms(), retrieve(), doc(), _hit(), test_chat_does_not_wait_for_a_loading_model() (+8 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "documents.py"
Cohesion: 0.17
Nodes (9): scan_document(), DocumentError, load_directory(), flush(), parse_front_matter(), slugify(), _unique(), test_owner_documents_pass_the_injection_scan() (+1 more)

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.25
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "embeddings.py"
Cohesion: 0.19
Nodes (5): Embedder, FastEmbedder, _cos(), evaluate(), main()

### Community 76 - "post"
Cohesion: 0.30
Nodes (12): png_bytes(), post(), test_decompression_bomb_is_rejected(), test_filename_is_sanitized(), test_gif_is_rejected(), test_jpeg_is_reencoded_to_png(), test_metadata_and_trailing_payload_are_stripped(), test_renamed_non_image_is_rejected() (+4 more)

### Community 77 - "health.py"
Cohesion: 0.12
Nodes (14): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), _fail(), _ok() (+6 more)

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 79 - "get_session_factory"
Cohesion: 0.20
Nodes (4): make_design(), _sse(), get_session_factory(), Event

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 81 - "ADR 0008 — MCP server: a thin adapter over the tool registry"
Cohesion: 0.40
Nodes (4): ADR 0008 — MCP server: a thin adapter over the tool registry, Consequences, Context, Tests

### Community 82 - "qdrant"
Cohesion: 0.50
Nodes (4): image, ports, volumes, qdrant

### Community 85 - "AdminOrdersView.vue"
Cohesion: 0.15
Nodes (10): OrderStatus, error, loading, orders, q, status, STATUSES, { t, locale } (+2 more)

### Community 86 - "QueryCache"
Cohesion: 0.38
Nodes (3): QueryCache, test_query_cache_reuses_vectors(), embed_query()

### Community 87 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.33
Nodes (5): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

### Community 91 - "PRNT.CZ — Product and Engineering Development Plan"
Cohesion: 0.22
Nodes (9): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 8. Definition of done and documentation, 9. First Claude Code task, Assumptions requiring owner approval (+1 more)

### Community 93 - "6. AI agent design"
Cohesion: 0.22
Nodes (9): 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP, 6.4 Agent execution and conversational UI, 6.5 Permissions and security, 6.6 Cache, 6.7 Traces and observability, 6.8 AI evaluations (+1 more)

### Community 94 - "get_settings"
Cohesion: 0.13
Nodes (14): embedder_loaded(), get_embedder(), main(), get_client(), get_store(), KnowledgeState, run(), start() (+6 more)

### Community 95 - "get_ai_metrics"
Cohesion: 0.15
Nodes (3): get_ai_metrics(), _pct(), summary()

### Community 96 - "create_app"
Cohesion: 0.28
Nodes (5): create_app(), app(), make_client(), _make(), test_ready_against_real_services()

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

### Community 104 - "api"
Cohesion: 0.33
Nodes (6): api(), consentNeedsPhone, form, state, submit(), { t }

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
Cohesion: 0.06
Nodes (31): get_order(), list_orders(), my_order(), my_orders(), order_asset(), place_order(), update_order(), not_found() (+23 more)

### Community 113 - "ADR 0005 — prnter tools, agent loop and permissions"
Cohesion: 0.50
Nodes (3): ADR 0005 — prnter tools, agent loop and permissions, Consequences, Context

### Community 114 - "M4 — Tools + permissions"
Cohesion: 0.50
Nodes (4): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M4 — Tools + permissions

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 819 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `conftest.py`, `models/__init__.py`, `services/identity.py`, `test_chat.py`, `test_mcp.py`, `services/designs.py`, `api/chat.py`, `base.py`, `test_agent.py`, `evals.py`, `ChatMessage`, `sqlalchemy`, `observability.py`, `config.py`, `ToolContext`, `guards.py`, `retention.py`, `services/pricing.py`, `services/chat.py`, `Principal`, `test_rag.py`, `embeddings.py`, `health.py`, `get_ai_metrics`, `create_app`, `Settings`, `services/pricing.py`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 34 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Why does `calculate_quote()` connect `shop.py` to `PRNT.CZ`, `ToolContext`, `M4 — Tools + permissions`, `ADR 0006 — Prompt-injection defence and LLM-judged evals`, `services/pricing.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.06342494714587738 - nodes in this community are weakly interconnected._