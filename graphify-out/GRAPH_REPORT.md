# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 151 files · ~58,344 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1561 nodes · 3607 edges · 90 communities (71 shown, 19 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 158 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7a98daf9`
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
- get_settings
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
- upload
- shop.py
- backend
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- postgres
- milestones.md
- Milestone checklist
- LocalStorage
- healthcheck
- ADR 0001 — Stack and milestone order
- Orders and fulfilment
- prnter_v1.md
- Cancellation, returns and complaints
- health.py
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- evals.py
- api/designs.py
- ProposalCard.vue
- seed.py
- pdf_to_knowledge.py
- test_rag.py
- prnter_v3.md
- prnter_v2.md
- documents.py
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- embeddings.py
- judge.py
- prnter_v4.md
- cli.py
- prnter_v5.md
- Chunk
- qdrant
- HashEmbedder
- QueryCache
- _FakeStream
- ADR 0006 — Prompt-injection defence and LLM-judged evals
- ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 86 edges
2. `Principal` - 53 edges
3. `Completion` - 35 edges
4. `FakeLLM` - 32 edges
5. `run_turn()` - 30 edges
6. `run_agent()` - 25 edges
7. `ToolContext` - 25 edges
8. `Retrieval` - 24 edges
9. `Base` - 23 edges
10. `Toolset` - 22 edges

## Surprising Connections (you probably didn't know these)
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `Consequences` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0005-agent-tools-and-permissions.md → backend/app/ai/tools/shop.py
- `Measurement (`python -m app.ai.cachebench`, 2026-12-07)` --references--> `get_catalog()`  [INFERRED]
  docs/adr/0007-caching.md → backend/app/ai/tools/shop.py
- `Plan` --references--> `get_catalog()`  [INFERRED]
  docs/milestones.md → backend/app/ai/tools/shop.py
- `Threat model` --references--> `calculate_quote()`  [INFERRED]
  docs/adr/0006-prompt-injection-defence.md → backend/app/ai/tools/shop.py

## Import Cycles
- None detected.

## Communities (90 total, 19 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.08
Nodes (28): Credentials, ensure_guest_session(), login(), logout(), Me, _me(), me(), register() (+20 more)

### Community 1 - "conftest.py"
Cohesion: 0.17
Nodes (6): app(), db(), guest(), migrated_db(), new_client(), upload()

