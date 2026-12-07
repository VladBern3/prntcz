# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 156 files · ~60,231 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1613 nodes · 3745 edges · 93 communities (78 shown, 15 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 168 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0ae36fa3`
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
- test_designs.py
- test_quotes.py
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
- llm.py
- services/chat.py
- test_guards.py
- sqlalchemy
- observability.py
- services/assets.py
- environment
- ToolContext
- shop.py
- backend
- retrieval.py
- test_quotes.py
- postgres
- M1 — Catalog, identity, designer, feedback
- Milestone checklist
- healthcheck
- ADR 0001 — Stack and milestone order
- Orders and fulfilment
- prnter_v1.md
- feedback.py
- Cancellation, returns and complaints
- .stream
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- evals.py
- api/designs.py
- ProposalCard.vue
- cli.py
- not_found
- test_rag.py
- prnter_v3.md
- prnter_v2.md
- documents.py
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- embeddings.py
- Completion
- prnter_v4.md
- db.py
- prnter_v5.md
- ADR 0008 — MCP server: a thin adapter over the tool registry
- qdrant
- M3 — RAG (Qdrant)
- QueryCache
- M5 — Prompt-injection defence + evals
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors
- M6 — Caching
- M2 — prnter chat + tracing

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 88 edges
2. `Principal` - 58 edges
3. `Completion` - 35 edges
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
- `Threat model` --references--> `calculate_quote()`  [INFERRED]
  docs/adr/0006-prompt-injection-defence.md → backend/app/ai/tools/shop.py
- `Measurement (`python -m app.ai.cachebench`, 2026-12-07)` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0007-caching.md → backend/app/ai/tools/shop.py

## Import Cycles
- None detected.

## Communities (93 total, 15 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.11
Nodes (25): Credentials, ensure_guest_session(), login(), logout(), Me, _me(), me(), register() (+17 more)

### Community 1 - "conftest.py"
Cohesion: 0.16
Nodes (7): Role, admin(), app(), guest(), new_client(), upload(), _upload()

