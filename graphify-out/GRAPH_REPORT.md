# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 168 files · ~65,996 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1731 nodes · 4001 edges · 112 communities (85 shown, 27 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 155 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ea4f2ffc`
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
- placement_fits
- main.py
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
- Principal
- App.vue
- api/chat.py
- base.py
- test_agent.py
- CatalogView.vue
- ChatWidget.vue
- ingest.py
- services/chat.py
- Conversation
- test_guards.py
- sqlalchemy
- observability.py
- services/assets.py
- environment
- ToolContext
- shop.py
- backend
- ingest.py
- test_quotes.py
- postgres
- Milestone checklist
- retention.py
- healthcheck
- ADR 0001 — Stack and milestone order
- Orders and fulfilment
- prnter_v1.md
- Cancellation, returns and complaints
- milestones.md
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- evals.py
- api/designs.py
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
- Completion
- health.py
- prnter_v4.md
- db.py
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- qdrant
- api/assets.py
- QueryCache
- test_health.py
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors
- pathlib
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- warmup.py
- get_ai_metrics
- create_app
- _FakeStream
- Operations runbook
- Settings
- OriginCheckMiddleware
- LocalStorage
- scripts
- RateLimiter
- start_scheduler
- test_ai_metrics.py
- ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics
- restore.sh
- backup.sh
- request_from_design

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 97 edges
2. `Principal` - 62 edges
3. `Completion` - 37 edges
4. `FakeLLM` - 32 edges
5. `run_turn()` - 30 edges
6. `ToolContext` - 27 edges
7. `Toolset` - 26 edges
8. `run_agent()` - 25 edges
9. `Retrieval` - 24 edges
10. `Base` - 23 edges

## Surprising Connections (you probably didn't know these)
- `AI assistant (prnter)` --references--> `calculate_quote()`  [INFERRED]
  README.md → backend/app/ai/tools/shop.py
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `Plan` --references--> `get_catalog()`  [INFERRED]
  docs/milestones.md → backend/app/ai/tools/shop.py
- `Measurement (`python -m app.ai.cachebench`, 2026-12-07)` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0007-caching.md → backend/app/ai/tools/shop.py
- `Threat model` --references--> `calculate_quote()`  [INFERRED]
  docs/adr/0006-prompt-injection-defence.md → backend/app/ai/tools/shop.py

## Import Cycles
- None detected.

## Communities (112 total, 27 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.08
Nodes (30): Credentials, ensure_guest_session(), erase_my_data(), EraseRequest, EraseResult, login(), logout(), Me (+22 more)

### Community 1 - "conftest.py"
Cohesion: 0.15
Nodes (7): get_engine(), app(), guest(), migrated_db(), new_client(), upload(), _upload()

