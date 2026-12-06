# Graph Report - prntcz  (2026-12-06)

## Corpus Check
- 84 files · ~18,996 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 7, .example 1, .ini 1)

## Summary
- 759 nodes · 1450 edges · 40 communities (27 shown, 13 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 60 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c920e8ce`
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
- scripts
- tsconfig.json
- CLAUDE.md
- .claude/CLAUDE.md
- evals/README.md
- knowledge/README.md
- prnt-backend
- services/identity.py
- services/assets.py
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
- eslint.config.js
- vite.config.ts
- LocalStorage

## God Nodes (most connected - your core abstractions)
1. `Principal` - 29 edges
2. `get_settings()` - 26 edges
3. `Base` - 17 edges
4. `post()` - 17 edges
5. `compilerOptions` - 15 edges
6. `get()` - 13 edges
7. `User` - 13 edges
8. `DesignOut` - 13 edges
9. `create_asset()` - 13 edges
10. `login()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `Consequences` --references--> `placement_fits()`  [EXTRACTED]
  docs/adr/0002-designer-canvas-konva.md → backend/app/services/designs.py
- `_me()` --uses--> `Principal`  [INFERRED]
  backend/app/api/auth.py → backend/app/core/authz.py
- `optional_principal()` --uses--> `Principal`  [INFERRED]
  backend/app/api/deps.py → backend/app/core/authz.py
- `current_principal()` --uses--> `Principal`  [INFERRED]
  backend/app/api/deps.py → backend/app/core/authz.py
- `admin_principal()` --uses--> `Principal`  [INFERRED]
  backend/app/api/deps.py → backend/app/core/authz.py

## Import Cycles
- None detected.

## Communities (40 total, 13 thin omitted)

### Community 0 - "get_settings"
Cohesion: 0.06
Nodes (25): AssetOut, content(), upload(), Credentials, ensure_guest_session(), login(), logout(), Me (+17 more)

### Community 1 - "conftest.py"
Cohesion: 0.07
Nodes (21): get_engine(), get_session(), _session_factory(), create_app(), admin(), app(), db(), guest() (+13 more)

### Community 2 - "package.json"
Cohesion: 0.12
Nodes (21): konva@^10.13.0, devDependencies, eslint@^10.16.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @types/node@^26.6.6, typescript@~6.0.3, vue-tsc@^3.3.14 (+13 more)

### Community 3 - "backend"
Cohesion: 0.05
Nodes (41): defaults, env, runs-on, services, steps, run, DATABASE_URL, POSTGRES_DB (+33 more)

### Community 4 - "LoginView.vue"
Cohesion: 0.10
Nodes (24): dependencies, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, locales, session, { t, locale } (+16 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.07
Nodes (28): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP (+20 more)

### Community 6 - "Milestone checklist"
Cohesion: 0.07
Nodes (27): ADR 0001 — Stack and milestone order, Consequences, Context, Decisions, Milestone order (AI-first, replaces plan §7 ordering), Readiness policy, Acceptance tests, Assumptions (synthetic until the owner decides) (+19 more)

### Community 7 - "postgres"
Cohesion: 0.05
Nodes (40): build, command, depends_on, environment, ports, volumes, postgres, qdrant (+32 more)

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "models/__init__.py"
Cohesion: 0.06
Nodes (14): Base, PrintArea, Product, Variant, Asset, Design, Feedback, OwnedMixin (+6 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "services/designs.py"
Cohesion: 0.09
Nodes (31): create(), get(), _invalid(), list_mine(), update(), ensure_owner(), is_owner(), not_found() (+23 more)

### Community 12 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, lint, preview, test, typecheck

### Community 22 - "services/identity.py"
Cohesion: 0.13
Nodes (16): main(), hash_password(), hash_token(), new_session_token(), verify_password(), User, create_session(), EmailTakenError (+8 more)

### Community 23 - "services/assets.py"
Cohesion: 0.12
Nodes (17): AssetRejectedError, clean_filename(), create_asset(), sanitize_image(), SanitizedImage, png_bytes(), post(), test_decompression_bomb_is_rejected() (+9 more)

### Community 24 - "services/catalog.py"
Cohesion: 0.19
Nodes (17): get_product(), list_products(), patch_product(), patch_variant(), AdminProductPatch, AdminVariantPatch, PrintAreaOut, ProductOut (+9 more)

### Community 25 - "DesignerView.vue"
Cohesion: 0.08
Nodes (25): initialPlacement(), applyDesign(), area, areaCode, areaPlacements, busy, colorHex, colors (+17 more)

### Community 26 - "DesignerCanvas.vue"
Cohesion: 0.17
Nodes (16): Placement, PrintArea, areaRect(), container, emit, image(), images, props (+8 more)

### Community 29 - "test_designs.py"
Cohesion: 0.29
Nodes (13): create(), doc(), _p(), test_create_get_update_flow(), test_extra_fields_rejected(), test_foreign_asset_is_rejected(), test_invalid_placements(), test_other_session_gets_404() (+5 more)

### Community 30 - "ApiStatus.spec.ts"
Cohesion: 0.22
Nodes (5): vitest@^5.1.2, @vue/test-utils@^2.6.0, i18n, vitest, @vue/test-utils

### Community 31 - "FeedbackView.vue"
Cohesion: 0.24
Nodes (8): api(), ApiError, Options, consentNeedsPhone, form, state, submit(), { t }

### Community 32 - "submit"
Cohesion: 0.22
Nodes (3): FeedbackAck, FeedbackIn, submit()

### Community 33 - "ApiStatus.vue"
Cohesion: 0.24
Nodes (8): ComponentState, fetchReadiness(), OverallState, Readiness, badge, controller, state, { t }

### Community 34 - "CatalogView.vue"
Cohesion: 0.24
Nodes (7): Product, formatPrice(), useLocalized(), failed, loc, products, { t, locale }

### Community 35 - "types.ts"
Cohesion: 0.25
Nodes (7): Asset, Design, DesignDocument, FieldError, Me, Role, Variant

### Community 36 - "eslint.config.js"
Cohesion: 0.29
Nodes (6): @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, typescript-eslint@^8.74.0, @eslint/js, eslint-plugin-vue, typescript-eslint

### Community 37 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^8.4.0, @vitejs/plugin-vue@^6.0.11, @tailwindcss/vite, vite, @vitejs/plugin-vue

## Knowledge Gaps
- **2 isolated node(s):** `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 339 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `get_settings` to `models/__init__.py`, `services/identity.py`, `conftest.py`, `services/assets.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Principal` (e.g. with `_me()` and `admin_principal()`) actually correct?**
  _`Principal` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `get_settings` be split into smaller, more focused modules?**
  _Cohesion score 0.057297297297297295 - nodes in this community are weakly interconnected._
- **Why does `Principal` connect `services/designs.py` to `get_settings`, `models/__init__.py`, `services/identity.py`, `services/assets.py`, `services/catalog.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06956521739130435 - nodes in this community are weakly interconnected._
- **Why does `vue` connect `LoginView.vue` to `ApiStatus.vue`, `package.json`, `CatalogView.vue`, `DesignerView.vue`, `DesignerCanvas.vue`, `FeedbackView.vue`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._