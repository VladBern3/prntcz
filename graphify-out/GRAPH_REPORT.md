# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 125 files · ~38,118 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1238 nodes · 2574 edges · 78 communities (55 shown, 23 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 89 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3636816f`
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
- test_health.py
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
- submit
- ApiStatus.vue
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
- post_message
- main.py
- health.py
- create_app
- pdf_to_knowledge.py
- OriginCheckMiddleware
- prnter_v2.md
- RequestIdMiddleware
- volumes
- ADR 0004 — RAG over the owner's knowledge base
- LLM
- _sse

## God Nodes (most connected - your core abstractions)
1. `get_settings()` - 69 edges
2. `Principal` - 35 edges
3. `run_turn()` - 23 edges
4. `Completion` - 21 edges
5. `Base` - 20 edges
6. `post_message()` - 19 edges
7. `post()` - 19 edges
8. `Retrieval` - 18 edges
9. `environment` - 18 edges
10. `retrieve()` - 17 edges

## Surprising Connections (you probably didn't know these)
- `Plan` --references--> `FakeLLM`  [INFERRED]
  docs/milestones.md → backend/app/ai/llm.py
- `Consequences` --references--> `evaluate()`  [INFERRED]
  docs/adr/0004-rag-knowledge-base.md → backend/app/ai/rag/evaluate.py
- `Decisions` --references--> `LLM`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/app/ai/llm.py
- `Decisions` --references--> `start_observation()`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/tests/test_ai_units.py
- `Decisions` --references--> `AnthropicLLM`  [INFERRED]
  docs/adr/0003-prnter-chat-and-tracing.md → backend/app/ai/llm.py

## Import Cycles
- None detected.

## Communities (78 total, 23 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.26
Nodes (10): Credentials, ensure_guest_session(), login(), logout(), Me, _me(), me(), register() (+2 more)

### Community 1 - "conftest.py"
Cohesion: 0.06
Nodes (29): main(), hash_password(), get_engine(), get_session(), get_session_factory(), _session_factory(), seed_catalog(), admin() (+21 more)

