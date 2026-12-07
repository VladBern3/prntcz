# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 142 files · ~49,297 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1448 nodes · 3322 edges · 85 communities (60 shown, 25 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 164 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ecd07a94`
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
- services/designs.py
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
- test_auth.py
- Principal
- App.vue
- api/chat.py
- submit
- test_agent.py
- CatalogView.vue
- ChatWidget.vue
- test_rag.py
- evals.py
- services/chat.py
- ratelimit.py
- sqlalchemy
- observability.py
- services/assets.py
- environment
- upload
- deps.py
- backend
- PRNT.CZ — Product and Engineering Development Plan
- 6. AI agent design
- postgres
- ADR 0003 — prnter chat: LLM adapter, streaming and tracing
- Milestone checklist
- LocalStorage
- healthcheck
- ADR 0001 — Stack and milestone order
- Orders and fulfilment
- prnter_v1.md
- Cancellation, returns and complaints
- Artwork preparation and approval
- Catalogue and customers
- services/pricing.py
- test_rag.py
- post
- ProposalCard.vue
- pdf_to_knowledge.py
- request_id.py
- prnter_v3.md
- prnter_v2.md
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- agent.py
- M1 — Catalog, identity, designer, feedback
- build_mockups.py
- _session_factory
- M2 — prnter chat + tracing
- ConversationOutdatedError
- qdrant

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 80 edges
2. `Principal` - 52 edges
3. `FakeLLM` - 28 edges
4. `run_turn()` - 28 edges
5. `Completion` - 26 edges
6. `Base` - 23 edges
7. `run_agent()` - 22 edges
8. `ToolContext` - 22 edges
9. `post_message()` - 22 edges
10. `Toolset` - 21 edges

## Surprising Connections (you probably didn't know these)
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `AI assistant (prnter)` --references--> `calculate_quote()`  [INFERRED]
  README.md → backend/app/ai/tools/shop.py
- `Consequences` --references--> `evaluate()`  [INFERRED]
  docs/adr/0004-rag-knowledge-base.md → backend/app/ai/rag/evaluate.py
- `Decisions` --references--> `LLM`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/app/ai/llm.py
- `Decisions` --references--> `AnthropicLLM`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/app/ai/llm.py

## Import Cycles
- None detected.

## Communities (85 total, 25 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.26
Nodes (10): Credentials, ensure_guest_session(), login(), logout(), Me, _me(), me(), register() (+2 more)