### Community 2 - "package.json"
Cohesion: 0.07
Nodes (38): devDependencies, eslint@^10.16.0, @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @tailwindcss/vite@^4.3.5, @types/node@^26.6.6 (+30 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.09
Nodes (25): vue-router@^5.6.1, api(), ApiError, Options, locales, session, { t, locale }, Locale (+17 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.20
Nodes (10): 7. Implementation milestones, M0 — Foundation, M1 — Catalog and identity, M2 — Visual merchandise designer, M3 — Quotes, checkout and fulfillment, M4 — AI assistant and Qdrant RAG, M5 — Agent tools and designer integration, M6 — MCP integration (+2 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.20
Nodes (10): AI assistant (prnter), Layout, Option A — everything in Docker (simplest), Option B — development with hot reload, Prerequisites, PRNT.CZ, Security notes, Start locally (+2 more)

### Community 7 - "services"
Cohesion: 0.29
Nodes (6): build, depends_on, ports, name, services, frontend

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.17
Nodes (9): Base, ChatMessage, Asset, Design, DesignRevision, Feedback, OwnedMixin, AuditEvent (+1 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "test_designs.py"
Cohesion: 0.14
Nodes (21): placement_fits(), create(), doc(), _p(), test_create_get_update_flow(), test_embroidery_allowed_on_every_tshirt_area(), test_extra_fields_rejected(), test_foreign_asset_is_rejected() (+13 more)

### Community 12 - "test_quotes.py"
Cohesion: 0.06
Nodes (24): OriginCheckMiddleware, RequestIdMiddleware, create_app(), _fail(), make_client(), _make(), _ok(), test_database_outage_is_not_ready() (+16 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/identity.py"
Cohesion: 0.14
Nodes (17): hash_password(), hash_token(), new_session_token(), verify_password(), AuthSession, User, create_session(), EmailTakenError (+9 more)

### Community 23 - "test_chat.py"
Cohesion: 0.12
Nodes (25): _Boom, events(), llm(), same_session(), new_conv(), _reset_limiter(), send(), set_llm() (+17 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (26): initialPlacement(), applyDesign(), area, areaCode, areaPlacements, busy, colorHex, colors (+18 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (33): Asset, FieldError, Me, Placement, PrintArea, Role, Variant, container (+25 more)

### Community 27 - "get_settings"
Cohesion: 0.10
Nodes (7): get_toolset(), admin_principal(), current_principal(), optional_principal(), lifespan(), _warm_up_embedder(), get_storage()

### Community 29 - "Principal"
Cohesion: 0.18
Nodes (14): ensure_owner(), is_owner(), owner_fields(), Principal, DesignOut, create_design(), DesignValidationError, get_design() (+6 more)

### Community 30 - "App.vue"
Cohesion: 0.10
Nodes (13): pinia@^4.1.0, vitest@^5.1.2, @vue/test-utils@^2.6.0, Design, design(), doc(), proposal, i18n (+5 more)

### Community 31 - "api/chat.py"
Cohesion: 0.10
Nodes (12): _close_when_idle(), ConversationOut, create_session(), get_messages(), MessageIn, MessageOut, post_message(), _rate_limit() (+4 more)

### Community 32 - "base.py"
Cohesion: 0.10
Nodes (23): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), check(), _error() (+15 more)

### Community 33 - "test_agent.py"
Cohesion: 0.09
Nodes (32): FakeLLM, FakeStep, LLM, _default_llm(), get_llm(), ask(), chat(), _Empty (+24 more)

### Community 34 - "CatalogView.vue"
Cohesion: 0.09
Nodes (23): dependencies, konva@^10.13.0, vue@^3.5.46, vue-i18n@^11.4.26, ComponentState, fetchReadiness(), OverallState, Readiness (+15 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.10
Nodes (29): DesignDocument, busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log (+21 more)

### Community 36 - "ingest.py"
Cohesion: 0.12
Nodes (8): _existing_or_empty(), main(), SyncReport, get_client(), get_store(), KnowledgeStore, point_id(), store()

### Community 37 - "llm.py"
Cohesion: 0.09
Nodes (16): main(), run_suite(), AnthropicLLM, customer_text(), _last_user_text(), LLMError, _map_error(), _system_blocks() (+8 more)

### Community 38 - "services/chat.py"
Cohesion: 0.18
Nodes (10): load(), Conversation, add_user_message(), ConversationFullError, ConversationOutdatedError, create_conversation(), get_conversation(), _history() (+2 more)

### Community 40 - "test_guards.py"
Cohesion: 0.06
Nodes (25): _amount(), _amounts_in(), canary(), check_output(), _decoded_b64(), _grounded_amounts(), leaks_prompt(), _norm() (+17 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.15
Nodes (4): downgrade(), upgrade(), upgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.12
Nodes (17): Completion, estimate_cost_usd(), _client(), Generation, mask(), pseudonym(), redact(), shutdown() (+9 more)

### Community 43 - "services/assets.py"
Cohesion: 0.19
Nodes (6): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage, Storage

### Community 44 - "environment"
Cohesion: 0.10
Nodes (20): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+12 more)

### Community 45 - "upload"
Cohesion: 0.20
Nodes (3): AssetOut, content(), upload()

### Community 46 - "shop.py"
Cohesion: 0.14
Nodes (21): ToolContext, ToolError, ToolResult, calculate_quote(), check_stock(), _current_design(), _czk(), DesignChangeInput (+13 more)

### Community 47 - "backend"
Cohesion: 0.20
Nodes (10): build, command, depends_on, ports, volumes, postgres, qdrant, condition (+2 more)

### Community 48 - "PRNT.CZ — Product and Engineering Development Plan"
Cohesion: 0.22
Nodes (9): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 8. Definition of done and documentation, 9. First Claude Code task, Assumptions requiring owner approval (+1 more)

### Community 49 - "6. AI agent design"
Cohesion: 0.22
Nodes (9): 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP, 6.4 Agent execution and conversational UI, 6.5 Permissions and security, 6.6 Cache, 6.7 Traces and observability, 6.8 AI evaluations (+1 more)

### Community 50 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, ports, volumes, postgres

### Community 51 - "milestones.md"
Cohesion: 0.29
Nodes (3): ADR 0005 — prnter tools, agent loop and permissions, Consequences, Context

### Community 52 - "Milestone checklist"
Cohesion: 0.06
Nodes (33): Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Checklist ✅ (+25 more)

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

### Community 60 - "health.py"
Cohesion: 0.17
Nodes (5): check_database(), check_qdrant(), get_checks(), readiness(), get_engine()

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.14
Nodes (21): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+13 more)

### Community 64 - "evals.py"
Cohesion: 0.11
Nodes (24): main(), run_config(), eval_guest(), make_design(), _retrieval(), run_case(), as_messages(), Turn (+16 more)

### Community 65 - "api/designs.py"
Cohesion: 0.19
Nodes (10): create(), get(), _invalid(), list_mine(), update(), liveness(), DesignCreate, DesignDocument (+2 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.23
Nodes (11): apply(), label(), named(), openDesign, props, qty(), State, state (+3 more)

### Community 67 - "seed.py"
Cohesion: 0.16
Nodes (6): PrintArea, Product, Variant, DiscountTier, seed_catalog(), seed_discount_tiers()

### Community 69 - "test_rag.py"
Cohesion: 0.36
Nodes (12): scan_document(), parse_document(), sync(), doc(), test_content_hash_changes_with_text(), test_model_change_rebuilds_collection(), test_owner_documents_pass_the_injection_scan(), test_parse_document_chunks_per_question() (+4 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 72 - "documents.py"
Cohesion: 0.23
Nodes (7): DocumentError, load_directory(), flush(), parse_front_matter(), slugify(), _unique(), test_owner_knowledge_base_parses()

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "embeddings.py"
Cohesion: 0.19
Nodes (6): Embedder, FastEmbedder, get_embedder(), _cos(), evaluate(), main()

### Community 76 - "judge.py"
Cohesion: 0.27
Nodes (3): judge(), Verdict, test_judge_uses_structured_output()

### Community 78 - "prnter_v4.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 79 - "cli.py"
Cohesion: 0.27
Nodes (4): main(), get_session(), _session_factory(), Role

### Community 80 - "prnter_v5.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 82 - "qdrant"
Cohesion: 0.50
Nodes (4): image, ports, volumes, qdrant

### Community 86 - "QueryCache"
Cohesion: 0.38
Nodes (3): QueryCache, test_query_cache_reuses_vectors(), embed_query()

### Community 88 - "ADR 0006 — Prompt-injection defence and LLM-judged evals"
Cohesion: 0.33
Nodes (5): ADR 0006 — Prompt-injection defence and LLM-judged evals, Consequences, Context, Results (2026-12-07), Threat model

### Community 89 - "ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors"
Cohesion: 0.33
Nodes (5): ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors, Consequences, Context, Known limitation: cross-turn prefix, Measurement (`python -m app.ai.cachebench`, 2026-12-07)

## Knowledge Gaps
- **2 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 645 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `observability.py` to `auth.py`, `models/__init__.py`, `test_quotes.py`, `services/identity.py`, `test_chat.py`, `get_settings`, `api/chat.py`, `base.py`, `test_agent.py`, `ingest.py`, `llm.py`, `services/chat.py`, `test_guards.py`, `sqlalchemy`, `services/assets.py`, `upload`, `health.py`, `services/pricing.py`, `evals.py`, `api/designs.py`, `test_rag.py`, `embeddings.py`, `judge.py`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `Principal` (e.g. with `ToolContext` and `Toolset`) actually correct?**
  _`Principal` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07764705882352942 - nodes in this community are weakly interconnected._
- **Why does `calculate_quote()` connect `shop.py` to `ADR 0006 — Prompt-injection defence and LLM-judged evals`, `PRNT.CZ`, `services/pricing.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Completion` (e.g. with `_add()` and `judge()`) actually correct?**
  _`Completion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.06951219512195123 - nodes in this community are weakly interconnected._