### Community 2 - "package.json"
Cohesion: 0.07
Nodes (40): konva@^10.13.0, devDependencies, eslint@^10.16.0, @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @tailwindcss/vite@^4.3.5 (+32 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.09
Nodes (25): dependencies, vue@^3.5.46, vue-router@^5.6.1, api(), Options, locales, session, { t, locale } (+17 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.07
Nodes (28): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP (+20 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.18
Nodes (11): AI assistant (prnter), Layout, MCP server (M7, see ADR 0008), Option A — everything in Docker (simplest), Option B — development with hot reload, Prerequisites, PRNT.CZ, Security notes (+3 more)

### Community 7 - "services"
Cohesion: 0.29
Nodes (6): build, depends_on, ports, name, services, frontend

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.18
Nodes (11): Base, ChatMessage, Conversation, Asset, Design, DesignRevision, OwnedMixin, AuditEvent (+3 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "test_designs.py"
Cohesion: 0.14
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 12 - "test_quotes.py"
Cohesion: 0.05
Nodes (18): check_database(), check_qdrant(), get_checks(), readiness(), OriginCheckMiddleware, RequestIdMiddleware, create_app(), lifespan() (+10 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/identity.py"
Cohesion: 0.15
Nodes (15): hash_token(), new_session_token(), verify_password(), AuthSession, User, create_session(), EmailTakenError, _hand_over() (+7 more)

### Community 23 - "test_chat.py"
Cohesion: 0.09
Nodes (31): _system_blocks(), _Boom, _delta(), events(), _FakeStream, llm(), same_session(), new_conv() (+23 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (25): applyDesign(), area, areaCode, areaPlacements, busy, colorHex, colors, designId (+17 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (34): Asset, FieldError, Me, Placement, PrintArea, Role, Variant, container (+26 more)

### Community 27 - "test_mcp.py"
Cohesion: 0.10
Nodes (14): main(), build_server(), _DomainTool, IdentityError, principal_for(), call(), owner(), same_session() (+6 more)

### Community 29 - "Principal"
Cohesion: 0.15
Nodes (16): ensure_owner(), is_owner(), owner_fields(), Principal, DesignOut, create_design(), DesignValidationError, get_design() (+8 more)

### Community 30 - "App.vue"
Cohesion: 0.10
Nodes (14): pinia@^4.1.0, vitest@^5.1.2, @vue/test-utils@^2.6.0, Design, design(), doc(), proposal, i18n (+6 more)

### Community 31 - "api/chat.py"
Cohesion: 0.06
Nodes (19): LLM, RateLimiter, _close_when_idle(), ConversationOut, create_session(), _default_llm(), get_llm(), get_messages() (+11 more)

### Community 32 - "base.py"
Cohesion: 0.13
Nodes (11): check(), _error(), ToolOutcome, fail(), _json(), test_check_all_and_sources(), test_check_guard_flags(), test_check_rules() (+3 more)

### Community 33 - "test_agent.py"
Cohesion: 0.11
Nodes (29): FakeLLM, FakeStep, _last_user_text(), ToolCall, Tool, ask(), chat(), _Empty (+21 more)

### Community 34 - "CatalogView.vue"
Cohesion: 0.11
Nodes (19): vue-i18n@^11.4.26, ComponentState, fetchReadiness(), OverallState, Readiness, Product, badge, controller (+11 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.09
Nodes (29): ApiError, DesignDocument, busy, conversationId, error, errorKey(), input, KNOWN_ERRORS (+21 more)

### Community 36 - "ingest.py"
Cohesion: 0.12
Nodes (11): Chunk, _existing_or_empty(), main(), sync(), SyncReport, chunk_payload(), get_client(), get_store() (+3 more)

### Community 37 - "llm.py"
Cohesion: 0.11
Nodes (4): customer_text(), LLMError, _map_error(), Settings

### Community 38 - "services/chat.py"
Cohesion: 0.21
Nodes (6): ConversationFullError, ConversationOutdatedError, create_conversation(), get_conversation(), _history(), run_turn()

### Community 40 - "test_guards.py"
Cohesion: 0.07
Nodes (24): _amount(), _amounts_in(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm(), OutputCheck (+16 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.15
Nodes (4): downgrade(), upgrade(), upgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.13
Nodes (15): canary(), _client(), mask(), pseudonym(), redact(), shutdown(), start_generation(), load() (+7 more)

### Community 43 - "services/assets.py"
Cohesion: 0.07
Nodes (13): AssetOut, content(), upload(), AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage (+5 more)

### Community 44 - "environment"
Cohesion: 0.10
Nodes (20): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+12 more)

### Community 45 - "ToolContext"
Cohesion: 0.23
Nodes (10): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), ToolContext, Toolset (+2 more)

### Community 46 - "shop.py"
Cohesion: 0.12
Nodes (23): ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput, get_catalog() (+15 more)

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "retrieval.py"
Cohesion: 0.22
Nodes (10): get_embedder(), _esc(), Hit, _ms(), render_context(), Retrieval, retrieve(), _hit() (+2 more)

### Community 49 - "test_quotes.py"
Cohesion: 0.27
Nodes (12): quote(), test_discount_tiers(), test_foreign_design_link_is_404(), test_invalid_requests(), test_method_not_allowed(), test_price_fields_cannot_be_sent(), test_print_has_no_setup_fee_and_each_embroidered_area_has_one(), test_quantity_bounds() (+4 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 52 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 53 - "Milestone checklist"
Cohesion: 0.25
Nodes (8): Acceptance tests, Checklist ✅, Follow-ups (not blocking), Known limitations / open business decisions, M0 — Foundation ✅, M7 — MCP server, Milestone checklist, Next — WhatsApp (mock, with consent) and production hardening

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

### Community 58 - "feedback.py"
Cohesion: 0.14
Nodes (4): FeedbackAck, FeedbackIn, submit(), Feedback

### Community 59 - "Cancellation, returns and complaints"
Cohesion: 0.13
Nodes (14): Can I cancel my order?, Can I return personalized goods if I change my mind?, Can I use any logo?, Cancellation, returns and complaints, Care and customer support, FAQ and Customer Policies, How do I contact support?, How should I wash decorated clothing? (+6 more)

### Community 60 - ".stream"
Cohesion: 0.29
Nodes (4): ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences, Context, Decisions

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
Cohesion: 0.17
Nodes (17): main(), run_config(), eval_guest(), main(), _retrieval(), run_case(), run_suite(), AnthropicLLM (+9 more)

### Community 65 - "api/designs.py"
Cohesion: 0.18
Nodes (10): create(), get(), _invalid(), list_mine(), update(), liveness(), DesignCreate, DesignDocument (+2 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.21
Nodes (12): apply(), label(), named(), openDesign, props, qty(), State, state (+4 more)

### Community 67 - "cli.py"
Cohesion: 0.22
Nodes (7): main(), hash_password(), PrintArea, Product, Variant, seed_catalog(), seed_discount_tiers()

### Community 68 - "not_found"
Cohesion: 0.33
Nodes (5): not_found(), Acceptance tests, Checklist ✅, Follow-ups (not blocking), M4 — Tools + permissions

### Community 69 - "test_rag.py"
Cohesion: 0.27
Nodes (11): parse_document(), HashEmbedder, doc(), test_content_hash_changes_with_text(), test_model_change_rebuilds_collection(), test_parse_document_chunks_per_question(), test_parse_document_requires_front_matter(), test_poisoned_chunk_is_rejected_and_removed() (+3 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "documents.py"
Cohesion: 0.16
Nodes (9): scan_document(), DocumentError, load_directory(), flush(), parse_front_matter(), slugify(), _unique(), test_owner_documents_pass_the_injection_scan() (+1 more)

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.25
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "embeddings.py"
Cohesion: 0.18
Nodes (5): Embedder, FastEmbedder, _cos(), evaluate(), main()

### Community 76 - "Completion"
Cohesion: 0.12
Nodes (9): judge(), Completion, estimate_cost_usd(), Generation, test_cost_estimate(), test_tracing_disabled_is_noop(), test_tracing_records_generation(), start_observation() (+1 more)

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 79 - "db.py"
Cohesion: 0.16
Nodes (7): make_design(), get_engine(), get_session(), get_session_factory(), _session_factory(), db(), migrated_db()

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 81 - "ADR 0008 — MCP server: a thin adapter over the tool registry"
Cohesion: 0.40
Nodes (4): ADR 0008 — MCP server: a thin adapter over the tool registry, Consequences, Context, Tests

### Community 82 - "qdrant"
Cohesion: 0.50
Nodes (4): image, ports, volumes, qdrant

### Community 85 - "M3 — RAG (Qdrant)"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M3 — RAG (Qdrant), Plan

### Community 86 - "QueryCache"
Cohesion: 0.38
Nodes (3): QueryCache, test_query_cache_reuses_vectors(), embed_query()

### Community 87 - "M5 — Prompt-injection defence + evals"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M5 — Prompt-injection defence + evals, Plan

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.33
Nodes (5): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

### Community 90 - "M6 — Caching"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M6 — Caching, Plan

### Community 91 - "M2 — prnter chat + tracing"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M2 — prnter chat + tracing, Plan

## Knowledge Gaps
- **2 isolated node(s):** `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 668 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `observability.py` to `auth.py`, `test_quotes.py`, `services/identity.py`, `test_chat.py`, `test_mcp.py`, `api/chat.py`, `base.py`, `test_agent.py`, `ingest.py`, `llm.py`, `services/chat.py`, `test_guards.py`, `sqlalchemy`, `services/assets.py`, `ToolContext`, `retrieval.py`, `services/pricing.py`, `evals.py`, `api/designs.py`, `test_rag.py`, `embeddings.py`, `Completion`, `db.py`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `Principal` (e.g. with `ToolContext` and `Toolset`) actually correct?**
  _`Principal` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10801393728222997 - nodes in this community are weakly interconnected._
- **Why does `calculate_quote()` connect `shop.py` to `not_found`, `PRNT.CZ`, `ToolContext`, `ADR 0006 — Prompt-injection defence and LLM-judged evals`, `services/pricing.py`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.06533776301218161 - nodes in this community are weakly interconnected._