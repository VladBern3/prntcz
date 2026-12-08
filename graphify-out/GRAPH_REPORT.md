# Graph Report - prntcz  (2026-12-08)

## Corpus Check
- 241 files · ~120,876 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 2, .ini 1)

## Summary
- 2744 nodes · 6387 edges · 143 communities (119 shown, 24 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 245 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `222062bc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_mcp.py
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
- services/knowledge.py
- tsconfig.json
- CLAUDE.md
- .claude/CLAUDE.md
- evals/README.md
- knowledge/README.md
- uuid
- prnt-backend
- services/orders.py
- test_chat.py
- services/catalog.py
- DesignerView.vue
- DesignerCanvas.vue
- test_agent.py
- test_designs.py
- vue-i18n
- api/chat.py
- ProposalCard.vue
- AdminKnowledgeView.vue
- test_health.py
- ChatWidget.vue
- test_rag.py
- AdminKnowledgeDocView.vue
- server.py
- guards.py
- deps.py
- observability.py
- Base
- environment
- sqlalchemy
- test_catalog.py
- backend
- auth.py
- StudioView.vue
- postgres
- test_knowledge.py
- M1 — Catalog, identity, designer, feedback
- retention.py
- healthcheck
- list_chats
- Orders and fulfilment
- prnter_v1.md
- test_orders.py
- Cancellation, returns and complaints
- vue
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- Activity
- Principal
- mockups.ts
- AdminChatView.vue
- test_guards.py
- knowledge_convert.py
- prnter_v3.md
- prnter_v2.md
- judge.py
- volumes
- api/quotes.py
- vitest
- api/knowledge.py
- geometry.ts
- prnter_v4.md
- _FakeStream
- prnter_v5.md
- test_disconnect_mid_answer_stores_partial
- adminer
- schemas/designs.py
- ApiStatus.vue
- StudioView.vue
- FakeLLM
- M3 — RAG (Qdrant)
- post
- get_settings
- AdminUsersView.vue
- OriginCheckMiddleware
- main.py
- services/admin_chats.py
- Operations runbook
- chat
- M6 — Caching
- pdf_to_knowledge.py
- M8 — Production hardening, part 1
- prnter_v6.md
- M9 — Orders + admin order desk
- parse_document
- base.py
- Agent team
- restore.sh
- milestones.md
- backup.sh
- ADR 0011 — Knowledge base edited in the admin
- evals.py
- M10 — My Studio
- M11 — Visual design (Juice homepage)
- M2 — prnter chat + tracing
- RequestIdMiddleware
- M7 — MCP server
- calculate_quote
- knowledge_import_v1.md
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors
- scan_input
- ok
- teamctl.py
- test_admin_chats.py
- M14 — Roles and permissions
- ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics
- ADR 0010 — Orders and the admin order desk
- chat
- team-lead.md
- backend-dev.md
- ADR 0005 — prnter tools, agent loop and permissions
- M4 — Tools + permissions
- M12 — Admin: prnter chat review
- frontend-dev.md
- ADR 0012 — Roles and permissions
- M5 — Prompt-injection defence + evals
- qa-engineer.md
- M13 — Knowledge base in the admin
- Milestone checklist
- _system_blocks
- OutputCheck

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 102 edges
2. `Principal` - 87 edges
3. `Completion` - 42 edges
4. `run_turn()` - 31 edges
5. `FakeLLM` - 30 edges
6. `post()` - 30 edges
7. `ToolContext` - 28 edges
8. `vue-i18n` - 28 edges
9. `vue` - 28 edges
10. `Toolset` - 27 edges

## Surprising Connections (you probably didn't know these)
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `Threat model` --references--> `calculate_quote()`  [INFERRED]
  docs/adr/0006-prompt-injection-defence.md → backend/app/ai/tools/shop.py
- `AI assistant (prnter)` --references--> `calculate_quote()`  [INFERRED]
  README.md → backend/app/ai/tools/shop.py
- `Consequences` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0005-agent-tools-and-permissions.md → backend/app/ai/tools/shop.py
- `Measurement (`python -m app.ai.cachebench`, 2026-12-07)` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0007-caching.md → backend/app/ai/tools/shop.py

## Import Cycles
- None detected.

## Communities (143 total, 24 thin omitted)

### Community 0 - "test_mcp.py"
Cohesion: 0.07
Nodes (28): NoInput, main(), build_server(), _DomainTool, IdentityError, _json(), principal_for(), call() (+20 more)

### Community 1 - "conftest.py"
Cohesion: 0.13
Nodes (9): get_engine(), get_session(), _session_factory(), admin(), guest(), migrated_db(), new_client(), upload() (+1 more)

### Community 2 - "package.json"
Cohesion: 0.05
Nodes (51): dependencies, @fontsource/archivo@^5.3.1, @fontsource/arimo@^5.3.1, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1 (+43 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "services/chat.py"
Cohesion: 0.11
Nodes (13): canary(), load(), Prompt, _sse(), add_user_message(), ConversationFullError, ConversationOutdatedError, create_conversation() (+5 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.07
Nodes (28): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP (+20 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.15
Nodes (13): AI assistant (prnter), Layout, MCP server (M7, see ADR 0008), Operations (M8, see ADR 0009 and `docs/operations.md`), Option A — everything in Docker (simplest), Option B — development with hot reload, Orders and admin (M9, see ADR 0010), Prerequisites (+5 more)

### Community 7 - "frontend"
Cohesion: 0.29
Nodes (7): VITE_ADMIN_HOST, args, context, build, depends_on, ports, frontend

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.11
Nodes (17): Base, Conversation, Asset, Design, DesignRevision, Feedback, OwnedMixin, AuthSession (+9 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.05
Nodes (39): AdminOrderDetail, AdminOrderSummary, ChatFlag, ChatList, ChatSort, ChatSummary, DeliveryMethod, FieldError (+31 more)

### Community 12 - "services/knowledge.py"
Cohesion: 0.13
Nodes (30): KnowledgeDocument, ChunkChange, IndexReport, KnowledgeSummary, _actor_email(), archive(), _audit(), bump() (+22 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 19 - "uuid"
Cohesion: 0.10
Nodes (9): main(), hash_password(), test_unknown_conversation_404(), login(), _login(), test_cli_set_role(), test_customers_and_guests_have_no_admin_access(), test_permission_matrix_is_monotonic() (+1 more)

### Community 22 - "services/orders.py"
Cohesion: 0.06
Nodes (28): get_order(), list_orders(), my_order(), my_orders(), order_asset(), place_order(), update_order(), not_found() (+20 more)

### Community 23 - "test_chat.py"
Cohesion: 0.16
Nodes (19): _Boom, events(), new_conv(), send(), test_assistant_meta_recorded(), test_catalog_block_is_deterministic_and_has_no_prices(), test_conversation_full(), test_conversation_survives_sign_up() (+11 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.16
Nodes (21): get_product(), list_discount_tiers(), list_products(), patch_product(), patch_variant(), AuditEvent, AdminProductPatch, AdminVariantPatch (+13 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (27): Asset, applyDesign(), area, areaCode, areaPlacements, busy, canOrder, colorHex (+19 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.18
Nodes (14): container, drawGarment(), emit, fallbackRect(), images, loadImage(), props, render() (+6 more)

### Community 27 - "test_agent.py"
Cohesion: 0.20
Nodes (17): FakeStep, ask(), _Empty, events(), make_design(), principal_of(), test_design_change_is_proposed_not_applied(), test_design_tools_without_open_design() (+9 more)

### Community 29 - "test_designs.py"
Cohesion: 0.14
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 30 - "vue-i18n"
Cohesion: 0.06
Nodes (39): ADMIN_HOST, adminBase(), adminHref(), isAdminHost(), shopHref(), Permission, email, initial (+31 more)

### Community 31 - "api/chat.py"
Cohesion: 0.09
Nodes (17): LLM, ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_retriever(), get_toolset() (+9 more)

### Community 32 - "ProposalCard.vue"
Cohesion: 0.09
Nodes (21): Design, DesignDocument, apply(), label(), named(), openDesign, props, qty() (+13 more)

### Community 33 - "AdminKnowledgeView.vue"
Cohesion: 0.06
Nodes (28): ImportResult, IndexReport, KnowledgeDetail, KnowledgeSummary, DETAIL, json(), PREVIEW, stub (+20 more)

### Community 34 - "test_health.py"
Cohesion: 0.09
Nodes (19): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), create_app(), app() (+11 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.08
Nodes (37): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+29 more)

### Community 36 - "test_rag.py"
Cohesion: 0.07
Nodes (28): scan_document(), load_directory(), HashEmbedder, _existing_or_empty(), main(), sync(), SyncReport, _esc() (+20 more)

### Community 37 - "AdminKnowledgeDocView.vue"
Cohesion: 0.09
Nodes (28): KnowledgeContent, KnowledgePreview, KnowledgeSection, archive(), busy, CHANGE_CLASS, content, dirty (+20 more)

### Community 38 - "server.py"
Cohesion: 0.08
Nodes (13): change_role(), list_users(), User, RoleChange, UserList, UserOut, _can_manage(), change_role() (+5 more)

### Community 40 - "guards.py"
Cohesion: 0.22
Nodes (6): _amount(), _amounts_in(), _grounded_amounts(), leaks_prompt(), _norm(), _words()

### Community 41 - "deps.py"
Cohesion: 0.15
Nodes (7): current_principal(), optional_principal(), require(), assignable(), has(), Permission, permissions()

### Community 42 - "observability.py"
Cohesion: 0.06
Nodes (23): Completion, customer_text(), estimate_cost_usd(), _last_user_text(), _client(), Generation, mask(), pseudonym() (+15 more)

### Community 43 - "Base"
Cohesion: 0.16
Nodes (7): Base, Concurrency, Guards, LeadFencing, Lifecycle, task(), Validation

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "sqlalchemy"
Cohesion: 0.11
Nodes (7): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade()

### Community 46 - "test_catalog.py"
Cohesion: 0.14
Nodes (5): PrintArea, Product, Variant, seed_catalog(), seed_discount_tiers()

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "auth.py"
Cohesion: 0.10
Nodes (26): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+18 more)

### Community 49 - "StudioView.vue"
Cohesion: 0.12
Nodes (17): Order, areaName(), canOrder(), colorOf(), designs, error, isGuest, loading (+9 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "test_knowledge.py"
Cohesion: 0.09
Nodes (15): ClaudeConverter, ConvertedDoc, FakeConverter, get_converter(), _Item, _Section, LLMError, _map_error() (+7 more)

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "retention.py"
Cohesion: 0.08
Nodes (19): is_staff(), _delete_owned(), erase(), EraseRefused, _now(), purge(), _remove_files(), get_storage() (+11 more)

### Community 54 - "healthcheck"
Cohesion: 0.27
Nodes (10): interval, retries, test, timeout, healthcheck, healthcheck, image, ports (+2 more)

### Community 55 - "list_chats"
Cohesion: 0.14
Nodes (3): get_ai_metrics(), get_chat(), list_chats()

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

### Community 60 - "vue"
Cohesion: 0.05
Nodes (38): api(), ApiError, Options, session, busy, email, error, password (+30 more)

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.16
Nodes (17): Decoration, QuoteLine, QuoteOut, QuoteRequest, StockLine, StockRequest, FieldError, check_stock() (+9 more)

### Community 65 - "Principal"
Cohesion: 0.19
Nodes (14): ensure_owner(), is_owner(), owner_fields(), Principal, create_design(), delete_design(), DesignValidationError, get_design() (+6 more)

### Community 66 - "mockups.ts"
Cohesion: 0.17
Nodes (11): PrintArea, Rect, AREA_LAYOUT, areaRectOnPhoto(), areaSide(), Calibration, catalogImage(), Mockup (+3 more)

### Community 67 - "AdminChatView.vue"
Cohesion: 0.10
Nodes (16): ChatDetail, TurnTrace, DETAIL, json(), stub, SUMMARY, TRACE, chat (+8 more)

### Community 68 - "test_guards.py"
Cohesion: 0.30
Nodes (9): check_output(), test_canary_leak_is_blocked(), test_external_links_are_flagged(), test_injection_signals(), test_invented_price_is_flagged(), test_normal_questions_are_not_flagged(), test_prices_from_tools_are_grounded(), test_secrets_are_blocked() (+1 more)

### Community 69 - "knowledge_convert.py"
Cohesion: 0.12
Nodes (18): _clip(), Conversion, convert(), Converter, ConvertError, extract_text(), _looks_like_knowledge(), KnowledgeContent (+10 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "judge.py"
Cohesion: 0.24
Nodes (4): judge(), Verdict, test_judge_uses_structured_output(), Decisions

### Community 73 - "volumes"
Cohesion: 0.25
Nodes (7): name, services, volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "api/quotes.py"
Cohesion: 0.31
Nodes (4): create(), get(), _invalid(), stock()

### Community 75 - "vitest"
Cohesion: 0.05
Nodes (47): Me, Role, design(), doc(), proposal, mountAs(), stub, i18n (+39 more)

### Community 76 - "api/knowledge.py"
Cohesion: 0.11
Nodes (17): archive(), _conflict(), create_document(), discard_draft(), _doc(), get_document(), import_file(), list_documents() (+9 more)

### Community 77 - "geometry.ts"
Cohesion: 0.27
Nodes (7): Placement, fromStage(), initialPlacement(), NodeGeom, placementFits(), toStage(), invalid

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 79 - "_FakeStream"
Cohesion: 0.25
Nodes (3): _delta(), _FakeStream, stream()

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 81 - "test_disconnect_mid_answer_stores_partial"
Cohesion: 0.20
Nodes (5): _close_when_idle(), llm(), same_session(), _reset_limiter(), test_disconnect_mid_answer_stores_partial()

### Community 82 - "adminer"
Cohesion: 0.29
Nodes (7): depends_on, environment, image, ports, profiles, ADMINER_DEFAULT_SERVER, adminer

### Community 85 - "schemas/designs.py"
Cohesion: 0.22
Nodes (11): create(), delete(), get(), _invalid(), list_mine(), update(), DesignCreate, DesignDocument (+3 more)

### Community 86 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 87 - "StudioView.vue"
Cohesion: 0.04
Nodes (45): DiscountTier, OrderStatus, Product, COLORS, { t }, formatPrice(), useLocalized(), error (+37 more)

### Community 88 - "FakeLLM"
Cohesion: 0.36
Nodes (7): FakeLLM, set_llm(), test_llm_error_event_and_recovery(), test_refusal_replaces_partial_output(), _send(), test_clean_answer_passes(), test_leaking_answer_is_replaced_and_logged()

### Community 89 - "M3 — RAG (Qdrant)"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M3 — RAG (Qdrant), Plan

### Community 90 - "post"
Cohesion: 0.14
Nodes (17): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage, png_bytes(), post(), test_decompression_bomb_is_rejected() (+9 more)

### Community 91 - "get_settings"
Cohesion: 0.06
Nodes (19): Embedder, embedder_loaded(), FastEmbedder, get_embedder(), QueryCache, _cos(), evaluate(), main() (+11 more)

### Community 93 - "AdminUsersView.vue"
Cohesion: 0.12
Nodes (16): AssignableRole, BADGE, busy, data, filter, loadError, notice, pending (+8 more)

### Community 95 - "main.py"
Cohesion: 0.07
Nodes (7): AssetOut, content(), upload(), FeedbackAck, FeedbackIn, submit(), normalize_phone()

### Community 97 - "services/admin_chats.py"
Cohesion: 0.13
Nodes (16): ChatDetail, ChatList, ChatMessageOut, ChatSummary, ChatTotals, LinkedOrder, TurnTrace, _blocked() (+8 more)

### Community 98 - "Operations runbook"
Cohesion: 0.25
Nodes (7): Backups, Data retention and erasure, Deploy and rollback, Incident playbooks, Monitoring, Operations runbook, Release gates

### Community 99 - "chat"
Cohesion: 0.29
Nodes (3): chat(), _reset_limiter(), same_session()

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

### Community 105 - "parse_document"
Cohesion: 0.14
Nodes (13): Chunk, DocumentError, parse_document(), flush(), parse_front_matter(), slugify(), split_front_matter(), _unique() (+5 more)

### Community 106 - "base.py"
Cohesion: 0.09
Nodes (23): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), check(), ToolCall (+15 more)

### Community 107 - "Agent team"
Cohesion: 0.14
Nodes (13): Agent team, Dry run (validated 2026-12-08), Environment isolation, Events, Git isolation, Known limitations, Live activity (for the agent dashboard), Orchestration mechanism (+5 more)

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "milestones.md"
Cohesion: 0.07
Nodes (22): ADR 0001 — Stack and milestone order, Consequences, Context, Decisions, Milestone order (AI-first, replaces plan §7 ordering), Readiness policy, ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences (+14 more)

### Community 111 - "ADR 0011 — Knowledge base edited in the admin"
Cohesion: 0.40
Nodes (4): ADR 0011 — Knowledge base edited in the admin, Consequences, Context, Decisions

### Community 112 - "evals.py"
Cohesion: 0.10
Nodes (27): main(), run_config(), eval_guest(), main(), make_design(), _retrieval(), run_case(), run_suite() (+19 more)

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
Cohesion: 0.14
Nodes (19): ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput, get_catalog() (+11 more)

### Community 120 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.33
Nodes (5): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

### Community 121 - "scan_input"
Cohesion: 0.50
Nodes (3): _decoded_b64(), scan_input(), test_base64_hidden_instructions()

### Community 124 - "teamctl.py"
Cohesion: 0.05
Nodes (63): test_fixtures_are_well_formed(), append_transition(), handle(), live_path(), load_live(), main(), now(), parse_ts() (+55 more)

### Community 125 - "test_admin_chats.py"
Cohesion: 0.26
Nodes (8): ChatMessage, chat(), test_chats_are_admin_only(), test_detail_has_traces_and_orders_and_is_audited(), test_list_shows_cost_flags_and_the_customers_orders(), test_old_conversations_are_outside_the_period(), add_turn(), test_ai_metrics_summary()

### Community 126 - "M14 — Roles and permissions"
Cohesion: 0.50
Nodes (4): Acceptance tests, Follow-ups (not blocking), M14 — Roles and permissions, Plan

### Community 127 - "ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics"
Cohesion: 0.40
Nodes (4): ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics, Consequences, Context, Decisions

### Community 128 - "ADR 0010 — Orders and the admin order desk"
Cohesion: 0.40
Nodes (4): ADR 0010 — Orders and the admin order desk, Consequences, Context, Decisions

### Community 130 - "team-lead.md"
Cohesion: 0.29
Nodes (6): Never, Planning, Reporting to the owner, Review, QA, integration, Running tasks, Start of every session (also after an interruption)

### Community 131 - "backend-dev.md"
Cohesion: 0.33
Nodes (5): Before editing, Before reporting "ready for review", Database and tests (isolation), Report (final message), Work

### Community 132 - "ADR 0005 — prnter tools, agent loop and permissions"
Cohesion: 0.50
Nodes (3): ADR 0005 — prnter tools, agent loop and permissions, Consequences, Context

### Community 133 - "M4 — Tools + permissions"
Cohesion: 0.50
Nodes (4): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M4 — Tools + permissions

### Community 134 - "M12 — Admin: prnter chat review"
Cohesion: 0.50
Nodes (4): Acceptance tests, Follow-ups (not blocking), M12 — Admin: prnter chat review, Plan

### Community 135 - "frontend-dev.md"
Cohesion: 0.40
Nodes (4): Before editing, Before reporting "ready for review", Report (final message), Work

### Community 136 - "ADR 0012 — Roles and permissions"
Cohesion: 0.40
Nodes (4): ADR 0012 — Roles and permissions, Consequences, Context, Decisions

### Community 137 - "M5 — Prompt-injection defence + evals"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M5 — Prompt-injection defence + evals, Plan

### Community 138 - "qa-engineer.md"
Cohesion: 0.50
Nodes (3): Report (final message), Review and test, Setup

### Community 139 - "M13 — Knowledge base in the admin"
Cohesion: 0.50
Nodes (4): Acceptance tests, Follow-ups (not blocking), M13 — Knowledge base in the admin, Plan

### Community 140 - "Milestone checklist"
Cohesion: 0.50
Nodes (4): Known limitations / open business decisions, M0 — Foundation ✅, Milestone checklist, Not planned now

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1190 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `test_mcp.py`, `conftest.py`, `services/chat.py`, `test_chat.py`, `test_agent.py`, `api/chat.py`, `test_health.py`, `test_rag.py`, `guards.py`, `deps.py`, `observability.py`, `sqlalchemy`, `auth.py`, `test_knowledge.py`, `retention.py`, `services/pricing.py`, `knowledge_convert.py`, `judge.py`, `FakeLLM`, `post`, `main.py`, `base.py`, `evals.py`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 50 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 50 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_mcp.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06711915535444947 - nodes in this community are weakly interconnected._
- **Why does `Milestone checklist` connect `Milestone checklist` to `M6 — Caching`, `M4 — Tools + permissions`, `M12 — Admin: prnter chat review`, `M8 — Production hardening, part 1`, `M9 — Orders + admin order desk`, `M5 — Prompt-injection defence + evals`, `M13 — Knowledge base in the admin`, `milestones.md`, `M10 — My Studio`, `M11 — Visual design (Juice homepage)`, `M2 — prnter chat + tracing`, `M1 — Catalog, identity, designer, feedback`, `M7 — MCP server`, `M3 — RAG (Qdrant)`, `M14 — Roles and permissions`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13438735177865613 - nodes in this community are weakly interconnected._