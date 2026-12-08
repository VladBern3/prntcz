# Graph Report - prntcz  (2026-12-08)

## Corpus Check
- 241 files · ~121,375 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 2, .ini 1)

## Summary
- 2749 nodes · 6403 edges · 140 communities (117 shown, 23 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 245 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `87fbdf3f`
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
- Principal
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
- health.py
- ChatWidget.vue
- ingest.py
- AdminKnowledgeDocView.vue
- server.py
- config.py
- vitest
- observability.py
- Base
- environment
- sqlalchemy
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
- vue-i18n
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- Activity
- get_settings
- mockups.ts
- AdminChatView.vue
- list_orders
- knowledge_convert.py
- prnter_v3.md
- prnter_v2.md
- test_eval_fixtures.py
- volumes
- vue-router
- vue
- api/knowledge.py
- geometry.ts
- prnter_v4.md
- _FakeStream
- prnter_v5.md
- test_retention.py
- adminer
- schemas/designs.py
- ApiStatus.vue
- StudioView.vue
- upload
- M3 — RAG (Qdrant)
- post
- warmup.py
- AdminUsersView.vue
- main.py
- deps.py
- test_health.py
- services/admin_chats.py
- Operations runbook
- sse.ts
- M6 — Caching
- make_assets.py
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
- Milestone checklist
- M11 — Visual design (Juice homepage)
- M2 — prnter chat + tracing
- M7 — MCP server
- calculate_quote
- knowledge_import_v1.md
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors
- create_app
- ProposalCard.spec.ts
- resize.ts
- teamctl.py
- Settings
- QueryCache
- ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics
- ADR 0010 — Orders and the admin order desk
- LocalStorage
- team-lead.md
- backend-dev.md
- RateLimiter
- M4 — Tools + permissions
- ADR 0001 — Stack and milestone order
- frontend-dev.md
- ADR 0012 — Roles and permissions
- setSize
- qa-engineer.md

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

## Communities (140 total, 23 thin omitted)

### Community 0 - "test_mcp.py"
Cohesion: 0.06
Nodes (27): main(), build_server(), _DomainTool, IdentityError, _json(), principal_for(), call(), owner() (+19 more)

### Community 1 - "conftest.py"
Cohesion: 0.22
Nodes (5): admin(), guest(), new_client(), upload(), _upload()

### Community 2 - "package.json"
Cohesion: 0.05
Nodes (49): dependencies, @fontsource/archivo@^5.3.1, @fontsource/arimo@^5.3.1, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1 (+41 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "services/chat.py"
Cohesion: 0.17
Nodes (12): ChatMessage, Conversation, add_user_message(), ConversationFullError, ConversationOutdatedError, create_conversation(), get_conversation(), _history() (+4 more)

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
Cohesion: 0.09
Nodes (20): Base, PrintArea, Product, Variant, Asset, Design, DesignRevision, Feedback (+12 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.05
Nodes (42): AdminOrderDetail, AdminOrderSummary, ChatFlag, ChatList, ChatSort, ChatSummary, DeliveryMethod, DesignDocument (+34 more)

### Community 12 - "services/knowledge.py"
Cohesion: 0.12
Nodes (31): DocumentError, KnowledgeDocument, IndexReport, _actor_email(), archive(), _audit(), bump(), _chunks() (+23 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 19 - "uuid"
Cohesion: 0.08
Nodes (14): main(), has(), is_staff(), Permission, permissions(), hash_password(), get_session(), _session_factory() (+6 more)

### Community 22 - "Principal"
Cohesion: 0.12
Nodes (16): ensure_owner(), is_owner(), not_found(), Principal, OrderOut, admin_asset(), admin_get(), admin_list() (+8 more)

### Community 23 - "test_chat.py"
Cohesion: 0.11
Nodes (27): _system_blocks(), _Boom, events(), llm(), same_session(), new_conv(), _reset_limiter(), send() (+19 more)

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
Cohesion: 0.13
Nodes (25): FakeLLM, FakeStep, ask(), chat(), _Empty, events(), make_design(), principal_of() (+17 more)

### Community 29 - "test_designs.py"
Cohesion: 0.14
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 30 - "vue-i18n"
Cohesion: 0.11
Nodes (21): ADMIN_HOST, adminBase(), adminHref(), isAdminHost(), shopHref(), bare, NAV, onAdminHost (+13 more)

### Community 31 - "api/chat.py"
Cohesion: 0.09
Nodes (15): _close_when_idle(), ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_toolset(), MessageIn (+7 more)

### Community 32 - "ProposalCard.vue"
Cohesion: 0.21
Nodes (12): apply(), label(), named(), openDesign, props, qty(), State, state (+4 more)

### Community 33 - "AdminKnowledgeView.vue"
Cohesion: 0.08
Nodes (22): ImportResult, IndexReport, KnowledgeSummary, busy, category, docs, errorText(), file (+14 more)

### Community 34 - "health.py"
Cohesion: 0.16
Nodes (9): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), get_engine(), migrated_db() (+1 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.11
Nodes (22): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+14 more)

### Community 36 - "ingest.py"
Cohesion: 0.07
Nodes (20): scan_document(), Chunk, load_directory(), Embedder, FastEmbedder, get_embedder(), _cos(), evaluate() (+12 more)

### Community 37 - "AdminKnowledgeDocView.vue"
Cohesion: 0.09
Nodes (27): KnowledgePreview, KnowledgeSection, archive(), busy, CHANGE_CLASS, content, dirty, discard() (+19 more)

### Community 38 - "server.py"
Cohesion: 0.09
Nodes (15): change_role(), list_users(), assignable(), AuthSession, User, RoleChange, UserList, UserOut (+7 more)

### Community 40 - "config.py"
Cohesion: 0.07
Nodes (23): _amount(), _amounts_in(), canary(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm() (+15 more)

### Community 41 - "vitest"
Cohesion: 0.06
Nodes (16): vitest@^5.1.2, @vue/test-utils@^2.6.0, DETAIL, json(), PREVIEW, stub, SUMMARY, json() (+8 more)

### Community 42 - "observability.py"
Cohesion: 0.11
Nodes (14): _client(), Generation, mask(), pseudonym(), redact(), shutdown(), start_generation(), test_mask_is_recursive() (+6 more)

### Community 43 - "Base"
Cohesion: 0.16
Nodes (7): Base, Concurrency, Guards, LeadFencing, Lifecycle, task(), Validation

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "sqlalchemy"
Cohesion: 0.11
Nodes (7): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade()

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "auth.py"
Cohesion: 0.10
Nodes (26): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+18 more)

### Community 49 - "StudioView.vue"
Cohesion: 0.08
Nodes (23): Order, areaName(), canOrder(), colorOf(), designs, error, isGuest, loading (+15 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "test_knowledge.py"
Cohesion: 0.12
Nodes (11): FakeConverter, _Item, _Section, content(), converter(), test_bad_uploads_are_rejected(), test_edit_preview_publish_restore_archive(), test_free_text_cannot_become_a_heading() (+3 more)

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "retention.py"
Cohesion: 0.10
Nodes (13): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage, _delete_owned(), erase(), EraseRefused (+5 more)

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
Cohesion: 0.13
Nodes (24): chat(), test_chats_are_admin_only(), test_detail_has_traces_and_orders_and_is_audited(), test_list_shows_cost_flags_and_the_customers_orders(), test_old_conversations_are_outside_the_period(), test_unknown_conversation_404(), FakeStorage, make_design() (+16 more)

### Community 59 - "Cancellation, returns and complaints"
Cohesion: 0.13
Nodes (14): Can I cancel my order?, Can I return personalized goods if I change my mind?, Can I use any logo?, Cancellation, returns and complaints, Care and customer support, FAQ and Customer Policies, How do I contact support?, How should I wash decorated clothing? (+6 more)

### Community 60 - "vue-i18n"
Cohesion: 0.10
Nodes (19): locales, { t, locale }, Locale, messages, isHome, route, { t }, year (+11 more)

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.11
Nodes (24): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+16 more)

### Community 65 - "get_settings"
Cohesion: 0.13
Nodes (22): embedder_loaded(), _esc(), Hit, _ms(), render_context(), Retrieval, retrieve(), get_client() (+14 more)

### Community 66 - "mockups.ts"
Cohesion: 0.17
Nodes (11): PrintArea, Rect, AREA_LAYOUT, areaRectOnPhoto(), areaSide(), Calibration, catalogImage(), Mockup (+3 more)

### Community 67 - "AdminChatView.vue"
Cohesion: 0.10
Nodes (16): ChatDetail, TurnTrace, DETAIL, json(), stub, SUMMARY, TRACE, chat (+8 more)

### Community 68 - "list_orders"
Cohesion: 0.13
Nodes (8): get_order(), list_orders(), my_order(), my_orders(), order_asset(), place_order(), update_order(), AdminOrderPatch

### Community 69 - "knowledge_convert.py"
Cohesion: 0.09
Nodes (21): ClaudeConverter, _clip(), Conversion, convert(), ConvertedDoc, Converter, ConvertError, extract_text() (+13 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "test_eval_fixtures.py"
Cohesion: 0.12
Nodes (14): check(), Verdict, test_check_all_and_sources(), test_check_guard_flags(), test_check_rules(), test_check_tools_and_proposals(), test_fixtures_are_well_formed(), test_judge_uses_structured_output() (+6 more)

### Community 73 - "volumes"
Cohesion: 0.25
Nodes (7): name, services, volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "vue-router"
Cohesion: 0.12
Nodes (14): json(), mountIt(), ORDER, PRODUCT, busy, email, error, mode (+6 more)

### Community 75 - "vue"
Cohesion: 0.05
Nodes (45): Me, Permission, Role, session, email, initial, open, root (+37 more)

### Community 76 - "api/knowledge.py"
Cohesion: 0.09
Nodes (22): archive(), _conflict(), create_document(), discard_draft(), _doc(), get_document(), import_file(), list_documents() (+14 more)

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

### Community 81 - "test_retention.py"
Cohesion: 0.25
Nodes (9): count(), FakeStorage, make_design(), test_customer_erase_needs_password_and_removes_account(), test_expired_guest_content_is_purged_with_files(), test_guest_can_erase_everything(), test_inactive_conversations_old_quotes_and_feedback(), test_live_guest_and_user_content_stay() (+1 more)

### Community 82 - "adminer"
Cohesion: 0.29
Nodes (7): depends_on, environment, image, ports, profiles, ADMINER_DEFAULT_SERVER, adminer

### Community 85 - "schemas/designs.py"
Cohesion: 0.12
Nodes (21): create(), delete(), get(), _invalid(), list_mine(), update(), owner_fields(), DesignCreate (+13 more)

### Community 86 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 87 - "StudioView.vue"
Cohesion: 0.04
Nodes (45): DiscountTier, OrderStatus, Product, COLORS, { t }, formatPrice(), useLocalized(), error (+37 more)

### Community 88 - "upload"
Cohesion: 0.20
Nodes (3): AssetOut, content(), upload()

### Community 89 - "M3 — RAG (Qdrant)"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M3 — RAG (Qdrant), Plan

### Community 90 - "post"
Cohesion: 0.30
Nodes (12): png_bytes(), post(), test_decompression_bomb_is_rejected(), test_filename_is_sanitized(), test_gif_is_rejected(), test_jpeg_is_reencoded_to_png(), test_metadata_and_trailing_payload_are_stripped(), test_renamed_non_image_is_rejected() (+4 more)

### Community 91 - "warmup.py"
Cohesion: 0.09
Nodes (10): KnowledgeState, run(), start(), lifespan(), completion_of(), _pct(), summary(), turn_cost_usd() (+2 more)

### Community 93 - "AdminUsersView.vue"
Cohesion: 0.08
Nodes (24): api(), ApiError, Options, AssignableRole, BADGE, busy, data, filter (+16 more)

### Community 95 - "deps.py"
Cohesion: 0.07
Nodes (12): current_principal(), optional_principal(), require(), FeedbackAck, FeedbackIn, submit(), normalize_phone(), AdminOrderDetail (+4 more)

### Community 96 - "test_health.py"
Cohesion: 0.27
Nodes (7): _fail(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked(), test_knowledge_start_up_degrades_but_stays_ready(), test_qdrant_outage_degrades_but_stays_ready(), test_ready_when_all_components_ok()

### Community 97 - "services/admin_chats.py"
Cohesion: 0.13
Nodes (16): ChatDetail, ChatList, ChatMessageOut, ChatSummary, ChatTotals, LinkedOrder, TurnTrace, _blocked() (+8 more)

### Community 98 - "Operations runbook"
Cohesion: 0.25
Nodes (7): Backups, Data retention and erasure, Deploy and rollback, Incident playbooks, Monitoring, Operations runbook, Release gates

### Community 99 - "sse.ts"
Cohesion: 0.27
Nodes (8): Msg, ChatEvent, EVENTS, parseBlock(), Proposal, Source, SSEParser, streamChat()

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
Nodes (14): parse_document(), flush(), parse_front_matter(), slugify(), split_front_matter(), _unique(), HashEmbedder, doc() (+6 more)

### Community 106 - "base.py"
Cohesion: 0.12
Nodes (14): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), LLM, _error() (+6 more)

### Community 107 - "Agent team"
Cohesion: 0.14
Nodes (13): Agent team, Dry run (validated 2026-12-08), Environment isolation, Events, Git isolation, Known limitations, Live activity (for the agent dashboard), Orchestration mechanism (+5 more)

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "milestones.md"
Cohesion: 0.10
Nodes (14): ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences, Context, ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions, ADR 0005 — prnter tools, agent loop and permissions (+6 more)

### Community 111 - "ADR 0011 — Knowledge base edited in the admin"
Cohesion: 0.40
Nodes (4): ADR 0011 — Knowledge base edited in the admin, Consequences, Context, Decisions

### Community 112 - "evals.py"
Cohesion: 0.08
Nodes (29): main(), run_config(), eval_guest(), main(), make_design(), _retrieval(), run_case(), run_suite() (+21 more)

### Community 113 - "Milestone checklist"
Cohesion: 0.08
Nodes (26): Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Checklist ✅, Checklist ✅, Follow-ups (not blocking) (+18 more)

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
Nodes (20): ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput, get_catalog() (+12 more)

### Community 120 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.33
Nodes (5): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

### Community 121 - "create_app"
Cohesion: 0.28
Nodes (5): create_app(), app(), make_client(), _make(), test_ready_against_real_services()

### Community 122 - "ProposalCard.spec.ts"
Cohesion: 0.28
Nodes (5): Design, design(), doc(), proposal, useOpenDesign

### Community 123 - "resize.ts"
Cohesion: 0.33
Nodes (7): panelSize, clampSize(), DEFAULT_SIZE, MIN_SIZE, parseSize(), Size, VP

### Community 124 - "teamctl.py"
Cohesion: 0.05
Nodes (63): append_transition(), finish_instance(), handle(), live_path(), load_live(), main(), now(), parse_ts() (+55 more)

### Community 126 - "QueryCache"
Cohesion: 0.38
Nodes (3): QueryCache, test_query_cache_reuses_vectors(), embed_query()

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

### Community 133 - "M4 — Tools + permissions"
Cohesion: 0.50
Nodes (4): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M4 — Tools + permissions

### Community 134 - "ADR 0001 — Stack and milestone order"
Cohesion: 0.33
Nodes (6): ADR 0001 — Stack and milestone order, Consequences, Context, Decisions, Milestone order (AI-first, replaces plan §7 ordering), Readiness policy

### Community 135 - "frontend-dev.md"
Cohesion: 0.40
Nodes (4): Before editing, Before reporting "ready for review", Report (final message), Work

### Community 136 - "ADR 0012 — Roles and permissions"
Cohesion: 0.40
Nodes (4): ADR 0012 — Roles and permissions, Consequences, Context, Decisions

### Community 137 - "setSize"
Cohesion: 0.40
Nodes (6): resetSize(), resizeByKey(), setSize(), startResize(), move(), up()

### Community 138 - "qa-engineer.md"
Cohesion: 0.50
Nodes (3): Report (final message), Review and test, Setup

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1192 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `test_mcp.py`, `services/chat.py`, `models/__init__.py`, `test_chat.py`, `test_agent.py`, `api/chat.py`, `health.py`, `ingest.py`, `config.py`, `observability.py`, `sqlalchemy`, `auth.py`, `test_knowledge.py`, `retention.py`, `services/pricing.py`, `knowledge_convert.py`, `upload`, `warmup.py`, `main.py`, `deps.py`, `base.py`, `evals.py`, `create_app`, `Settings`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 50 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 50 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_mcp.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06428571428571428 - nodes in this community are weakly interconnected._
- **Why does `Principal` connect `Principal` to `test_mcp.py`, `services/admin_chats.py`, `services/chat.py`, `server.py`, `base.py`, `services/knowledge.py`, `evals.py`, `auth.py`, `uuid`, `schemas/designs.py`, `retention.py`, `test_chat.py`, `services/catalog.py`, `test_agent.py`, `services/pricing.py`, `deps.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.053544494720965306 - nodes in this community are weakly interconnected._