### Community 1 - "conftest.py"
Cohesion: 0.12
Nodes (11): get_engine(), seed_catalog(), seed_discount_tiers(), admin(), app(), db(), guest(), migrated_db() (+3 more)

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
Cohesion: 0.16
Nodes (11): Base, PrintArea, Product, Variant, Asset, Design, Feedback, OwnedMixin (+3 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "services/designs.py"
Cohesion: 0.07
Nodes (37): check(), ToolOutcome, create(), get(), _invalid(), list_mine(), update(), DesignCreate (+29 more)

### Community 12 - "test_quotes.py"
Cohesion: 0.08
Nodes (24): check_database(), get_checks(), readiness(), _fail(), make_client(), _make(), _ok(), test_database_outage_is_not_ready() (+16 more)

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/identity.py"
Cohesion: 0.13
Nodes (16): main(), hash_password(), hash_token(), new_session_token(), verify_password(), User, create_session(), EmailTakenError (+8 more)

### Community 23 - "test_chat.py"
Cohesion: 0.09
Nodes (29): _map_error(), _Boom, _delta(), events(), _FakeStream, llm(), same_session(), new_conv() (+21 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.17
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (25): applyDesign(), area, areaCode, areaPlacements, busy, colorHex, colors, designId (+17 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.09
Nodes (34): Asset, FieldError, Me, Placement, PrintArea, Role, Variant, container (+26 more)

### Community 27 - "get_settings"
Cohesion: 0.10
Nodes (10): get_client(), check_qdrant(), liveness(), get_settings(), RequestIdMiddleware, create_app(), lifespan(), _warm_up_embedder() (+2 more)

### Community 29 - "Principal"
Cohesion: 0.15
Nodes (15): ensure_owner(), is_owner(), owner_fields(), Principal, DesignRevision, Role, create_design(), DesignValidationError (+7 more)

### Community 30 - "App.vue"
Cohesion: 0.10
Nodes (14): pinia@^4.1.0, vitest@^5.1.2, @vue/test-utils@^2.6.0, Design, design(), doc(), proposal, i18n (+6 more)

### Community 31 - "api/chat.py"
Cohesion: 0.09
Nodes (16): LLM, _close_when_idle(), ConversationOut, create_session(), _default_llm(), get_llm(), get_messages(), get_toolset() (+8 more)

### Community 32 - "submit"
Cohesion: 0.22
Nodes (3): FeedbackAck, FeedbackIn, submit()

### Community 33 - "test_agent.py"
Cohesion: 0.05
Nodes (57): FakeLLM, FakeStep, _last_user_text(), ToolCall, _error(), Tool, ToolContext, ToolError (+49 more)

### Community 34 - "CatalogView.vue"
Cohesion: 0.11
Nodes (19): vue-i18n@^11.4.26, ComponentState, fetchReadiness(), OverallState, Readiness, Product, badge, controller (+11 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.09
Nodes (29): ApiError, DesignDocument, busy, conversationId, error, errorKey(), input, KNOWN_ERRORS (+21 more)

### Community 36 - "test_rag.py"
Cohesion: 0.07
Nodes (26): Chunk, DocumentError, load_directory(), parse_document(), flush(), parse_front_matter(), slugify(), _unique() (+18 more)

### Community 37 - "evals.py"
Cohesion: 0.12
Nodes (13): eval_guest(), main(), make_design(), run_case(), run_suite(), AnthropicLLM, as_messages(), Turn (+5 more)

### Community 38 - "services/chat.py"
Cohesion: 0.13
Nodes (13): LLMError, load(), Prompt, ChatMessage, Conversation, add_user_message(), create_conversation(), get_conversation() (+5 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.15
Nodes (4): downgrade(), upgrade(), upgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.11
Nodes (17): Completion, estimate_cost_usd(), _client(), Generation, mask(), pseudonym(), redact(), shutdown() (+9 more)

### Community 43 - "services/assets.py"
Cohesion: 0.18
Nodes (6): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage, Storage

### Community 44 - "environment"
Cohesion: 0.10
Nodes (20): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+12 more)

### Community 45 - "upload"
Cohesion: 0.20
Nodes (3): AssetOut, content(), upload()

### Community 46 - "deps.py"
Cohesion: 0.40
Nodes (3): admin_principal(), current_principal(), optional_principal()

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

### Community 52 - "Milestone checklist"
Cohesion: 0.18
Nodes (11): Acceptance tests, Checklist ✅, Follow-ups (not blocking), Known limitations / open business decisions, M0 — Foundation ✅, M3 — RAG (Qdrant), M5 — Prompt-injection defence + evals, M6 — Caching (+3 more)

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

### Community 61 - "Artwork preparation and approval"
Cohesion: 0.14
Nodes (13): Artwork preparation and approval, Choosing a decoration method, How many embroidery colours are allowed?, How should I prepare artwork?, Printing and Embroidery Guidelines, Source and status notes, What are the minimum dimensions?, What if the design is unsuitable? (+5 more)

### Community 62 - "Catalogue and customers"
Cohesion: 0.15
Nodes (12): Can customers supply their own garments?, Can I choose a material or size?, Can PRNT.CZ help create or adapt a logo?, Catalogue and customers, Design and production, Products and Services, Source and status notes, What does PRNT.CZ sell? (+4 more)

### Community 63 - "services/pricing.py"
Cohesion: 0.14
Nodes (21): create(), get(), _invalid(), stock(), Decoration, QuoteLine, QuoteOut, QuoteRequest (+13 more)

### Community 64 - "test_rag.py"
Cohesion: 0.18
Nodes (14): customer_text(), _esc(), Hit, _ms(), render_context(), Retrieval, retrieve(), get_retriever() (+6 more)

### Community 65 - "post"
Cohesion: 0.30
Nodes (12): png_bytes(), post(), test_decompression_bomb_is_rejected(), test_filename_is_sanitized(), test_gif_is_rejected(), test_jpeg_is_reencoded_to_png(), test_metadata_and_trailing_payload_are_stripped(), test_renamed_non_image_is_rejected() (+4 more)

### Community 66 - "ProposalCard.vue"
Cohesion: 0.21
Nodes (12): apply(), label(), named(), openDesign, props, qty(), State, state (+4 more)

### Community 70 - "prnter_v3.md"
Cohesion: 0.29
Nodes (6): Company knowledge, How to answer, Off-topic questions, Safety, Tools, What the app offers today

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

### Community 75 - "agent.py"
Cohesion: 0.10
Nodes (13): _add(), AgentEvent, _limit(), _ms(), _release(), run_agent(), Embedder, FastEmbedder (+5 more)

### Community 76 - "M1 — Catalog, identity, designer, feedback"
Cohesion: 0.33
Nodes (6): Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Follow-ups (not blocking), M1 — Catalog, identity, designer, feedback, Plan

### Community 80 - "M2 — prnter chat + tracing"
Cohesion: 0.40
Nodes (5): Acceptance tests, Checklist ✅, Follow-ups (not blocking), M2 — prnter chat + tracing, Plan

### Community 82 - "qdrant"
Cohesion: 0.50
Nodes (4): image, ports, volumes, qdrant

## Knowledge Gaps
- **2 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 597 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `test_rag.py`, `test_agent.py`, `auth.py`, `conftest.py`, `test_rag.py`, `evals.py`, `services/chat.py`, `sqlalchemy`, `observability.py`, `agent.py`, `services/assets.py`, `upload`, `deps.py`, `services/pricing.py`, `services/identity.py`, `test_chat.py`, `Principal`, `api/chat.py`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `Principal` (e.g. with `make_design()` and `run_case()`) actually correct?**
  _`Principal` has 26 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12333333333333334 - nodes in this community are weakly interconnected._
- **Why does `Principal` connect `Principal` to `auth.py`, `test_agent.py`, `evals.py`, `services/chat.py`, `services/assets.py`, `deps.py`, `services/identity.py`, `test_chat.py`, `services/catalog.py`, `get_settings`, `services/pricing.py`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `FakeLLM` (e.g. with `chat()` and `test_tools_not_run_after_refusal_or_truncation()`) actually correct?**
  _`FakeLLM` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.06533776301218161 - nodes in this community are weakly interconnected._