### Community 2 - "package.json"
Cohesion: 0.07
Nodes (39): dependencies, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, devDependencies, eslint@^10.16.0 (+31 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.07
Nodes (29): api(), ApiError, Options, router, useSession, consentNeedsPhone, form, state (+21 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.20
Nodes (10): 7. Implementation milestones, M0 — Foundation, M1 — Catalog and identity, M2 — Visual merchandise designer, M3 — Quotes, checkout and fulfillment, M4 — AI assistant and Qdrant RAG, M5 — Agent tools and designer integration, M6 — MCP integration (+2 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.17
Nodes (12): AI assistant (prnter), Layout, MCP server (M7, see ADR 0008), Operations (M8, see ADR 0009 and `docs/operations.md`), Option A — everything in Docker (simplest), Option B — development with hot reload, Prerequisites, PRNT.CZ (+4 more)

### Community 7 - "services"
Cohesion: 0.29
Nodes (6): build, depends_on, ports, name, services, frontend

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.13
Nodes (16): Base, PrintArea, Product, Variant, ChatMessage, Asset, Design, DesignRevision (+8 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "placement_fits"
Cohesion: 0.22
Nodes (6): placement_fits(), ADR 0002 — Designer canvas: Konva (used directly), Consequences, Context, Decision, Update 2026-12-07 — product photos as mockups

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/identity.py"
Cohesion: 0.13
Nodes (17): hash_password(), hash_token(), new_session_token(), verify_password(), AuthSession, User, create_session(), EmailTakenError (+9 more)

### Community 23 - "test_chat.py"
Cohesion: 0.08
Nodes (33): LLMError, _map_error(), _system_blocks(), Hit, _Boom, events(), llm(), same_session() (+25 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (28): initialPlacement(), placementFits(), applyDesign(), area, areaCode, areaPlacements, busy, colorHex (+20 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (31): Asset, FieldError, Me, Placement, PrintArea, Role, Variant, container (+23 more)

### Community 27 - "test_mcp.py"
Cohesion: 0.07
Nodes (30): main(), build_server(), _DomainTool, IdentityError, _json(), principal_for(), create(), doc() (+22 more)

### Community 29 - "Principal"
Cohesion: 0.21
Nodes (12): ensure_owner(), is_owner(), DesignOut, create_design(), DesignValidationError, get_design(), list_designs(), _out() (+4 more)

### Community 30 - "App.vue"
Cohesion: 0.09
Nodes (14): vitest@^5.1.2, @vue/test-utils@^2.6.0, locales, session, { t, locale }, design(), doc(), proposal (+6 more)

### Community 31 - "api/chat.py"
Cohesion: 0.08
Nodes (16): _close_when_idle(), ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_retriever(), get_toolset() (+8 more)

### Community 32 - "base.py"
Cohesion: 0.13
Nodes (13): _limit(), check(), judge(), Verdict, _error(), ToolOutcome, fail(), test_check_all_and_sources() (+5 more)

### Community 33 - "test_agent.py"
Cohesion: 0.13
Nodes (24): FakeLLM, FakeStep, ask(), chat(), _Empty, events(), make_design(), principal_of() (+16 more)

### Community 34 - "CatalogView.vue"
Cohesion: 0.11
Nodes (18): ComponentState, fetchReadiness(), OverallState, Readiness, Product, badge, controller, state (+10 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.10
Nodes (29): DesignDocument, busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log (+21 more)

### Community 36 - "ingest.py"
Cohesion: 0.13
Nodes (8): Chunk, _existing_or_empty(), chunk_payload(), get_client(), get_store(), KnowledgeStore, point_id(), store()

### Community 37 - "services/chat.py"
Cohesion: 0.11
Nodes (9): customer_text(), _last_user_text(), LLM, embedder_loaded(), _esc(), _ms(), retrieve(), ConversationFullError (+1 more)

### Community 38 - "Conversation"
Cohesion: 0.53
Nodes (5): Conversation, add_user_message(), create_conversation(), get_conversation(), list_messages()

### Community 40 - "test_guards.py"
Cohesion: 0.09
Nodes (22): _amount(), _amounts_in(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm(), OutputCheck (+14 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.15
Nodes (4): downgrade(), upgrade(), upgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.08
Nodes (20): main(), run_suite(), canary(), estimate_cost_usd(), _client(), mask(), pseudonym(), redact() (+12 more)

### Community 43 - "services/assets.py"
Cohesion: 0.21
Nodes (6): owner_fields(), AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage

### Community 44 - "environment"
Cohesion: 0.10
Nodes (21): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+13 more)

### Community 45 - "ToolContext"
Cohesion: 0.13
Nodes (16): _add(), AgentEvent, _ms(), _release(), run_agent(), ToolCall, Tool, ToolContext (+8 more)

### Community 46 - "shop.py"
Cohesion: 0.10
Nodes (27): ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput, get_catalog() (+19 more)

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "ingest.py"
Cohesion: 0.32
Nodes (3): get_embedder(), main(), SyncReport

### Community 49 - "test_quotes.py"
Cohesion: 0.27
Nodes (12): quote(), test_discount_tiers(), test_foreign_design_link_is_404(), test_invalid_requests(), test_method_not_allowed(), test_price_fields_cannot_be_sent(), test_print_has_no_setup_fee_and_each_embroidered_area_has_one(), test_quantity_bounds() (+4 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 52 - "Milestone checklist"
Cohesion: 0.05
Nodes (39): Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Assumptions (synthetic until the owner decides) (+31 more)

### Community 53 - "retention.py"
Cohesion: 0.18
Nodes (8): _delete_owned(), erase(), EraseRefused, _now(), purge(), _remove_files(), get_storage(), Storage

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
Cohesion: 0.14
Nodes (20): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+12 more)

### Community 64 - "evals.py"
Cohesion: 0.15
Nodes (20): main(), run_config(), eval_guest(), make_design(), _retrieval(), run_case(), AnthropicLLM, as_messages() (+12 more)

### Community 65 - "api/designs.py"
Cohesion: 0.21
Nodes (9): create(), get(), _invalid(), list_mine(), update(), DesignCreate, DesignDocument, DesignPatch (+1 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.19
Nodes (13): Design, apply(), label(), named(), openDesign, props, qty(), State (+5 more)

### Community 67 - "Principal"
Cohesion: 0.15
Nodes (4): admin_principal(), current_principal(), optional_principal(), Principal

### Community 68 - "test_retention.py"
Cohesion: 0.25
Nodes (9): count(), FakeStorage, make_design(), test_customer_erase_needs_password_and_removes_account(), test_expired_guest_content_is_purged_with_files(), test_guest_can_erase_everything(), test_inactive_conversations_old_quotes_and_feedback(), test_live_guest_and_user_content_stay() (+1 more)

### Community 69 - "test_rag.py"
Cohesion: 0.25
Nodes (13): parse_document(), HashEmbedder, sync(), doc(), test_chat_does_not_wait_for_a_loading_model(), test_content_hash_changes_with_text(), test_model_change_rebuilds_collection(), test_parse_document_chunks_per_question() (+5 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "documents.py"
Cohesion: 0.19
Nodes (9): DocumentError, load_directory(), flush(), parse_front_matter(), slugify(), _unique(), test_retrieval_suite_references_existing_chunks(), test_owner_documents_pass_the_injection_scan() (+1 more)

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "embeddings.py"
Cohesion: 0.19
Nodes (5): Embedder, FastEmbedder, _cos(), evaluate(), main()

### Community 76 - "Completion"
Cohesion: 0.16
Nodes (6): Completion, Generation, test_tracing_disabled_is_noop(), test_tracing_records_generation(), start_observation(), Decisions

### Community 77 - "health.py"
Cohesion: 0.20
Nodes (7): check_database(), check_knowledge(), check_qdrant(), get_checks(), liveness(), readiness(), test_knowledge_check_follows_the_warm_up_state()

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 79 - "db.py"
Cohesion: 0.22
Nodes (4): main(), get_session(), get_session_factory(), _session_factory()

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 81 - "ADR 0008 — MCP server: a thin adapter over the tool registry"
Cohesion: 0.40
Nodes (4): ADR 0008 — MCP server: a thin adapter over the tool registry, Consequences, Context, Tests

### Community 82 - "qdrant"
Cohesion: 0.50
Nodes (4): image, ports, volumes, qdrant

### Community 85 - "api/assets.py"
Cohesion: 0.22
Nodes (3): AssetOut, content(), upload()

### Community 86 - "QueryCache"
Cohesion: 0.38
Nodes (3): QueryCache, test_query_cache_reuses_vectors(), embed_query()

### Community 87 - "test_health.py"
Cohesion: 0.27
Nodes (7): _fail(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked(), test_knowledge_start_up_degrades_but_stays_ready(), test_qdrant_outage_degrades_but_stays_ready(), test_ready_when_all_components_ok()

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.29
Nodes (6): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Decisions, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

### Community 91 - "PRNT.CZ — Product and Engineering Development Plan"
Cohesion: 0.22
Nodes (9): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 8. Definition of done and documentation, 9. First Claude Code task, Assumptions requiring owner approval (+1 more)

### Community 93 - "6. AI agent design"
Cohesion: 0.22
Nodes (9): 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP, 6.4 Agent execution and conversational UI, 6.5 Permissions and security, 6.6 Cache, 6.7 Traces and observability, 6.8 AI evaluations (+1 more)

### Community 94 - "warmup.py"
Cohesion: 0.32
Nodes (4): KnowledgeState, run(), start(), test_warm_up_states()

### Community 96 - "create_app"
Cohesion: 0.32
Nodes (4): create_app(), make_client(), _make(), test_ready_against_real_services()

### Community 97 - "_FakeStream"
Cohesion: 0.25
Nodes (3): _delta(), _FakeStream, stream()

### Community 98 - "Operations runbook"
Cohesion: 0.25
Nodes (7): Backups, Data retention and erasure, Deploy and rollback, Incident playbooks, Monitoring, Operations runbook, Release gates

### Community 102 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, lint, preview, test, typecheck

### Community 104 - "start_scheduler"
Cohesion: 0.40
Nodes (3): lifespan(), start_scheduler(), loop()

### Community 106 - "ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics"
Cohesion: 0.40
Nodes (4): ADR 0009 — Production hardening, part 1: start-up, retention, erasure, backups, AI metrics, Consequences, Context, Decisions

### Community 108 - "restore.sh"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, psql_in(), restore.sh script

## Knowledge Gaps
- **4 isolated node(s):** `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 726 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `observability.py` to `auth.py`, `conftest.py`, `main.py`, `services/identity.py`, `test_chat.py`, `test_mcp.py`, `api/chat.py`, `base.py`, `test_agent.py`, `ingest.py`, `services/chat.py`, `Conversation`, `test_guards.py`, `sqlalchemy`, `services/assets.py`, `ToolContext`, `ingest.py`, `retention.py`, `services/pricing.py`, `evals.py`, `Principal`, `test_rag.py`, `embeddings.py`, `Completion`, `health.py`, `db.py`, `api/assets.py`, `warmup.py`, `create_app`, `Settings`, `start_scheduler`?**
  _High betweenness centrality (0.085) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `Principal` (e.g. with `ToolContext` and `Toolset`) actually correct?**
  _`Principal` has 10 INFERRED edges - model-reasoned connections that need verification._
- **What connects `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `@vue/tsconfig/tsconfig.dom.json` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07756813417190776 - nodes in this community are weakly interconnected._
- **Why does `calculate_quote()` connect `shop.py` to `PRNT.CZ`, `ToolContext`, `ADR 0006 — Prompt-injection defence and LLM-judged evals`, `ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors`, `services/pricing.py`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.06968641114982578 - nodes in this community are weakly interconnected._