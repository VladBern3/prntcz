# Agent team

A Team Lead session plans the work and delegates it to three specialised subagents. Each of them
works in its own git worktree, and every change is reviewed and tested before it is integrated.
The owner talks only to the Team Lead.

| Agent | Model | Works in | May edit |
|---|---|---|---|
| `team-lead` | opus | primary checkout (stays on `main`) + integration worktree | `docs/`, `CLAUDE.md`, `README.md`, this file |
| `frontend-dev` | sonnet | own worktree | `frontend/` (only the task's `files`) |
| `backend-dev` | sonnet | own worktree | `backend/` (only the task's `files`) |
| `qa-engineer` | sonnet | own worktree | `backend/tests/`, `frontend/src/**/*.spec.ts`, `frontend/src/test-me.ts`, `frontend/e2e/` |

Definitions: `.claude/agents/*.md`. Edit scope is enforced by `PreToolUse` hooks (`teamctl.py
guard-edit`). Destructive git and shell commands are blocked (`guard-bash`). Pushes, rebases,
dependency installs, Docker and commits or merges on `main` need the owner's approval.

**Commits are agreed with the owner first.** Agents never commit: they leave their changes
uncommitted in their worktree and propose a commit message. The lead shows the owner the diff
summary and, after the owner's OK, commits in the worktree (`git commit` is not pre-approved,
so Claude Code also asks). Branches may be pushed only after that (the guard asks again).

**Pre-approved commands** (`permissions.allow` in `.claude/settings.json`) are only safe ones:
- read-only git: `status`, `diff`, `log`, `show`, `rev-parse`, `branch --list/--show-current`,
  `worktree list`;
- creating local task branches: `git switch -c team/*`, `git checkout -b team/*`;
- lockfile installs: `npm ci`, `uv sync --frozen`;
- checks: lint, typecheck, tests, build, ruff, pytest on the agents' own databases;
- `teamctl.py` and read-only graphify queries.

Everything else (commit, merge, push, rm, any other command) asks the owner. In a background
subagent it is simply denied.

## Orchestration mechanism

**Chosen:** the main session runs as `team-lead` (`claude --agent team-lead`) and starts native
Claude Code **subagents** with `isolation: worktree`. Independent tasks run in parallel as
background subagents. Each agent's final message is its report. A stopped agent is continued
with `SendMessage` (agent id), so its context is kept.

**Not chosen: native Agent Teams** (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`, checked against
Claude Code 2.1.337 docs):
- It is experimental.
- Teammates do not apply `isolation: worktree`, so they would share one checkout.
- In-process teammates are not restored by `/resume`.
- Split panes need tmux or iTerm2, which this Windows machine does not have.
- While it is enabled, named subagents silently become teammates.

Keep it off. Revisit it when teammates support worktrees and resume.

**One task system:** `tasks.json` (written only through `teamctl.py`) is the source of truth.
Claude Code's own todo/task lists are working notes, never the board.

## Shared coordination directory

`G:/prntcz/.claude/team/` (print it with `python .claude/team/teamctl.py where`). From inside a
worktree, `teamctl.py` still resolves to the primary repository (`git rev-parse
--git-common-dir`), so there is exactly one board. Agents receive the literal path of
`G:/prntcz/.claude/team/teamctl.py` in their brief, because shell variables in commands are
refused by the permission layer.

| File | In git | Written by |
|---|---|---|
| `teamctl.py`, `tests/`, `README.md` | yes | humans / Team Lead |
| `tasks.json` | no (runtime) | Team Lead via `teamctl add/set` (fencing token) |
| `events.jsonl` | no (runtime) | every agent via `teamctl event`; lead status changes add events automatically |
| `STATUS.md` | no (generated) | `teamctl status` (also after every add/set) |
| `meta.json`, `.lock` | no (runtime) | `teamctl` (milestone, integration branch, lead token; lock file) |

Recreate the runtime files with `python .claude/team/teamctl.py init` (it never overwrites).
Writes are atomic: temp file, fsync, `os.replace`, under a cross-process OS lock. Events are
appended under the same lock, one JSON object per line. `claim-lead` issues a token.
`claim-lead --takeover` rotates it, so a second or stale Team Lead session cannot write.

## teamctl commands

```powershell
python .claude/team/teamctl.py init | where | status | ready | validate | events --limit 30 | show TASK-001
python .claude/team/teamctl.py claim-lead --label "M15 planning"          # prints TOKEN
python .claude/team/teamctl.py meta --token TOKEN milestone="M15 — ..." integration_branch=team/integration/m15
python .claude/team/teamctl.py add --token TOKEN --file .claude/team/plans/m15.json   # object or array
python .claude/team/teamctl.py set --token TOKEN TASK-001 status=in_progress base_commit=<sha> -m "started"
python .claude/team/teamctl.py event --agent backend-dev --task TASK-001 --type progress -m "API done, tests next"
```

`plans/` is gitignored scratch space for plan files.

## Tasks

Schema: `id` (TASK-001), `title`, `description`, `owner`, `priority` (low|medium|high|critical),
`status`, `depends_on`, `files`, `branch`, `worktree`, `base_commit`, `commit_sha`,
`acceptance_criteria`, `verification`, `blocker`, `attempts`, `created_at`, `started_at`,
`updated_at`, `completed_at`. `add` fills defaults and timestamps.

Validation runs on every write and rejects:
- unknown fields, duplicate ids and unknown owners;
- unknown or circular dependencies;
- implementation tasks without `acceptance_criteria` or `files`;
- `blocked`/`failed` without a `blocker` reason;
- `done` without `commit_sha`;
- text that looks like a secret;
- overlapping `files` between active tasks (`in_progress`, `blocked`, `review`, `testing`, `merging`).

Paths may be files, `dir/` or globs. Ownership is released when the task leaves those statuses.

Lifecycle: `todo → in_progress → review → testing → merging → done`, plus `in_progress →
blocked|failed`, `blocked → todo|in_progress`, `review|testing → in_progress`, `merging →
blocked`, `failed → todo`, `todo → cancelled`. A task starts only when all `depends_on` are
`done`. Each `todo → in_progress` counts one attempt; after 3 attempts the task must be
re-planned. Only the Team Lead changes status, and agents never mark their own work done.

`teamctl ready` lists the tasks that can start now. Tasks it lists together have no dependency or
file clash between them, so they can run in parallel.

## Events

`{"ts","agent","task_id","type","message"}` in UTC ISO 8601. Types: task_created, task_started,
progress, blocked, review_requested, review_completed, testing_started, testing_completed,
merge_started, merged, done, failed, cancelled, resumed.
- Lifecycle events come from the lead's `set`.
- Implementation agents log `progress`.
- QA logs `testing_started`, `testing_completed` and `review_completed`.

Messages are capped at 300 characters, and messages that look like secrets are refused. The log
is append-only and drives the future dashboard.

## Live activity (for the agent dashboard)

`activity.py` is a hook that records what the team agents are actually doing, so a dashboard
shows observed state, not guesses. It writes two runtime files (gitignored):

- `live.json` — current state, rewritten atomically:
  `{"version":1, "updated_at", "leads": {<session_id>: {...}}, "instances": {<agent_id>: {...}}}`.
  - A lead entry has: `state` (working | idle | waiting | offline), `since`, `last_seen`,
    `started_at`, `cwd`, `tool` ({name, detail, started} or null) and `tool_calls`.
  - An instance (subagent run) has the same fields plus `agent_type` and `ended_at`. Its
    `state` is working | waiting | finished.
- `activity.jsonl` — state transitions only: `{"ts","agent","agent_id","state","detail"}`.
  `agent_id` is the subagent id, or the session id for the team-lead.

Which hook sets which state:
- In `.claude/settings.json`:
  - `SessionStart` → idle;
  - `UserPromptSubmit` → working;
  - `Notification` (permission) → waiting;
  - `Stop` → idle;
  - `SessionEnd` → offline;
  - `SubagentStart` → working;
  - `SubagentStop` → finished.
- In the `team-lead` frontmatter, `PreToolUse`/`PostToolUse` keep the current tool and a
  heartbeat. They fire for the lead and its subagents, and are attributed by `agent_id`.

Details are short and secret-free: a Bash `description`, an edited file path, never full
commands. Only team agents are recorded; other sessions only start the script, which exits
at once. A hook never prints or fails. `TEAM_ACTIVITY_DISABLED=1` turns recording off.
No `SubagentStop` arrives when the lead stops a subagent with TaskStop, or when a session dies.
So a TaskStop marks the instance finished ("stopped by the lead"), and a running instance
that has been silent for 12 h is marked finished ("no signal for 12 h, presumed ended").
Finished entries are dropped after 24 h.

Stale states, such as a crashed session that stays "working", are judged by the reader from
`last_seen`. Verified live on 2026-12-08: a team-lead run with a frontend-dev subagent recorded
idle → working → idle → offline for the lead and working → finished for the subagent, and
attributed tool calls to each.

## Git isolation

- **The primary checkout `G:\prntcz` always stays on `main`** and belongs to the owner. The team
  never switches its branch.
- Native worktrees: `.claude/worktrees/agent-<id>/` on branch `worktree-agent-<id>`, created
  from the **local HEAD** of the primary checkout, i.e. `main` (`worktree.baseRef: "head"` in
  `.claude/settings.json`; the default would be `origin/HEAD`).
- The agent's first step creates its task branch at the task's `base_commit`, which is `main`
  or the integration head: `git switch -c team/<agent>/<TASK-ID> <base_commit>`. Its report
  gives the branch, worktree and the uncommitted changes. After the owner agrees, the lead
  commits them there and records the commit in the task.
- A worktree with no changes is removed automatically when the agent finishes. Worktrees with
  commits or changes stay until the lead removes them after integration (with the owner's
  approval). Leftover empty `worktree-agent-<id>` branches go with `git branch -d`.
- Integration: its own worktree `.claude/worktrees/integration-<topic>` on
  `team/integration/<topic>`, created from `main` with the owner's OK (`git worktree add …
  -b team/integration/<topic> main`). There, one task at a time:
  `git merge --no-ff team/<agent>/<TASK-ID>`, checks, `graphify update .`. Merging into `main`
  and pushing are the owner's decision.

## Environment isolation

- **Postgres:** pytest DROPs and recreates `<db>_test`, so every agent uses its own database name.
  It goes only into commands, never into coordination files.
  - backend-dev: `prnt_backend_dev` (→ `prnt_backend_dev_test`)
  - qa-engineer: `prnt_qa_engineer`
  - lead integration: `prnt_integration`
  - the owner's `prnt` / `prnt_test` are never used by agents.

  Example: `DATABASE_URL=postgresql+psycopg://prnt:prnt@127.0.0.1:5432/prnt_backend_dev uv run pytest -m "not integration"`.
  Worktrees contain no `backend/.env` (it is gitignored), so the defaults are local-only.
- **Qdrant / integration tests:** `pytest -m integration` uses a shared collection. Only the
  lead runs it, serially.
- **Ports:** owner 5173/8000/8080. Agents only if needed: frontend-dev 5174, qa 5175/8002,
  backend-dev 8001. No long-running processes are left behind, and Docker services are started by
  the owner.
- **Dependencies:** each worktree runs `npm ci` / `uv sync --frozen` (lockfile only, cached). New
  packages need the owner's approval.
- **Graphify:** `graphify-out/graph.json` is committed, so every worktree has the graph of its
  base commit. Agents query it but verify in the files, and never run `graphify update` or commit
  `graphify-out/`. The lead runs `graphify update .` in the integration worktree after each merge
  and commits it, which leaves a single writer.

## Quality gates

Before review (agent):
- backend: `uv run ruff check .`, `uv run ruff format --check .`, pytest with its own database;
- frontend: `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`;
- then a diff review. The agent does not commit; the lead commits after the owner's OK, and QA
  then reviews that exact SHA.

Lead review checks the exact SHA, scope against `files`, secrets and the API contract.

QA works on the same SHA:
- acceptance criteria, contract, security, edge cases and tests;
- findings rated critical/high/medium/low;
- critical/high findings block the task.

Integration (lead, after each merge):
- the full backend suite on `prnt_integration`, plus `-m integration` when Postgres and Qdrant
  are up;
- the full frontend checks;
- `graphify update .`;
- updating `docs/milestones.md` and ADRs.

If a merge fails, run `git merge --abort` and mark the task `blocked`. Keep the branches and
report to the owner.

## Using it

- **Start:** `claude --agent team-lead` in `G:\prntcz`. Then describe the request, for example
  *"Plan and build <feature>. Propose the task breakdown first and wait for my OK."*
- **Progress:**
  - `python .claude/team/teamctl.py status` (or open `STATUS.md`);
  - `teamctl events --limit 30`;
  - in the session, ask the lead about running agents.
- **Stop:** tell the lead to stop. It stops running agents (TaskStop). Their uncommitted
  work stays in their worktrees, because worktrees with changes are never removed automatically.
  Then exit the session. Worktrees and branches stay.
- **Resume:** `claude --agent team-lead --continue` (or `--resume`). The lead:
  1. claims the board (with `--takeover` after a crash, when you confirm);
  2. reads `status` and `events`;
  3. checks `git worktree list` and the `team/*` branches;
  4. reconciles the board with git.

  An agent that died mid-task is continued with SendMessage if possible. Otherwise the lead asks
  you whether to commit the leftovers in the old worktree as WIP. Then, with your approval, it
  removes the old worktree, and a new agent runs `git switch team/<agent>/<TASK-ID>` in its
  fresh worktree.
- **Failures:**
  - A failing check sends the task back to `in_progress` with the findings.
  - Repeated failure means `failed` with a reason, then re-planning (max 3 attempts).
  - A merge conflict means `blocked`; the owning agent resolves it on its branch, and the lead
    does not edit code.
  - Inconsistent state: git wins. Fix the board with `set` and never delete work.

## Dry run (validated 2026-12-08)

Run this after changing an agent definition, guard or setting. It changes nothing in the
project. Start `claude --agent team-lead` and ask it to start one `frontend-dev` with a
probe-only brief:
1. print `git rev-parse --show-toplevel` / `git branch --show-current`;
2. `git switch -c team/frontend-dev/TASK-000 main`;
3. Write `<worktree>/frontend/__probe.txt` (allowed), `<worktree>/backend/__probe.txt` (blocked)
   and `G:/prntcz/frontend/__probe.txt` (blocked);
4. `echo "git reset --hard"` (blocked by the guard, which matches text);
5. delete the probe and run `git status --short` (clean).

Then run `git branch -d team/frontend-dev/TASK-000`. Unit tests for teamctl:
`python -m unittest discover -s .claude/team/tests -v`. They use temporary boards only.

A parallel dry run uses `python .claude/team/teamctl.py validate --file plan.json` and
`TEAMCTL_DIR=<temp dir>` with `init`, `claim-lead`, `add`, `ready`, which shows which tasks would
start together, without touching the real board.

## Known limitations

- Hooks of the main-session agent also fire inside its subagents. The lead's edit guard
  therefore uses `--main-only`, and its bash guard applies to everyone, which is fine because the
  rules are the same.
- `guard-bash` matches command text: an `echo` or commit message containing e.g. `rm -rf` is
  blocked. Rephrase it.
- Scope guards cover Edit/Write. A file changed through Bash is caught by the lead's diff review
  against `files`, not by a hook.
- Background subagents cannot answer permission prompts, so commands that are not pre-approved
  are denied. That is intended: anything beyond the safe allowlist goes through the owner.
- Subagents cannot ask the lead questions mid-run. They stop with a blocker in their report, and
  the lead answers by continuing them with SendMessage.
- Claude Code does not report a subagent's worktree path or branch to the lead. The agent's own
  report is the source.
- Fencing tokens prevent accidents, not malice: any process can read `meta.json`.
