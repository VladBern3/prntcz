# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 84 files · ~19,143 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 766 nodes · 1457 edges · 46 communities (30 shown, 16 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 60 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e420decd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- auth.py
- conftest.py
- package.json
- backend
- LoginView.vue
- 7. Implementation milestones
- Milestone checklist
- postgres
- compilerOptions
- models/__init__.py
- compilerOptions
- services/designs.py
- health.py
- tsconfig.json
- CLAUDE.md
- .claude/CLAUDE.md
- evals/README.md
- knowledge/README.md
- prnt-backend
- services/identity.py
- api/assets.py
- services/catalog.py
- DesignerView.vue
- DesignerCanvas.vue
- request_id.py
- test_designs.py
- ApiStatus.spec.ts
- FeedbackView.vue
- submit
- ApiStatus.vue
- CatalogView.vue
- types.ts
- cli.py
- get_settings
- LocalStorage
- db.py
- sqlalchemy
- models/catalog.py
- upload

## God Nodes (most connected - your core abstractions)
1. `Principal` - 29 edges
2. `get_settings()` - 26 edges
3. `Base` - 17 edges
4. `post()` - 17 edges
5. `compilerOptions` - 15 edges
6. `DesignOut` - 13 edges
7. `User` - 13 edges
8. `create_asset()` - 13 edges
9. `get()` - 13 edges
10. `create_app()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `Consequences` --references--> `placement_fits()`  [EXTRACTED]
  docs/adr/0002-designer-canvas-konva.md → backend/app/services/designs.py
- `create_asset()` --uses--> `Storage`  [INFERRED]
  backend/app/services/assets.py → backend/app/services/storage.py
- `_me()` --uses--> `Principal`  [INFERRED]
  backend/app/api/auth.py → backend/app/core/authz.py
- `admin_principal()` --uses--> `Principal`  [INFERRED]
  backend/app/api/deps.py → backend/app/core/authz.py
- `current_principal()` --uses--> `Principal`  [INFERRED]
  backend/app/api/deps.py → backend/app/core/authz.py

## Import Cycles
- None detected.

## Communities (46 total, 16 thin omitted)

### Community 0 - "auth.py"
Cohesion: 0.26
Nodes (10): Credentials, ensure_guest_session(), login(), logout(), Me, _me(), me(), register() (+2 more)

### Community 1 - "conftest.py"
Cohesion: 0.10
Nodes (21): get_engine(), admin(), app(), db(), guest(), migrated_db(), new_client(), png_bytes() (+13 more)

### Community 2 - "package.json"
Cohesion: 0.07
Nodes (40): devDependencies, eslint@^10.16.0, @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @tailwindcss/vite@^4.3.5, @types/node@^26.6.6 (+32 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.16
Nodes (12): api(), ApiError, Options, useSession, busy, email, error, mode (+4 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.07
Nodes (28): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP (+20 more)

### Community 6 - "Milestone checklist"
Cohesion: 0.06
Nodes (30): ADR 0001 — Stack and milestone order, Consequences, Context, Decisions, Milestone order (AI-first, replaces plan §7 ordering), Readiness policy, Acceptance tests, Assumptions (synthetic until the owner decides) (+22 more)

### Community 7 - "postgres"
Cohesion: 0.05
Nodes (44): build, command, depends_on, environment, ports, volumes, postgres, qdrant (+36 more)

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.19
Nodes (6): Base, Asset, Design, Feedback, OwnedMixin, AuditEvent

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "services/designs.py"
Cohesion: 0.06
Nodes (36): create(), get(), _invalid(), list_mine(), update(), ensure_owner(), is_owner(), not_found() (+28 more)

### Community 12 - "health.py"
Cohesion: 0.09
Nodes (12): check_database(), check_qdrant(), get_checks(), liveness(), readiness(), _fail(), _ok(), test_database_outage_is_not_ready() (+4 more)

### Community 22 - "services/identity.py"
Cohesion: 0.18
Nodes (14): hash_token(), verify_password(), AuthSession, User, create_session(), EmailTakenError, _hand_over(), InvalidCredentialsError (+6 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.19
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (25): applyDesign(), area, areaCode, areaPlacements, busy, colorHex, colors, designId (+17 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.18
Nodes (15): Placement, areaRect(), container, emit, image(), images, props, render() (+7 more)

### Community 27 - "request_id.py"
Cohesion: 0.11
Nodes (5): OriginCheckMiddleware, RequestIdMiddleware, create_app(), make_client(), _make()

### Community 29 - "test_designs.py"
Cohesion: 0.29
Nodes (13): create(), doc(), _p(), test_create_get_update_flow(), test_extra_fields_rejected(), test_foreign_asset_is_rejected(), test_invalid_placements(), test_other_session_gets_404() (+5 more)

### Community 30 - "ApiStatus.spec.ts"
Cohesion: 0.16
Nodes (8): vitest@^5.1.2, locales, session, { t, locale }, i18n, Locale, messages, vitest

### Community 31 - "FeedbackView.vue"
Cohesion: 0.13
Nodes (15): dependencies, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-router@^5.6.1, router, consentNeedsPhone, form (+7 more)

### Community 32 - "submit"
Cohesion: 0.22
Nodes (3): FeedbackAck, FeedbackIn, submit()

### Community 33 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 34 - "CatalogView.vue"
Cohesion: 0.21
Nodes (9): vue-i18n@^11.4.26, Product, formatPrice(), useLocalized(), failed, loc, products, { t, locale } (+1 more)

### Community 35 - "types.ts"
Cohesion: 0.22
Nodes (8): Asset, Design, DesignDocument, FieldError, Me, PrintArea, Role, Variant

### Community 36 - "cli.py"
Cohesion: 0.24
Nodes (3): main(), hash_password(), new_session_token()

### Community 37 - "get_settings"
Cohesion: 0.23
Nodes (5): admin_principal(), current_principal(), optional_principal(), get_settings(), Settings

### Community 40 - "db.py"
Cohesion: 0.21
Nodes (3): get_session(), _session_factory(), Role

### Community 42 - "models/catalog.py"
Cohesion: 0.27
Nodes (4): PrintArea, Product, Variant, seed_catalog()

### Community 43 - "upload"
Cohesion: 0.24
Nodes (3): AssetOut, content(), upload()

## Knowledge Gaps
- **2 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 344 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `auth.py`, `conftest.py`, `db.py`, `sqlalchemy`, `upload`, `health.py`, `services/designs.py`, `services/identity.py`, `api/assets.py`, `request_id.py`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Principal` (e.g. with `_me()` and `admin_principal()`) actually correct?**
  _`Principal` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1021021021021021 - nodes in this community are weakly interconnected._
- **Why does `Principal` connect `services/designs.py` to `auth.py`, `services/catalog.py`, `get_settings`, `services/identity.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.0664451827242525 - nodes in this community are weakly interconnected._
- **Why does `vue` connect `FeedbackView.vue` to `ApiStatus.vue`, `package.json`, `CatalogView.vue`, `LoginView.vue`, `DesignerView.vue`, `DesignerCanvas.vue`, `ApiStatus.spec.ts`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._