# Graph Report - prntcz  (2026-12-08)

## Corpus Check
- 239 files · ~119,106 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 2, .ini 1)

## Summary
- 2710 nodes · 6301 edges · 140 communities (116 shown, 24 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 245 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4ea08cfa`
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
- test_roles.py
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
- ingest.py
- AdminKnowledgeView.vue
- health.py
- ChatWidget.vue
- test_rag.py
- AdminKnowledgeDocView.vue
- main.py
- test_guards.py
- services/users.py
- observability.py
- evaluate.py
- environment
- run_agent
- upload
- backend
- auth.py
- StudioView.vue
- postgres
- test_knowledge.py
- M1 — Catalog, identity, designer, feedback
- retention.py
- healthcheck
- list_orders
- Orders and fulfilment
- prnter_v1.md
- test_orders.py
- Cancellation, returns and complaints
- vue
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- start_scheduler
- Principal
- ingest.py
- AdminChatView.vue
- test_retention.py
- knowledge_convert.py
- prnter_v3.md
- prnter_v2.md
- test_health.py
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- vitest
- api/knowledge.py
- schemas/knowledge.py
- prnter_v4.md
- _FakeStream
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- adminer
- schemas/designs.py
- vue
- StudioView.vue
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- M3 — RAG (Qdrant)
- post
- get_settings
- AdminUsersView.vue
- test_quotes.py
- upload
- request_id.py
- services/admin_chats.py
- Operations runbook
- submit
- M6 — Caching
- LocalStorage
- M8 — Production hardening, part 1
- prnter_v6.md
- M9 — Orders + admin order desk
- documents.py
- ToolContext
- Agent team
- restore.sh
- milestones.md
- backup.sh
- ADR 0011 — Knowledge base edited in the admin
- test_eval_fixtures.py
- M10 — My Studio
- M11 — Visual design (Juice homepage)
- M2 — prnter chat + tracing
- AdminLoginView.vue
- M7 — MCP server
- calculate_quote
- knowledge_import_v1.md
- EraseRefused
- cli.py
- ok
- create_app
- teamctl.py
- test_admin_chats.py
- Milestone checklist
- QueryCache
- import_file
- _DomainTool
- team-lead.md
- backend-dev.md
- build_mockups.py
- _session_factory
- M12 — Admin: prnter chat review
- frontend-dev.md
- ADR 0012 — Roles and permissions
- M5 — Prompt-injection defence + evals
- qa-engineer.md
- M13 — Knowledge base in the admin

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
- `Plan` --references--> `get_catalog()`  [INFERRED]
  docs/milestones.md → backend/app/ai/tools/shop.py
- `Consequences` --references--> `evaluate()`  [INFERRED]
  docs/adr/0004-rag-knowledge-base.md → backend/app/ai/rag/evaluate.py
- `Follow-ups (not blocking)` --references--> `evaluate()`  [INFERRED]
  docs/milestones.md → backend/app/ai/rag/evaluate.py

## Import Cycles
- None detected.

## Communities (140 total, 24 thin omitted)

### Community 0 - "test_mcp.py"
Cohesion: 0.12
Nodes (13): main(), build_server(), IdentityError, principal_for(), call(), owner(), same_session(), test_discovery_lists_only_approved_tools_with_strict_schemas() (+5 more)

### Community 1 - "conftest.py"
Cohesion: 0.18
Nodes (8): get_engine(), admin(), app(), db(), guest(), migrated_db(), new_client(), upload()

### Community 2 - "package.json"
Cohesion: 0.05
Nodes (51): dependencies, @fontsource/archivo@^5.3.1, @fontsource/arimo@^5.3.1, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1 (+43 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "services/chat.py"
Cohesion: 0.09
Nodes (25): main(), run_config(), as_messages(), customer_text(), _last_user_text(), LLM, ToolCall, Turn (+17 more)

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
Cohesion: 0.04
Nodes (29): Base, PrintArea, Product, Variant, Asset, Design, DesignRevision, Feedback (+21 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.05
Nodes (42): AdminOrderDetail, AdminOrderSummary, ChatFlag, ChatList, ChatSort, ChatSummary, DeliveryMethod, FieldError (+34 more)

### Community 12 - "services/knowledge.py"
Cohesion: 0.15
Nodes (26): KnowledgeDocument, IndexReport, KnowledgeSummary, _actor_email(), archive(), _audit(), bump(), _chunks() (+18 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 19 - "test_roles.py"
Cohesion: 0.15
Nodes (3): test_customers_and_guests_have_no_admin_access(), test_permission_matrix_is_monotonic(), test_worker_handles_orders_but_nothing_else()

### Community 22 - "services/orders.py"
Cohesion: 0.08
Nodes (23): place_order(), not_found(), normalize_phone(), AdminOrderDetail, AdminOrderPatch, AdminOrderSummary, OrderIn, OrderOut (+15 more)

### Community 23 - "test_chat.py"
Cohesion: 0.08
Nodes (34): LLMError, _map_error(), _system_blocks(), _Boom, _delta(), events(), llm(), same_session() (+26 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (20): get_product(), list_discount_tiers(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, DiscountTierOut (+12 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.05
Nodes (33): Asset, Design, design(), doc(), proposal, initialPlacement(), useOpenDesign, applyDesign() (+25 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (31): Placement, PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage() (+23 more)

### Community 27 - "test_agent.py"
Cohesion: 0.12
Nodes (26): FakeLLM, FakeStep, ask(), chat(), _Empty, events(), make_design(), principal_of() (+18 more)

### Community 29 - "test_designs.py"
Cohesion: 0.14
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 30 - "vue-i18n"
Cohesion: 0.06
Nodes (38): ADMIN_HOST, adminBase(), adminHref(), isAdminHost(), shopHref(), Permission, email, initial (+30 more)

### Community 31 - "api/chat.py"
Cohesion: 0.08
Nodes (16): _close_when_idle(), ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_retriever(), get_toolset() (+8 more)

### Community 32 - "ingest.py"
Cohesion: 0.13
Nodes (7): Chunk, chunk_payload(), get_client(), KnowledgeStore, point_id(), store(), store()

### Community 33 - "AdminKnowledgeView.vue"
Cohesion: 0.06
Nodes (28): ImportResult, IndexReport, KnowledgeDetail, KnowledgeSummary, DETAIL, json(), PREVIEW, stub (+20 more)

### Community 34 - "health.py"
Cohesion: 0.20
Nodes (7): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), test_knowledge_check_follows_the_warm_up_state()

### Community 35 - "ChatWidget.vue"
Cohesion: 0.06
Nodes (44): DesignDocument, busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log (+36 more)

### Community 36 - "test_rag.py"
Cohesion: 0.21
Nodes (14): parse_document(), HashEmbedder, _existing_or_empty(), sync(), doc(), test_chat_does_not_wait_for_a_loading_model(), test_content_hash_changes_with_text(), test_model_change_rebuilds_collection() (+6 more)

### Community 37 - "AdminKnowledgeDocView.vue"
Cohesion: 0.10
Nodes (25): archive(), busy, CHANGE_CLASS, content, dirty, discard(), doc, error (+17 more)

### Community 38 - "main.py"
Cohesion: 0.08
Nodes (7): current_principal(), optional_principal(), require(), change_role(), list_users(), RoleChange, UserList

### Community 40 - "test_guards.py"
Cohesion: 0.09
Nodes (23): _amount(), _amounts_in(), canary(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm() (+15 more)

### Community 41 - "services/users.py"
Cohesion: 0.17
Nodes (13): assignable(), has(), Permission, permissions(), User, UserOut, _can_manage(), change_role() (+5 more)

### Community 42 - "observability.py"
Cohesion: 0.09
Nodes (17): Completion, estimate_cost_usd(), _client(), Generation, mask(), pseudonym(), redact(), shutdown() (+9 more)

### Community 43 - "evaluate.py"
Cohesion: 0.20
Nodes (5): Embedder, FastEmbedder, _cos(), evaluate(), main()

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "run_agent"
Cohesion: 0.29
Nodes (6): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent()

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "auth.py"
Cohesion: 0.08
Nodes (29): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+21 more)

### Community 49 - "StudioView.vue"
Cohesion: 0.12
Nodes (17): Order, areaName(), canOrder(), colorOf(), designs, error, isGuest, loading (+9 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "test_knowledge.py"
Cohesion: 0.13
Nodes (10): import_directory(), content(), test_bad_uploads_are_rejected(), test_claude_failure_is_a_502(), test_edit_preview_publish_restore_archive(), test_free_text_cannot_become_a_heading(), test_import_directory_is_idempotent(), test_knowledge_markdown_is_imported_without_claude_as_a_new_version() (+2 more)

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "retention.py"
Cohesion: 0.21
Nodes (7): _delete_owned(), erase(), _now(), purge(), _remove_files(), get_storage(), Storage

### Community 54 - "healthcheck"
Cohesion: 0.27
Nodes (10): interval, retries, test, timeout, healthcheck, healthcheck, image, ports (+2 more)

### Community 55 - "list_orders"
Cohesion: 0.14
Nodes (6): get_order(), list_orders(), my_order(), my_orders(), order_asset(), update_order()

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
Cohesion: 0.08
Nodes (29): api(), ApiError, Options, apply(), label(), named(), openDesign, props (+21 more)

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.13
Nodes (21): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+13 more)

### Community 64 - "start_scheduler"
Cohesion: 0.40
Nodes (3): lifespan(), start_scheduler(), loop()

### Community 65 - "Principal"
Cohesion: 0.09
Nodes (19): ensure_owner(), is_owner(), owner_fields(), Principal, AssetRejectedError, clean_filename(), create_asset(), sanitize_image() (+11 more)

### Community 66 - "ingest.py"
Cohesion: 0.14
Nodes (10): main(), SyncReport, get_store(), KnowledgeState, run(), start(), sync_from_db(), published_chunks() (+2 more)

### Community 67 - "AdminChatView.vue"
Cohesion: 0.10
Nodes (16): ChatDetail, TurnTrace, DETAIL, json(), stub, SUMMARY, TRACE, chat (+8 more)

### Community 68 - "test_retention.py"
Cohesion: 0.25
Nodes (9): count(), FakeStorage, make_design(), test_customer_erase_needs_password_and_removes_account(), test_expired_guest_content_is_purged_with_files(), test_guest_can_erase_everything(), test_inactive_conversations_old_quotes_and_feedback(), test_live_guest_and_user_content_stay() (+1 more)

### Community 69 - "knowledge_convert.py"
Cohesion: 0.10
Nodes (15): ClaudeConverter, _clip(), Conversion, convert(), ConvertedDoc, Converter, ConvertError, extract_text() (+7 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "test_health.py"
Cohesion: 0.27
Nodes (7): _fail(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked(), test_knowledge_start_up_degrades_but_stays_ready(), test_qdrant_outage_degrades_but_stays_ready(), test_ready_when_all_components_ok()

### Community 73 - "volumes"
Cohesion: 0.25
Nodes (7): name, services, volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "vitest"
Cohesion: 0.06
Nodes (46): Me, Role, session, mountAs(), stub, i18n, messages, mountAt() (+38 more)

### Community 76 - "api/knowledge.py"
Cohesion: 0.17
Nodes (12): archive(), _conflict(), create_document(), discard_draft(), _doc(), get_document(), list_documents(), preview() (+4 more)

### Community 77 - "schemas/knowledge.py"
Cohesion: 0.16
Nodes (15): ChunkChange, ImportResult, KnowledgeDetail, KnowledgeItem, KnowledgeMeta, KnowledgePreview, KnowledgeSection, NewDocument (+7 more)

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 81 - "ADR 0008 — MCP server: a thin adapter over the tool registry"
Cohesion: 0.33
Nodes (5): ADR 0008 — MCP server: a thin adapter over the tool registry, Consequences, Context, Decisions, Tests

### Community 82 - "adminer"
Cohesion: 0.29
Nodes (7): depends_on, environment, image, ports, profiles, ADMINER_DEFAULT_SERVER, adminer

### Community 85 - "schemas/designs.py"
Cohesion: 0.13
Nodes (14): ToolError, _current_design(), create(), delete(), get(), _invalid(), list_mine(), update() (+6 more)

### Community 86 - "vue"
Cohesion: 0.10
Nodes (18): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t } (+10 more)

### Community 87 - "StudioView.vue"
Cohesion: 0.04
Nodes (45): DiscountTier, OrderStatus, Product, COLORS, { t }, formatPrice(), useLocalized(), error (+37 more)

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "M3 — RAG (Qdrant)"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M3 — RAG (Qdrant), Plan

### Community 90 - "post"
Cohesion: 0.27
Nodes (13): png_bytes(), _upload(), post(), test_decompression_bomb_is_rejected(), test_filename_is_sanitized(), test_gif_is_rejected(), test_jpeg_is_reencoded_to_png(), test_metadata_and_trailing_payload_are_stripped() (+5 more)

### Community 91 - "get_settings"
Cohesion: 0.07
Nodes (15): _retrieval(), embedder_loaded(), get_embedder(), _esc(), Hit, _ms(), render_context(), Retrieval (+7 more)

### Community 93 - "AdminUsersView.vue"
Cohesion: 0.12
Nodes (16): AssignableRole, BADGE, busy, data, filter, loadError, notice, pending (+8 more)

### Community 94 - "test_quotes.py"
Cohesion: 0.27
Nodes (12): quote(), test_discount_tiers(), test_foreign_design_link_is_404(), test_invalid_requests(), test_method_not_allowed(), test_price_fields_cannot_be_sent(), test_print_has_no_setup_fee_and_each_embroidered_area_has_one(), test_quantity_bounds() (+4 more)

### Community 95 - "upload"
Cohesion: 0.20
Nodes (3): AssetOut, content(), upload()

### Community 97 - "services/admin_chats.py"
Cohesion: 0.06
Nodes (23): get_ai_metrics(), get_chat(), list_chats(), ChatDetail, ChatList, ChatMessageOut, ChatSummary, ChatTotals (+15 more)

### Community 98 - "Operations runbook"
Cohesion: 0.25
Nodes (7): Backups, Data retention and erasure, Deploy and rollback, Incident playbooks, Monitoring, Operations runbook, Release gates

### Community 99 - "submit"
Cohesion: 0.22
Nodes (3): FeedbackAck, FeedbackIn, submit()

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

### Community 105 - "documents.py"
Cohesion: 0.20
Nodes (8): DocumentError, load_directory(), flush(), parse_front_matter(), slugify(), split_front_matter(), _unique(), test_owner_knowledge_base_parses()

### Community 106 - "ToolContext"
Cohesion: 0.20
Nodes (12): _error(), Tool, ToolContext, ToolResult, Toolset, fail(), test_role_filter_hides_and_denies(), test_step_usage_is_recorded_per_model_call() (+4 more)

### Community 107 - "Agent team"
Cohesion: 0.15
Nodes (12): Agent team, Dry run (validated 2026-12-08), Environment isolation, Events, Git isolation, Known limitations, Orchestration mechanism, Quality gates (+4 more)

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "milestones.md"
Cohesion: 0.09
Nodes (17): ADR 0001 — Stack and milestone order, Consequences, Context, Decisions, Milestone order (AI-first, replaces plan §7 ordering), Readiness policy, ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences (+9 more)

### Community 111 - "ADR 0011 — Knowledge base edited in the admin"
Cohesion: 0.25
Nodes (6): scan_document(), test_owner_documents_pass_the_injection_scan(), ADR 0011 — Knowledge base edited in the admin, Consequences, Context, Decisions

### Community 112 - "test_eval_fixtures.py"
Cohesion: 0.10
Nodes (18): check(), eval_guest(), main(), make_design(), run_case(), run_suite(), judge(), Verdict (+10 more)

### Community 113 - "M10 — My Studio"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M10 — My Studio, Plan

### Community 114 - "M11 — Visual design (Juice homepage)"
Cohesion: 0.29
Nodes (7): Acceptance tests, Admin area (owner request), Checklist ✅, Follow-ups (not blocking), M11 — Visual design (Juice homepage), Plan, Round 2 (owner feedback)

### Community 115 - "M2 — prnter chat + tracing"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M2 — prnter chat + tracing, Plan

### Community 116 - "AdminLoginView.vue"
Cohesion: 0.20
Nodes (10): busy, email, error, password, route, router, safeNext(), session (+2 more)

### Community 117 - "M7 — MCP server"
Cohesion: 0.50
Nodes (4): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M7 — MCP server

### Community 118 - "calculate_quote"
Cohesion: 0.08
Nodes (28): calculate_quote(), check_stock(), _czk(), DesignChangeInput, get_catalog(), get_current_design(), _move(), NoInput (+20 more)

### Community 121 - "cli.py"
Cohesion: 0.36
Nodes (3): main(), is_staff(), test_cli_set_role()

### Community 123 - "create_app"
Cohesion: 0.32
Nodes (4): create_app(), make_client(), _make(), test_ready_against_real_services()

### Community 124 - "teamctl.py"
Cohesion: 0.05
Nodes (56): append_event(), ask(), atomic_write(), check_text(), cmd_add(), cmd_claim_lead(), cmd_event(), cmd_events() (+48 more)

### Community 125 - "test_admin_chats.py"
Cohesion: 0.39
Nodes (6): chat(), test_chats_are_admin_only(), test_detail_has_traces_and_orders_and_is_audited(), test_list_shows_cost_flags_and_the_customers_orders(), test_old_conversations_are_outside_the_period(), test_unknown_conversation_404()

### Community 126 - "Milestone checklist"
Cohesion: 0.25
Nodes (8): Acceptance tests, Follow-ups (not blocking), Known limitations / open business decisions, M0 — Foundation ✅, M14 — Roles and permissions, Milestone checklist, Not planned now, Plan

### Community 127 - "QueryCache"
Cohesion: 0.38
Nodes (3): QueryCache, test_query_cache_reuses_vectors(), embed_query()

### Community 130 - "team-lead.md"
Cohesion: 0.29
Nodes (6): Never, Planning, Reporting to the owner, Review, QA, integration, Running tasks, Start of every session (also after an interruption)

### Community 131 - "backend-dev.md"
Cohesion: 0.33
Nodes (5): Before editing, Before reporting "ready for review", Database and tests (isolation), Report (final message), Work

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

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1184 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `test_mcp.py`, `conftest.py`, `services/chat.py`, `models/__init__.py`, `test_chat.py`, `test_agent.py`, `api/chat.py`, `ingest.py`, `health.py`, `test_rag.py`, `main.py`, `test_guards.py`, `observability.py`, `evaluate.py`, `run_agent`, `auth.py`, `test_knowledge.py`, `retention.py`, `services/pricing.py`, `start_scheduler`, `Principal`, `ingest.py`, `knowledge_convert.py`, `upload`, `services/admin_chats.py`, `ToolContext`, `test_eval_fixtures.py`, `create_app`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 50 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 50 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_mcp.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12183908045977011 - nodes in this community are weakly interconnected._
- **Why does `Principal` connect `Principal` to `test_mcp.py`, `services/admin_chats.py`, `services/chat.py`, `main.py`, `services/users.py`, `ToolContext`, `services/knowledge.py`, `test_eval_fixtures.py`, `auth.py`, `retention.py`, `services/orders.py`, `test_chat.py`, `services/catalog.py`, `cli.py`, `test_agent.py`, `services/pricing.py`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.05101327742837177 - nodes in this community are weakly interconnected._