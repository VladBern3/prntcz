# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 210 files · ~95,389 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 2, .ini 1)

## Summary
- 2209 nodes · 5064 edges · 135 communities (111 shown, 24 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 190 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `cf56f21d`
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
- list_orders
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
- test_auth.py
- test_designs.py
- router.ts
- api/chat.py
- ingest.py
- test_agent.py
- get_settings
- ChatWidget.vue
- test_rag.py
- shop.py
- test_guards.py
- sqlalchemy
- observability.py
- embeddings.py
- environment
- Toolset
- upload
- backend
- services/identity.py
- StudioView.vue
- postgres
- optional_principal
- M1 — Catalog, identity, designer, feedback
- retention.py
- healthcheck
- ADR 0001 — Stack and milestone order
- Orders and fulfilment
- prnter_v1.md
- test_orders.py
- Cancellation, returns and complaints
- vue
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- evals.py
- Principal
- ProposalCard.vue
- AdminChatView.vue
- test_retention.py
- vue-i18n
- prnter_v3.md
- prnter_v2.md
- test_health.py
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- vitest
- guards.py
- test_catalog.py
- prnter_v4.md
- _FakeStream
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- adminer
- schemas/designs.py
- ApiStatus.vue
- StudioView.vue
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- M3 — RAG (Qdrant)
- M5 — Prompt-injection defence + evals
- Retrieval
- build_mockups.py
- test_quotes.py
- api/chat.py
- request_id.py
- services/admin_chats.py
- Operations runbook
- AdminOrdersView.vue
- M6 — Caching
- LocalStorage
- M8 — Production hardening, part 1
- prnter_v6.md
- M9 — Orders + admin order desk
- mockups.ts
- milestones.md
- retrieval.py
- restore.sh
- ADR 0010 — Orders and the admin order desk
- backup.sh
- Milestone checklist
- test_eval_fixtures.py
- M10 — My Studio
- M11 — Visual design (Juice homepage)
- M2 — prnter chat + tracing
- services/assets.py
- M7 — MCP server
- M4 — Tools + permissions
- create_order
- geometry.ts
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors
- AdminLoginView.vue
- cli.py
- pathlib
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- run_agent
- LLM
- _DomainTool
- chat
- ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics
- ADR 0005 — prnter tools, agent loop and permissions
- M12 — Admin: prnter chat review

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 98 edges
2. `Principal` - 71 edges
3. `Completion` - 37 edges
4. `FakeLLM` - 32 edges
5. `run_turn()` - 31 edges
6. `ToolContext` - 28 edges
7. `Toolset` - 27 edges
8. `Base` - 26 edges
9. `run_agent()` - 25 edges
10. `vue` - 25 edges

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

## Communities (135 total, 24 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.06
Nodes (30): AssetOut, content(), upload(), Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult (+22 more)

### Community 1 - "conftest.py"
Cohesion: 0.18
Nodes (7): admin(), app(), guest(), migrated_db(), new_client(), upload(), _upload()

### Community 2 - "package.json"
Cohesion: 0.05
Nodes (51): dependencies, @fontsource/archivo@^5.3.1, @fontsource/arimo@^5.3.1, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1 (+43 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "services/chat.py"
Cohesion: 0.11
Nodes (18): load(), Prompt, _sse(), owner_fields(), ChatMessage, Conversation, add_user_message(), ConversationFullError (+10 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.20
Nodes (10): 7. Implementation milestones, M0 — Foundation, M1 — Catalog and identity, M2 — Visual merchandise designer, M3 — Quotes, checkout and fulfillment, M4 — AI assistant and Qdrant RAG, M5 — Agent tools and designer integration, M6 — MCP integration (+2 more)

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
Cohesion: 0.13
Nodes (12): Base, Asset, Design, DesignRevision, Feedback, OwnedMixin, Role, DeliveryMethod (+4 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.05
Nodes (39): AdminOrderDetail, AdminOrderSummary, ChatFlag, ChatList, ChatSort, ChatSummary, DeliveryMethod, DesignDocument (+31 more)

### Community 12 - "list_orders"
Cohesion: 0.15
Nodes (7): get_order(), list_orders(), my_order(), my_orders(), order_asset(), place_order(), update_order()

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/orders.py"
Cohesion: 0.10
Nodes (20): not_found(), DesignDocument, AdminOrderDetail, AdminOrderPatch, AdminOrderSummary, OrderOut, Pricing, ProductionPlacement (+12 more)

### Community 23 - "test_chat.py"
Cohesion: 0.10
Nodes (29): LLMError, _map_error(), _system_blocks(), Hit, _Boom, events(), new_conv(), send() (+21 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (20): get_product(), list_discount_tiers(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, DiscountTierOut (+12 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (27): Asset, applyDesign(), area, areaCode, areaPlacements, busy, canOrder, colorHex (+19 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.18
Nodes (14): container, drawGarment(), emit, fallbackRect(), images, loadImage(), props, render() (+6 more)

### Community 27 - "test_mcp.py"
Cohesion: 0.13
Nodes (13): main(), build_server(), IdentityError, principal_for(), call(), owner(), same_session(), test_discovery_lists_only_approved_tools_with_strict_schemas() (+5 more)

### Community 29 - "test_designs.py"
Cohesion: 0.14
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 30 - "router.ts"
Cohesion: 0.10
Nodes (26): adminBase(), adminHref(), isAdminHost(), shopHref(), mountAs(), bare, onAdminHost, route (+18 more)

### Community 31 - "api/chat.py"
Cohesion: 0.13
Nodes (10): ConversationOut, create_session(), get_messages(), get_toolset(), MessageIn, MessageOut, post_message(), _rate_limit() (+2 more)

### Community 32 - "ingest.py"
Cohesion: 0.11
Nodes (12): scan_document(), Chunk, _existing_or_empty(), main(), sync(), SyncReport, chunk_payload(), get_client() (+4 more)

### Community 33 - "test_agent.py"
Cohesion: 0.19
Nodes (21): FakeLLM, FakeStep, ask(), _Empty, events(), make_design(), test_design_change_is_proposed_not_applied(), test_design_tools_without_open_design() (+13 more)

### Community 34 - "get_settings"
Cohesion: 0.12
Nodes (11): get_embedder(), KnowledgeState, run(), start(), clear_session_cookie(), set_session_cookie(), get_settings(), Settings (+3 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.06
Nodes (44): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+36 more)

### Community 36 - "test_rag.py"
Cohesion: 0.14
Nodes (19): DocumentError, load_directory(), parse_document(), flush(), parse_front_matter(), slugify(), _unique(), HashEmbedder (+11 more)

### Community 38 - "shop.py"
Cohesion: 0.15
Nodes (20): ToolContext, ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput (+12 more)

### Community 40 - "test_guards.py"
Cohesion: 0.12
Nodes (16): check_output(), _decoded_b64(), OutputCheck, scan_input(), Verdict, chat(), test_base64_hidden_instructions(), test_canary_leak_is_blocked() (+8 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.14
Nodes (6): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.12
Nodes (15): Completion, estimate_cost_usd(), _client(), Generation, mask(), pseudonym(), redact(), shutdown() (+7 more)

### Community 43 - "embeddings.py"
Cohesion: 0.13
Nodes (8): Embedder, FastEmbedder, QueryCache, _cos(), evaluate(), main(), test_query_cache_reuses_vectors(), embed_query()

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "Toolset"
Cohesion: 0.16
Nodes (11): _last_user_text(), ToolCall, _error(), Tool, Toolset, fail(), test_role_filter_hides_and_denies(), test_tool_timeout_and_bounded_output() (+3 more)

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "services/identity.py"
Cohesion: 0.13
Nodes (13): hash_token(), new_session_token(), verify_password(), User, create_session(), EmailTakenError, _hand_over(), InvalidCredentialsError (+5 more)

### Community 49 - "StudioView.vue"
Cohesion: 0.12
Nodes (17): Order, areaName(), canOrder(), colorOf(), designs, error, isGuest, loading (+9 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "optional_principal"
Cohesion: 0.40
Nodes (3): admin_principal(), current_principal(), optional_principal()

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "retention.py"
Cohesion: 0.18
Nodes (9): AuditEvent, _delete_owned(), erase(), EraseRefused, _now(), purge(), _remove_files(), get_storage() (+1 more)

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
Cohesion: 0.13
Nodes (24): chat(), test_chats_are_admin_only(), test_detail_has_traces_and_orders_and_is_audited(), test_list_shows_cost_flags_and_the_customers_orders(), test_old_conversations_are_outside_the_period(), test_unknown_conversation_404(), FakeStorage, make_design() (+16 more)

### Community 59 - "Cancellation, returns and complaints"
Cohesion: 0.13
Nodes (14): Can I cancel my order?, Can I return personalized goods if I change my mind?, Can I use any logo?, Cancellation, returns and complaints, Care and customer support, FAQ and Customer Policies, How do I contact support?, How should I wash decorated clothing? (+6 more)

### Community 60 - "vue"
Cohesion: 0.07
Nodes (29): api(), ApiError, Options, Me, session, consentNeedsPhone, form, state (+21 more)

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.14
Nodes (20): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+12 more)

### Community 64 - "evals.py"
Cohesion: 0.14
Nodes (20): main(), run_config(), eval_guest(), main(), make_design(), _retrieval(), run_case(), run_suite() (+12 more)

### Community 65 - "Principal"
Cohesion: 0.18
Nodes (13): ensure_owner(), is_owner(), Principal, create_design(), delete_design(), get_design(), list_designs(), _out() (+5 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.14
Nodes (16): Design, apply(), label(), named(), openDesign, props, qty(), design() (+8 more)

### Community 67 - "AdminChatView.vue"
Cohesion: 0.10
Nodes (16): ChatDetail, TurnTrace, DETAIL, json(), stub, SUMMARY, TRACE, chat (+8 more)

### Community 68 - "test_retention.py"
Cohesion: 0.25
Nodes (9): count(), FakeStorage, make_design(), test_customer_erase_needs_password_and_removes_account(), test_expired_guest_content_is_purged_with_files(), test_guest_can_erase_everything(), test_inactive_conversations_old_quotes_and_feedback(), test_live_guest_and_user_content_stay() (+1 more)

### Community 69 - "vue-i18n"
Cohesion: 0.09
Nodes (16): ADMIN_HOST, email, initial, open, root, route, session, { t } (+8 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "test_health.py"
Cohesion: 0.09
Nodes (19): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), get_engine(), create_app() (+11 more)

### Community 73 - "volumes"
Cohesion: 0.25
Nodes (7): name, services, volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "vitest"
Cohesion: 0.06
Nodes (30): stub, i18n, messages, stub, router, json(), server(), signIn() (+22 more)

### Community 76 - "guards.py"
Cohesion: 0.14
Nodes (8): _amount(), _amounts_in(), canary(), _grounded_amounts(), leaks_prompt(), _norm(), _words(), normalize_phone()

### Community 77 - "test_catalog.py"
Cohesion: 0.15
Nodes (6): PrintArea, Product, Variant, DiscountTier, seed_catalog(), seed_discount_tiers()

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
Cohesion: 0.40
Nodes (4): ADR 0008 — MCP server: a thin adapter over the tool registry, Consequences, Context, Tests

### Community 82 - "adminer"
Cohesion: 0.29
Nodes (7): depends_on, environment, image, ports, profiles, ADMINER_DEFAULT_SERVER, adminer

### Community 85 - "schemas/designs.py"
Cohesion: 0.24
Nodes (10): create(), delete(), get(), _invalid(), list_mine(), update(), DesignCreate, DesignOut (+2 more)

### Community 86 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 87 - "StudioView.vue"
Cohesion: 0.06
Nodes (33): Product, formatPrice(), useLocalized(), areas, assetUrl(), busy, error, money() (+25 more)

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "M3 — RAG (Qdrant)"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M3 — RAG (Qdrant), Plan

### Community 90 - "M5 — Prompt-injection defence + evals"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M5 — Prompt-injection defence + evals, Plan

### Community 91 - "Retrieval"
Cohesion: 0.14
Nodes (10): render_context(), Retrieval, _close_when_idle(), get_retriever(), llm(), same_session(), _reset_limiter(), test_disconnect_mid_answer_stores_partial() (+2 more)

### Community 94 - "test_quotes.py"
Cohesion: 0.27
Nodes (12): quote(), test_discount_tiers(), test_foreign_design_link_is_404(), test_invalid_requests(), test_method_not_allowed(), test_price_fields_cannot_be_sent(), test_print_has_no_setup_fee_and_each_embroidered_area_has_one(), test_quantity_bounds() (+4 more)

### Community 97 - "services/admin_chats.py"
Cohesion: 0.06
Nodes (25): RateLimiter, get_ai_metrics(), get_chat(), list_chats(), ChatDetail, ChatList, ChatMessageOut, ChatSummary (+17 more)

### Community 98 - "Operations runbook"
Cohesion: 0.25
Nodes (7): Backups, Data retention and erasure, Deploy and rollback, Incident playbooks, Monitoring, Operations runbook, Release gates

### Community 99 - "AdminOrdersView.vue"
Cohesion: 0.14
Nodes (11): OrderStatus, COLORS, { t }, error, loading, orders, q, route (+3 more)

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

### Community 105 - "mockups.ts"
Cohesion: 0.17
Nodes (11): PrintArea, Rect, AREA_LAYOUT, areaRectOnPhoto(), areaSide(), Calibration, catalogImage(), Mockup (+3 more)

### Community 107 - "retrieval.py"
Cohesion: 0.20
Nodes (7): _ms(), customer_text(), embedder_loaded(), _esc(), _ms(), retrieve(), test_chat_does_not_wait_for_a_loading_model()

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "ADR 0010 — Orders and the admin order desk"
Cohesion: 0.40
Nodes (4): ADR 0010 — Orders and the admin order desk, Consequences, Context, Decisions

### Community 111 - "Milestone checklist"
Cohesion: 0.50
Nodes (4): Known limitations / open business decisions, M0 — Foundation ✅, Milestone checklist, Not planned now

### Community 112 - "test_eval_fixtures.py"
Cohesion: 0.22
Nodes (8): check(), judge(), ToolOutcome, test_check_all_and_sources(), test_check_guard_flags(), test_check_rules(), test_check_tools_and_proposals(), test_judge_uses_structured_output()

### Community 113 - "M10 — My Studio"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M10 — My Studio, Plan

### Community 114 - "M11 — Visual design (Juice homepage)"
Cohesion: 0.29
Nodes (7): Acceptance tests, Admin area (owner request), Checklist ✅, Follow-ups (not blocking), M11 — Visual design (Juice homepage), Plan, Round 2 (owner feedback)

### Community 115 - "M2 — prnter chat + tracing"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M2 — prnter chat + tracing, Plan

### Community 116 - "services/assets.py"
Cohesion: 0.21
Nodes (5): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage

### Community 117 - "M7 — MCP server"
Cohesion: 0.50
Nodes (4): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M7 — MCP server

### Community 118 - "M4 — Tools + permissions"
Cohesion: 0.50
Nodes (4): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M4 — Tools + permissions

### Community 119 - "create_order"
Cohesion: 0.17
Nodes (5): OrderIn, DesignValidationError, create_order(), OrderError, request_from_design()

### Community 120 - "geometry.ts"
Cohesion: 0.27
Nodes (7): Placement, fromStage(), initialPlacement(), NodeGeom, placementFits(), toStage(), invalid

### Community 121 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.33
Nodes (5): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

### Community 122 - "AdminLoginView.vue"
Cohesion: 0.20
Nodes (10): busy, email, error, password, route, router, safeNext(), session (+2 more)

### Community 123 - "cli.py"
Cohesion: 0.29
Nodes (4): main(), hash_password(), get_session(), _session_factory()

### Community 125 - "PRNT.CZ — Product and Engineering Development Plan"
Cohesion: 0.22
Nodes (9): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 8. Definition of done and documentation, 9. First Claude Code task, Assumptions requiring owner approval (+1 more)

### Community 126 - "6. AI agent design"
Cohesion: 0.22
Nodes (9): 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP, 6.4 Agent execution and conversational UI, 6.5 Permissions and security, 6.6 Cache, 6.7 Traces and observability, 6.8 AI evaluations (+1 more)

### Community 127 - "run_agent"
Cohesion: 0.29
Nodes (5): _add(), AgentEvent, _release(), run_agent(), Consequences

### Community 128 - "LLM"
Cohesion: 0.33
Nodes (5): LLM, _default_llm(), get_llm(), start_observation(), Decisions

### Community 130 - "chat"
Cohesion: 0.29
Nodes (3): chat(), _reset_limiter(), same_session()

### Community 132 - "ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics"
Cohesion: 0.40
Nodes (4): ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics, Consequences, Context, Decisions

### Community 133 - "ADR 0005 — prnter tools, agent loop and permissions"
Cohesion: 0.50
Nodes (3): ADR 0005 — prnter tools, agent loop and permissions, Consequences, Context

### Community 134 - "M12 — Admin: prnter chat review"
Cohesion: 0.50
Nodes (4): Acceptance tests, Follow-ups (not blocking), M12 — Admin: prnter chat review, Plan

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 967 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `LLM`, `services/chat.py`, `models/__init__.py`, `test_chat.py`, `test_mcp.py`, `api/chat.py`, `ingest.py`, `test_agent.py`, `test_rag.py`, `sqlalchemy`, `observability.py`, `embeddings.py`, `Toolset`, `services/identity.py`, `optional_principal`, `retention.py`, `services/pricing.py`, `evals.py`, `test_health.py`, `guards.py`, `api/chat.py`, `services/admin_chats.py`, `retrieval.py`, `test_eval_fixtures.py`, `services/assets.py`, `run_agent`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `Principal` (e.g. with `ToolContext` and `Toolset`) actually correct?**
  _`Principal` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06363636363636363 - nodes in this community are weakly interconnected._
- **Why does `Principal` connect `Principal` to `auth.py`, `services/chat.py`, `models/__init__.py`, `services/orders.py`, `test_chat.py`, `services/catalog.py`, `test_mcp.py`, `test_agent.py`, `shop.py`, `Toolset`, `services/identity.py`, `optional_principal`, `retention.py`, `services/pricing.py`, `evals.py`, `Retrieval`, `api/chat.py`, `services/admin_chats.py`, `services/assets.py`, `create_order`, `cli.py`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.05101327742837177 - nodes in this community are weakly interconnected._