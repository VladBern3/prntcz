# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 222 files · ~105,530 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 2, .ini 1)

## Summary
- 2450 nodes · 5797 edges · 127 communities (106 shown, 21 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 247 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2056bc9a`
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
- services/knowledge.py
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
- test_agent.py
- test_designs.py
- vue-i18n
- api/chat.py
- ingest.py
- AdminKnowledgeView.vue
- main.py
- ChatWidget.vue
- test_rag.py
- AdminKnowledgeDocView.vue
- evals.py
- test_guards.py
- sqlalchemy
- observability.py
- embeddings.py
- environment
- run_agent
- upload
- backend
- services/identity.py
- StudioView.vue
- postgres
- test_knowledge.py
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
- ApiStatus.vue
- StudioView.vue
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- Milestone checklist
- post
- Retrieval
- services/catalog.py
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
- import_directory
- ratelimit.py
- LLMError
- restore.sh
- milestones.md
- backup.sh
- ADR 0011 — Knowledge base edited in the admin
- test_eval_fixtures.py
- M10 — My Studio
- M11 — Visual design (Juice homepage)
- M2 — prnter chat + tracing
- services/assets.py
- M7 — MCP server
- calculate_quote
- knowledge_import_v1.md
- EraseRefused
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors
- ok
- pathlib
- LLM
- M12 — Admin: prnter chat review

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 102 edges
2. `Principal` - 80 edges
3. `Completion` - 42 edges
4. `run_turn()` - 31 edges
5. `FakeLLM` - 30 edges
6. `post()` - 30 edges
7. `Base` - 29 edges
8. `ToolContext` - 28 edges
9. `Toolset` - 27 edges
10. `vue` - 27 edges

## Surprising Connections (you probably didn't know these)
- `Decisions` --references--> `scan_document()`  [INFERRED]
  docs/adr/0011-knowledge-base-in-admin.md → backend/app/ai/guards.py
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `Plan` --references--> `get_catalog()`  [INFERRED]
  docs/milestones.md → backend/app/ai/tools/shop.py
- `Follow-ups (not blocking)` --references--> `evaluate()`  [INFERRED]
  docs/milestones.md → backend/app/ai/rag/evaluate.py
- `Measurement (`python -m app.ai.cachebench`, 2026-12-07)` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0007-caching.md → backend/app/ai/tools/shop.py

## Import Cycles
- None detected.

## Communities (127 total, 21 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.23
Nodes (13): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+5 more)

### Community 1 - "conftest.py"
Cohesion: 0.14
Nodes (8): get_session(), _session_factory(), admin(), guest(), migrated_db(), new_client(), upload(), _upload()

### Community 2 - "package.json"
Cohesion: 0.05
Nodes (49): dependencies, @fontsource/archivo@^5.3.1, @fontsource/arimo@^5.3.1, konva@^10.13.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, devDependencies (+41 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "services/chat.py"
Cohesion: 0.15
Nodes (14): get_messages(), ChatMessage, Conversation, add_user_message(), ConversationFullError, ConversationOutdatedError, create_conversation(), get_conversation() (+6 more)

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
Cohesion: 0.07
Nodes (20): Base, PrintArea, Product, Variant, Asset, Design, Feedback, OwnedMixin (+12 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "types.ts"
Cohesion: 0.05
Nodes (42): AdminOrderDetail, AdminOrderSummary, Asset, ChatSummary, DeliveryMethod, FieldError, KnowledgeContent, KnowledgeItem (+34 more)

### Community 12 - "services/knowledge.py"
Cohesion: 0.11
Nodes (32): DocumentError, KnowledgeDocument, ChunkChange, IndexReport, KnowledgeSummary, _actor_email(), archive(), _audit() (+24 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/orders.py"
Cohesion: 0.07
Nodes (28): get_order(), list_orders(), my_order(), my_orders(), order_asset(), place_order(), update_order(), not_found() (+20 more)

### Community 23 - "test_chat.py"
Cohesion: 0.15
Nodes (23): _system_blocks(), Hit, _Boom, events(), new_conv(), send(), set_llm(), test_assistant_meta_recorded() (+15 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.25
Nodes (11): get_product(), list_discount_tiers(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, DiscountTierOut (+3 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (27): initialPlacement(), applyDesign(), area, areaCode, areaPlacements, busy, canOrder, colorHex (+19 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (31): Placement, PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage() (+23 more)

### Community 27 - "test_agent.py"
Cohesion: 0.05
Nodes (50): FakeLLM, FakeStep, ToolCall, Tool, ToolResult, Toolset, NoInput, main() (+42 more)

### Community 29 - "test_designs.py"
Cohesion: 0.14
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 30 - "vue-i18n"
Cohesion: 0.05
Nodes (42): ADMIN_HOST, adminBase(), adminHref(), isAdminHost(), shopHref(), email, initial, open (+34 more)

### Community 31 - "api/chat.py"
Cohesion: 0.09
Nodes (13): _close_when_idle(), ConversationOut, create_session(), get_retriever(), get_toolset(), MessageIn, MessageOut, post_message() (+5 more)

### Community 32 - "ingest.py"
Cohesion: 0.11
Nodes (10): Chunk, chunk_payload(), get_client(), get_store(), KnowledgeStore, point_id(), get_settings(), Settings (+2 more)

### Community 33 - "AdminKnowledgeView.vue"
Cohesion: 0.06
Nodes (27): ImportResult, KnowledgeDetail, KnowledgeSummary, DETAIL, json(), PREVIEW, stub, SUMMARY (+19 more)

### Community 34 - "main.py"
Cohesion: 0.07
Nodes (16): main(), KnowledgeState, run(), start(), sync_from_db(), check_database(), check_knowledge(), check_qdrant() (+8 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.08
Nodes (37): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+29 more)

### Community 36 - "test_rag.py"
Cohesion: 0.13
Nodes (20): load_directory(), parse_document(), flush(), slugify(), _unique(), HashEmbedder, _existing_or_empty(), sync() (+12 more)

### Community 37 - "AdminKnowledgeDocView.vue"
Cohesion: 0.09
Nodes (27): IndexReport, KnowledgeSection, archive(), busy, CHANGE_CLASS, content, dirty, discard() (+19 more)

### Community 38 - "evals.py"
Cohesion: 0.08
Nodes (11): make_design(), ToolContext, ToolError, DesignChangeInput, _move(), PlacementChange, propose_design_change(), QuoteInput (+3 more)

### Community 40 - "test_guards.py"
Cohesion: 0.09
Nodes (23): _amount(), _amounts_in(), canary(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm() (+15 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.12
Nodes (7): downgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.08
Nodes (20): Completion, customer_text(), estimate_cost_usd(), _last_user_text(), _client(), Generation, mask(), pseudonym() (+12 more)

### Community 43 - "embeddings.py"
Cohesion: 0.09
Nodes (14): Embedder, embedder_loaded(), FastEmbedder, get_embedder(), QueryCache, _cos(), evaluate(), main() (+6 more)

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "run_agent"
Cohesion: 0.21
Nodes (9): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), _error(), ToolOutcome (+1 more)

### Community 46 - "upload"
Cohesion: 0.14
Nodes (4): logo(), shirt(), calibrate(), main()

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "services/identity.py"
Cohesion: 0.16
Nodes (15): hash_password(), hash_token(), new_session_token(), verify_password(), User, create_session(), EmailTakenError, _hand_over() (+7 more)

### Community 49 - "StudioView.vue"
Cohesion: 0.12
Nodes (17): Order, areaName(), canOrder(), colorOf(), designs, error, isGuest, loading (+9 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "test_knowledge.py"
Cohesion: 0.12
Nodes (11): ClaudeConverter, ConvertedDoc, FakeConverter, get_converter(), _Item, _Section, content(), converter() (+3 more)

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "retention.py"
Cohesion: 0.19
Nodes (8): main(), _delete_owned(), erase(), _now(), purge(), _remove_files(), get_storage(), Storage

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
Nodes (26): api(), ApiError, Options, consentNeedsPhone, form, state, submit(), { t } (+18 more)

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.11
Nodes (25): check_stock(), create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut (+17 more)

### Community 64 - "evals.py"
Cohesion: 0.13
Nodes (19): main(), run_config(), eval_guest(), _retrieval(), run_case(), AnthropicLLM, as_messages(), Turn (+11 more)

### Community 65 - "Principal"
Cohesion: 0.14
Nodes (17): admin_principal(), current_principal(), optional_principal(), ensure_owner(), is_owner(), owner_fields(), Principal, DesignRevision (+9 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.10
Nodes (24): Design, DesignDocument, apply(), label(), named(), openDesign, props, qty() (+16 more)

### Community 67 - "AdminChatView.vue"
Cohesion: 0.06
Nodes (29): ChatDetail, ChatFlag, ChatList, ChatSort, TurnTrace, DETAIL, json(), stub (+21 more)

### Community 68 - "test_retention.py"
Cohesion: 0.25
Nodes (8): count(), FakeStorage, make_design(), test_customer_erase_needs_password_and_removes_account(), test_expired_guest_content_is_purged_with_files(), test_guest_can_erase_everything(), test_live_guest_and_user_content_stay(), test_operator_can_erase_a_customer()

### Community 69 - "knowledge_convert.py"
Cohesion: 0.13
Nodes (13): _clip(), Conversion, convert(), Converter, ConvertError, extract_text(), _looks_like_knowledge(), KnowledgeContent (+5 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "test_health.py"
Cohesion: 0.15
Nodes (12): create_app(), app(), _fail(), make_client(), _make(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked() (+4 more)

### Community 73 - "volumes"
Cohesion: 0.25
Nodes (7): name, services, volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "vitest"
Cohesion: 0.05
Nodes (42): pinia@^4.1.0, @vue/test-utils@^2.6.0, session, mountAs(), stub, i18n, messages, mountAt() (+34 more)

### Community 76 - "api/knowledge.py"
Cohesion: 0.20
Nodes (15): archive(), _conflict(), create_document(), discard_draft(), _doc(), get_document(), list_documents(), preview() (+7 more)

### Community 77 - "schemas/knowledge.py"
Cohesion: 0.15
Nodes (7): import_file(), ImportResult, KnowledgeMeta, KnowledgePreview, PublishResult, RevisionOut, detail()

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

### Community 85 - "schemas/designs.py"
Cohesion: 0.28
Nodes (9): create(), delete(), get(), _invalid(), list_mine(), update(), DesignCreate, DesignOut (+1 more)

### Community 86 - "ApiStatus.vue"
Cohesion: 0.22
Nodes (9): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t } (+1 more)

### Community 87 - "StudioView.vue"
Cohesion: 0.06
Nodes (34): DiscountTier, Product, formatPrice(), useLocalized(), areas, assetUrl(), busy, error (+26 more)

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "Milestone checklist"
Cohesion: 0.11
Nodes (18): Acceptance tests, Acceptance tests, Acceptance tests, Checklist ✅, Checklist ✅, Follow-ups (not blocking), Follow-ups (not blocking), Follow-ups (not blocking) (+10 more)

### Community 90 - "post"
Cohesion: 0.30
Nodes (12): png_bytes(), post(), test_decompression_bomb_is_rejected(), test_filename_is_sanitized(), test_gif_is_rejected(), test_jpeg_is_reencoded_to_png(), test_metadata_and_trailing_payload_are_stripped(), test_renamed_non_image_is_rejected() (+4 more)

### Community 91 - "Retrieval"
Cohesion: 0.19
Nodes (9): render_context(), Retrieval, llm(), same_session(), _reset_limiter(), test_disconnect_mid_answer_stores_partial(), _hit(), test_render_context_escapes_document_text() (+1 more)

### Community 93 - "services/catalog.py"
Cohesion: 0.31
Nodes (9): admin_patch_product(), admin_patch_variant(), _audit(), discount_tiers(), get_product(), get_product_out(), list_products(), _query() (+1 more)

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

### Community 105 - "import_directory"
Cohesion: 0.25
Nodes (5): parse_front_matter(), split_front_matter(), import_directory(), test_import_directory_is_idempotent(), test_knowledge_markdown_is_imported_without_claude_as_a_new_version()

### Community 107 - "LLMError"
Cohesion: 0.33
Nodes (4): LLMError, _map_error(), test_error_mapping(), test_claude_failure_is_a_502()

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

### Community 109 - "milestones.md"
Cohesion: 0.15
Nodes (8): ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics, Consequences, Context, Decisions, ADR 0010 — Orders and the admin order desk, Consequences, Context, Decisions

### Community 111 - "ADR 0011 — Knowledge base edited in the admin"
Cohesion: 0.40
Nodes (4): ADR 0011 — Knowledge base edited in the admin, Consequences, Context, Decisions

### Community 112 - "test_eval_fixtures.py"
Cohesion: 0.17
Nodes (10): check(), main(), run_suite(), judge(), Verdict, test_check_all_and_sources(), test_check_guard_flags(), test_check_rules() (+2 more)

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
Cohesion: 0.22
Nodes (5): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage

### Community 117 - "M7 — MCP server"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M7 — MCP server, Plan

### Community 118 - "calculate_quote"
Cohesion: 0.16
Nodes (16): calculate_quote(), _current_design(), _czk(), get_catalog(), get_current_design(), ADR 0005 — prnter tools, agent loop and permissions, Consequences, Context (+8 more)

### Community 121 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.33
Nodes (5): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

### Community 124 - "pathlib"
Cohesion: 0.15
Nodes (3): SyncReport, convert(), main()

### Community 128 - "LLM"
Cohesion: 0.18
Nodes (8): LLM, _default_llm(), get_llm(), start_observation(), ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences, Context, Decisions

### Community 134 - "M12 — Admin: prnter chat review"
Cohesion: 0.50
Nodes (4): Acceptance tests, Follow-ups (not blocking), M12 — Admin: prnter chat review, Plan

## Knowledge Gaps
- **4 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1071 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `ingest.py` to `auth.py`, `LLM`, `services/chat.py`, `models/__init__.py`, `test_chat.py`, `test_agent.py`, `api/chat.py`, `main.py`, `test_rag.py`, `evals.py`, `test_guards.py`, `observability.py`, `embeddings.py`, `run_agent`, `services/identity.py`, `test_knowledge.py`, `retention.py`, `services/pricing.py`, `evals.py`, `Principal`, `knowledge_convert.py`, `test_health.py`, `upload`, `services/admin_chats.py`, `test_eval_fixtures.py`, `services/assets.py`, `pathlib`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1368421052631579 - nodes in this community are weakly interconnected._
- **Why does `Milestone checklist` connect `Milestone checklist` to `M6 — Caching`, `M12 — Admin: prnter chat review`, `M8 — Production hardening, part 1`, `M9 — Orders + admin order desk`, `milestones.md`, `M10 — My Studio`, `M11 — Visual design (Juice homepage)`, `M2 — prnter chat + tracing`, `M1 — Catalog, identity, designer, feedback`, `M7 — MCP server`, `calculate_quote`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.053544494720965306 - nodes in this community are weakly interconnected._