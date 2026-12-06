# Graph Report - prntcz  (2026-12-06)

## Corpus Check
- 41 files · ~7,561 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 7, .example 1, .ini 1)

## Summary
- 339 nodes · 417 edges · 22 communities (13 shown, 9 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d73bc00e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- health.py
- test_health.py
- package.json
- backend
- ApiStatus.vue
- 7. Implementation milestones
- Milestone checklist
- postgres
- compilerOptions
- environment
- compilerOptions
- postgres
- scripts
- tsconfig.json
- CLAUDE.md
- .claude/CLAUDE.md
- evals/README.md
- knowledge/README.md
- prnt-backend

## God Nodes (most connected - your core abstractions)
1. `compilerOptions` - 15 edges
2. `get_settings()` - 10 edges
3. `PRNT.CZ — Product and Engineering Development Plan` - 10 edges
4. `7. Implementation milestones` - 10 edges
5. `Milestone checklist` - 10 edges
6. `create_app()` - 9 edges
7. `6. AI agent design` - 9 edges
8. `compilerOptions` - 8 edges
9. `scripts` - 7 edges
10. `backend` - 6 edges

## Surprising Connections (you probably didn't know these)
- `create_app()` --calls--> `get_settings()`  [EXTRACTED]
  backend/app/main.py → backend/app/core/config.py
- `create_app()` --uses--> `RequestIdMiddleware`  [INFERRED]
  backend/app/main.py → backend/app/core/request_id.py
- `_make()` --calls--> `create_app()`  [EXTRACTED]
  backend/tests/test_health.py → backend/app/main.py
- `test_ready_against_real_services()` --calls--> `create_app()`  [EXTRACTED]
  backend/tests/test_integration_infra.py → backend/app/main.py
- `check_database()` --calls--> `get_engine()`  [EXTRACTED]
  backend/app/api/health.py → backend/app/db.py

## Import Cycles
- None detected.

## Communities (22 total, 9 thin omitted)

### Community 0 - "health.py"
Cohesion: 0.07
Nodes (11): check_database(), check_qdrant(), get_checks(), liveness(), readiness(), get_settings(), Settings, Base (+3 more)

### Community 1 - "test_health.py"
Cohesion: 0.08
Nodes (11): RequestIdMiddleware, create_app(), _fail(), make_client(), _make(), _ok(), test_database_outage_is_not_ready(), test_error_details_are_not_leaked() (+3 more)

### Community 2 - "package.json"
Cohesion: 0.08
Nodes (35): devDependencies, eslint@^10.16.0, @eslint/js@^10.0.1, eslint-plugin-vue@^10.13.0, jsdom@^29.1.1, tailwindcss@^4.3.5, @tailwindcss/vite@^4.3.5, @types/node@^26.6.6 (+27 more)

### Community 3 - "backend"
Cohesion: 0.07
Nodes (33): defaults, env, runs-on, services, steps, run, DATABASE_URL, QDRANT_URL (+25 more)

### Community 4 - "ApiStatus.vue"
Cohesion: 0.09
Nodes (22): dependencies, pinia@^4.1.0, vue@^3.5.46, vue-i18n@^11.4.26, vue-router@^5.6.1, ComponentState, fetchReadiness(), OverallState (+14 more)

### Community 5 - "7. Implementation milestones"
Cohesion: 0.07
Nodes (28): 1. Mission and scope, 2. Instructions for Claude Code, 3. Proposed stack, 4. Architecture, 5. Business domain and API, 6.1 System prompt, 6.2 RAG with Qdrant, 6.3 Tool calling and MCP (+20 more)

### Community 6 - "Milestone checklist"
Cohesion: 0.08
Nodes (22): ADR 0001 — Stack and milestone order, Consequences, Context, Decisions, Milestone order (AI-first, replaces plan §7 ordering), Readiness policy, Known limitations / open business decisions, M0 — Foundation ✅ (+14 more)

### Community 7 - "postgres"
Cohesion: 0.10
Nodes (23): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, name (+15 more)

### Community 8 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 9 - "environment"
Cohesion: 0.14
Nodes (14): build, depends_on, environment, ports, postgres, qdrant, CORS_ORIGINS, DATABASE_URL (+6 more)

### Community 10 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowArbitraryExtensions, erasableSyntaxOnly, noFallthroughCasesInSwitch, noUnusedLocals, noUnusedParameters, tsBuildInfoFile, types (+3 more)

### Community 11 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, env, image, options, ports, postgres

### Community 12 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, lint, preview, test, typecheck

## Knowledge Gaps
- **2 isolated node(s):** `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 188 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PRNT.CZ — Product and Engineering Development Plan` connect `7. Implementation milestones` to `Milestone checklist`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **What connects `prnt-backend`, `@vue/tsconfig/tsconfig.dom.json` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `health.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0696969696969697 - nodes in this community are weakly interconnected._
- **Why does `vue-i18n` connect `ApiStatus.vue` to `package.json`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Should `test_health.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07539118065433854 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.07965860597439545 - nodes in this community are weakly interconnected._
- **Should `backend` be split into smaller, more focused modules?**
  _Cohesion score 0.0659536541889483 - nodes in this community are weakly interconnected._