### Community 2 - "package.json"
Cohesion: 0.07
Nodes (38): devDependencies, eslint@^10.16.0, @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @tailwindcss/vite@^4.3.5, @types/node@^26.6.6 (+30 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.08
Nodes (28): dependencies, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, api(), ApiError (+20 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.20
Nodes (10): 7. Implementation milestones, M0 — Foundation, M1 — Catalog and identity, M2 — Visual merchandise designer, M3 — Quotes, checkout and fulfillment, M4 — AI assistant and Qdrant RAG, M5 — Agent tools and designer integration, M6 — MCP integration (+2 more)

### Community 6 - "PRNT.CZ"
Cohesion: 0.20
Nodes (10): AI assistant (prnter), Layout, Option A — everything in Docker (simplest), Option B — development with hot reload, Prerequisites, PRNT.CZ, Security notes, Start locally (+2 more)

### Community 7 - "services"
Cohesion: 0.18
Nodes (10): build, depends_on, ports, name, image, ports, volumes, services (+2 more)

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.14
Nodes (11): Base, PrintArea, Product, Variant, ChatMessage, Asset, Design, Feedback (+3 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "services/designs.py"
Cohesion: 0.09
Nodes (31): create(), get(), _invalid(), list_mine(), update(), liveness(), DesignCreate, DesignDocument (+23 more)

### Community 12 - "test_health.py"
Cohesion: 0.29
Nodes (6): _fail(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked(), test_qdrant_outage_degrades_but_stays_ready(), test_ready_when_all_components_ok()

### Community 16 - "evals/README.md"
Cohesion: 0.50
Nodes (3): AI evaluations, Baselines, Running

### Community 22 - "services/identity.py"
Cohesion: 0.15
Nodes (15): hash_token(), new_session_token(), verify_password(), AuthSession, User, create_session(), EmailTakenError, _hand_over() (+7 more)

### Community 23 - "test_chat.py"
Cohesion: 0.05
Nodes (40): AnthropicLLM, customer_text(), FakeLLM, LLMError, _map_error(), Hit, _close_when_idle(), Settings (+32 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.18
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.07
Nodes (35): Asset, Design, DesignDocument, FieldError, Me, Placement, Role, Variant (+27 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.11
Nodes (25): PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage(), props (+17 more)

### Community 27 - "get_settings"
Cohesion: 0.18
Nodes (3): get_settings(), get_storage(), Storage

### Community 29 - "Principal"
Cohesion: 0.15
Nodes (17): ensure_owner(), is_owner(), not_found(), owner_fields(), Principal, DesignRevision, DesignOut, create_design() (+9 more)

### Community 30 - "App.vue"
Cohesion: 0.11
Nodes (10): vitest@^5.1.2, @vue/test-utils@^2.6.0, locales, session, { t, locale }, i18n, Locale, messages (+2 more)

### Community 31 - "api/chat.py"
Cohesion: 0.17
Nodes (6): ConversationOut, _default_llm(), get_llm(), MessageIn, MessageOut, SourceOut

### Community 32 - "submit"
Cohesion: 0.18
Nodes (3): FeedbackAck, FeedbackIn, submit()

### Community 33 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 34 - "CatalogView.vue"
Cohesion: 0.21
Nodes (10): Product, formatPrice(), useLocalized(), catalogImage(), failed, image(), loc, products (+2 more)

### Community 35 - "ChatWidget.vue"
Cohesion: 0.11
Nodes (24): busy, conversationId, error, errorKey(), input, KNOWN_ERRORS, log, messages (+16 more)

### Community 36 - "test_rag.py"
Cohesion: 0.05
Nodes (45): Chunk, DocumentError, load_directory(), parse_document(), flush(), parse_front_matter(), slugify(), _unique() (+37 more)

### Community 37 - "evals.py"
Cohesion: 0.22
Nodes (10): check(), main(), run_suite(), Turn, retrieval_query(), test_check_all_and_sources(), test_check_rules(), test_fixtures_are_well_formed() (+2 more)

### Community 38 - "services/chat.py"
Cohesion: 0.15
Nodes (13): load(), Prompt, create_session(), Conversation, add_user_message(), ConversationFullError, ConversationOutdatedError, create_conversation() (+5 more)

### Community 41 - "sqlalchemy"
Cohesion: 0.16
Nodes (3): downgrade(), upgrade(), upgrade()

### Community 42 - "observability.py"
Cohesion: 0.13
Nodes (15): Completion, estimate_cost_usd(), _client(), Generation, mask(), pseudonym(), redact(), shutdown() (+7 more)

### Community 43 - "services/assets.py"
Cohesion: 0.22
Nodes (5): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage

### Community 44 - "environment"
Cohesion: 0.11
Nodes (18): environment, ANTHROPIC_API_KEY, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, HF_HUB_DISABLE_TELEMETRY, KNOWLEDGE_DIR (+10 more)

### Community 45 - "upload"
Cohesion: 0.22
Nodes (3): AssetOut, content(), upload()

### Community 46 - "deps.py"
Cohesion: 0.31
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

### Community 51 - "ADR 0003 — prnter chat: LLM adapter, streaming and tracing"
Cohesion: 0.29
Nodes (3): ADR 0003 — prnter chat: LLM adapter, streaming and tracing, Consequences, Context

### Community 52 - "Milestone checklist"
Cohesion: 0.09
Nodes (23): Acceptance tests, Acceptance tests, Acceptance tests, Assumptions (synthetic until the owner decides), Checklist ✅, Checklist ✅, Checklist ✅, Follow-ups (not blocking) (+15 more)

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

### Community 63 - "post_message"
Cohesion: 0.27
Nodes (4): get_messages(), post_message(), _rate_limit(), TurnStream

### Community 65 - "health.py"
Cohesion: 0.33
Nodes (4): check_database(), check_qdrant(), get_checks(), readiness()

### Community 66 - "create_app"
Cohesion: 0.28
Nodes (4): create_app(), make_client(), _make(), test_ready_against_real_services()

### Community 71 - "prnter_v2.md"
Cohesion: 0.33
Nodes (5): Company knowledge, How to answer, Off-topic questions, Safety, What the app offers today

### Community 73 - "volumes"
Cohesion: 0.40
Nodes (5): volumes, models, pg_data, qdrant_data, uploads

### Community 74 - "ADR 0004 — RAG over the owner's knowledge base"
Cohesion: 0.40
Nodes (4): ADR 0004 — RAG over the owner's knowledge base, Consequences, Context, Decisions

## Knowledge Gaps
- **2 isolated node(s):** `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 537 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `conftest.py`, `models/__init__.py`, `services/designs.py`, `services/identity.py`, `test_chat.py`, `api/chat.py`, `test_rag.py`, `evals.py`, `services/chat.py`, `sqlalchemy`, `observability.py`, `services/assets.py`, `upload`, `deps.py`, `post_message`, `main.py`, `health.py`, `create_app`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Principal` (e.g. with `_me()` and `admin_principal()`) actually correct?**
  _`Principal` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06233766233766234 - nodes in this community are weakly interconnected._
- **Why does `FakeLLM` connect `test_chat.py` to `Milestone checklist`, `api/chat.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `run_turn()` (e.g. with `.refused()` and `LLM`) actually correct?**
  _`run_turn()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.06951219512195123 - nodes in this community are weakly interconnected._