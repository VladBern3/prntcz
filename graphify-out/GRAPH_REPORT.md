# Graph Report - prntcz  (2026-12-07)

## Corpus Check
- 88 files · ~20,453 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 791 nodes · 1508 edges · 49 communities (32 shown, 17 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 60 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2326b0a1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- get_settings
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
- test_health.py
- tsconfig.json
- CLAUDE.md
- .claude/CLAUDE.md
- evals/README.md
- knowledge/README.md
- prnt-backend
- services/identity.py
- vue
- services/catalog.py
- DesignerView.vue
- DesignerCanvas.vue
- create_app
- ApiStatus.spec.ts
- dependencies
- submit
- ApiStatus.vue
- CatalogView.vue
- types.ts
- cli.py
- eslint.config.js
- vite.config.ts
- scripts
- sqlalchemy
- models/catalog.py
- services/assets.py
- .dispatch
- RequestIdMiddleware
- ADR 0002 — Designer canvas: Konva (used directly)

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
- `_me()` --uses--> `Principal`  [INFERRED]
  backend/app/api/auth.py → backend/app/core/authz.py
- `admin_principal()` --uses--> `Principal`  [INFERRED]
  backend/app/api/deps.py → backend/app/core/authz.py
- `current_principal()` --uses--> `Principal`  [INFERRED]
  backend/app/api/deps.py → backend/app/core/authz.py
- `optional_principal()` --uses--> `Principal`  [INFERRED]
  backend/app/api/deps.py → backend/app/core/authz.py

## Import Cycles
- None detected.

## Communities (49 total, 17 thin omitted)

### Community 0 - "get_settings"
Cohesion: 0.07
Nodes (22): Credentials, ensure_guest_session(), login(), logout(), Me, _me(), me(), register() (+14 more)

### Community 1 - "conftest.py"
Cohesion: 0.08
Nodes (22): get_engine(), app(), db(), guest(), migrated_db(), new_client(), png_bytes(), upload() (+14 more)

### Community 2 - "package.json"
Cohesion: 0.14
Nodes (19): devDependencies, eslint@^10.16.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @types/node@^26.6.6, typescript@~6.0.3, vue-tsc@^3.3.14, @vue/tsconfig@^0.9.1 (+11 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.11
Nodes (20): vue-router@^5.6.1, api(), ApiError, Options, router, useSession, consentNeedsPhone, form (+12 more)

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
Cohesion: 0.15
Nodes (7): Base, Asset, Design, Feedback, OwnedMixin, AuthSession, Role

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "services/designs.py"
Cohesion: 0.08
Nodes (35): create(), get(), _invalid(), list_mine(), update(), DesignRevision, DesignCreate, DesignDocument (+27 more)

### Community 12 - "test_health.py"
Cohesion: 0.29
Nodes (6): _fail(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked(), test_qdrant_outage_degrades_but_stays_ready(), test_ready_when_all_components_ok()

### Community 22 - "services/identity.py"
Cohesion: 0.15
Nodes (14): Principal, hash_token(), new_session_token(), verify_password(), create_session(), EmailTakenError, _hand_over(), InvalidCredentialsError (+6 more)

### Community 23 - "vue"
Cohesion: 0.25
Nodes (7): locales, session, { t, locale }, Locale, messages, vue, vue-i18n

### Community 24 - "services/catalog.py"
Cohesion: 0.18
Nodes (18): get_product(), list_products(), patch_product(), patch_variant(), AuditEvent, AdminProductPatch, AdminVariantPatch, PrintAreaOut (+10 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (27): initialPlacement(), placementFits(), applyDesign(), area, areaCode, areaPlacements, busy, colorHex (+19 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.11
Nodes (25): PrintArea, container, drawGarment(), emit, fallbackRect(), images, loadImage(), props (+17 more)

### Community 29 - "create_app"
Cohesion: 0.32
Nodes (4): create_app(), make_client(), _make(), test_ready_against_real_services()

### Community 30 - "ApiStatus.spec.ts"
Cohesion: 0.22
Nodes (5): vitest@^5.1.2, @vue/test-utils@^2.6.0, i18n, vitest, @vue/test-utils

### Community 31 - "dependencies"
Cohesion: 0.29
Nodes (7): dependencies, konva@^10.13.0, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, konva, pinia

### Community 32 - "submit"
Cohesion: 0.18
Nodes (3): FeedbackAck, FeedbackIn, submit()

### Community 33 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 34 - "CatalogView.vue"
Cohesion: 0.21
Nodes (9): Product, formatPrice(), useLocalized(), catalogImage(), failed, image(), loc, products (+1 more)

### Community 35 - "types.ts"
Cohesion: 0.20
Nodes (8): Asset, Design, DesignDocument, FieldError, Me, Placement, Role, Variant

### Community 36 - "cli.py"
Cohesion: 0.36
Nodes (4): main(), hash_password(), User, admin()

### Community 37 - "eslint.config.js"
Cohesion: 0.29
Nodes (6): @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, typescript-eslint@^8.74.0, @eslint/js, eslint-plugin-vue, typescript-eslint

### Community 38 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^8.4.0, @vitejs/plugin-vue@^6.0.11, @tailwindcss/vite, vite, @vitejs/plugin-vue

### Community 40 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, lint, preview, test, typecheck

### Community 42 - "models/catalog.py"
Cohesion: 0.26
Nodes (4): PrintArea, Product, Variant, seed_catalog()

### Community 43 - "services/assets.py"
Cohesion: 0.07
Nodes (15): AssetOut, content(), upload(), ensure_owner(), is_owner(), not_found(), owner_fields(), AssetRejectedError (+7 more)

### Community 47 - "ADR 0002 — Designer canvas: Konva (used directly)"
Cohesion: 0.33
Nodes (5): ADR 0002 — Designer canvas: Konva (used directly), Consequences, Context, Decision, Update 2026-12-07 — product photos as mockups

## Knowledge Gaps
- **2 isolated node(s):** `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 355 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `conftest.py`, `sqlalchemy`, `services/assets.py`, `main.py`, `services/identity.py`, `create_app`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Principal` (e.g. with `_me()` and `admin_principal()`) actually correct?**
  _`Principal` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `@vue/tsconfig/tsconfig.dom.json`, `prnt-backend` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `get_settings` be split into smaller, more focused modules?**
  _Cohesion score 0.07078039927404718 - nodes in this community are weakly interconnected._
- **Why does `Principal` connect `services/identity.py` to `get_settings`, `services/catalog.py`, `services/assets.py`, `services/designs.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07822410147991543 - nodes in this community are weakly interconnected._
- **Why does `vue` connect `vue` to `ApiStatus.vue`, `package.json`, `CatalogView.vue`, `LoginView.vue`, `DesignerView.vue`, `DesignerCanvas.vue`, `dependencies`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._