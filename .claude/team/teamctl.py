#!/usr/bin/env python3
"""teamctl - coordination utility for the prnt.cz agent team (stdlib only).

One canonical state for the whole team lives in the PRIMARY repository's `.claude/team/`,
even when this script is called from inside a git worktree (resolved via
`git rev-parse --git-common-dir`). Override with TEAMCTL_DIR (used by the tests).

Runtime files (gitignored, recreated by `init`):
  tasks.json    canonical task list (JSON array). Only the Team Lead writes it (fencing token).
  events.jsonl  append-only event log; every agent appends through `event`.
  STATUS.md     generated view of tasks.json + recent events (never edit by hand).
  meta.json     milestone, integration branch, lead token.
  .lock         cross-process lock file (byte-range lock, released when the process dies).

Usage: python teamctl.py <command> [...]; run `python teamctl.py -h` for the list.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

AGENTS = ("team-lead", "frontend-dev", "backend-dev", "qa-engineer")
EVENT_AGENTS = (*AGENTS, "owner")
PRIORITIES = ("low", "medium", "high", "critical")
STATUSES = (
    "todo",
    "in_progress",
    "blocked",
    "review",
    "testing",
    "merging",
    "done",
    "failed",
    "cancelled",
)
ACTIVE = ("in_progress", "blocked", "review", "testing", "merging")  # hold file ownership
TERMINAL = ("done", "cancelled")
TRANSITIONS = {
    "todo": {"in_progress", "cancelled"},
    "in_progress": {"review", "blocked", "failed"},
    "blocked": {"todo", "in_progress"},
    "review": {"testing", "in_progress"},
    "testing": {"merging", "in_progress"},
    "merging": {"done", "blocked"},
    "failed": {"todo"},
    "done": set(),
    "cancelled": set(),
}
STATUS_EVENT = {
    "in_progress": "task_started",
    "blocked": "blocked",
    "review": "review_requested",
    "testing": "testing_started",
    "merging": "merge_started",
    "done": "done",
    "failed": "failed",
    "cancelled": "cancelled",
}
EVENT_TYPES = (
    "task_created",
    "task_started",
    "progress",
    "blocked",
    "review_requested",
    "review_completed",
    "testing_started",
    "testing_completed",
    "merge_started",
    "merged",
    "done",
    "failed",
    "cancelled",
    "resumed",
)
TASK_FIELDS = {
    "id": None,
    "title": None,
    "description": "",
    "owner": None,
    "priority": "medium",
    "status": "todo",
    "depends_on": [],
    "files": [],
    "branch": None,
    "worktree": None,
    "base_commit": None,
    "commit_sha": None,
    "acceptance_criteria": [],
    "verification": [],
    "blocker": None,
    "attempts": 0,
    "created_at": None,
    "started_at": None,
    "updated_at": None,
    "completed_at": None,
}
TASK_ID = re.compile(r"^TASK-\d{3,}$")
MAX_ATTEMPTS = 3
MAX_MESSAGE = 300
# Refuse obvious secrets in coordination files (keys, tokens, passwords, connection strings).
SECRET = re.compile(
    r"(sk-ant-|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*KEY"
    r"|(?:password|passwd|secret|api[_-]?key|token)\s*[=:]\s*\S{6,}|://[^/\s:]+:[^@\s]+@)",
    re.IGNORECASE,
)


class TeamError(Exception):
    pass


# --------------------------------------------------------------------------- paths


def repo_root() -> Path:
    """Root of the primary working tree (not of the current worktree)."""
    here = Path(__file__).resolve().parent
    try:
        out = subprocess.run(  # noqa: S603
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],  # noqa: S607
            cwd=here,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return Path(out).parent
    except (OSError, subprocess.CalledProcessError):
        return here.parent.parent


def team_dir() -> Path:
    env = os.environ.get("TEAMCTL_DIR")
    return Path(env).resolve() if env else repo_root() / ".claude" / "team"


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# --------------------------------------------------------------------------- locking / io


@contextmanager
def locked(timeout: float = 30.0):
    """Exclusive cross-process lock on <team>/.lock (OS byte-range lock, dies with the process)."""
    path = team_dir() / ".lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    deadline = time.monotonic() + timeout
    try:
        while True:
            try:
                if os.name == "nt":
                    import msvcrt

                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise TeamError("timed out waiting for the team lock") from None
                time.sleep(0.02)
        try:
            yield
        finally:
            if os.name == "nt":
                import msvcrt

                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def atomic_write(path: Path, text: str) -> None:
    """Write to a temp file in the same directory, fsync, then os.replace (atomic)."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        for attempt in range(50):  # Windows: a reader may hold the target open for a moment
            try:
                os.replace(tmp, path)
                return
            except PermissionError:
                if attempt == 49:
                    raise
                time.sleep(0.02)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def read_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8") or "null") or default


def load_tasks() -> list[dict]:
    tasks = read_json(team_dir() / "tasks.json", [])
    if not isinstance(tasks, list):
        raise TeamError("tasks.json must be a JSON array")
    return tasks


def save_tasks(tasks: list[dict]) -> None:
    problems = validate(tasks)
    if problems:
        raise TeamError("refusing to write invalid task state:\n  " + "\n  ".join(problems))
    atomic_write(team_dir() / "tasks.json", json.dumps(tasks, indent=2, ensure_ascii=False) + "\n")


def load_meta() -> dict:
    return read_json(team_dir() / "meta.json", {})


def save_meta(meta: dict) -> None:
    atomic_write(team_dir() / "meta.json", json.dumps(meta, indent=2, ensure_ascii=False) + "\n")


def require_lead(token: str | None) -> None:
    """Fencing token: only the session that ran `claim-lead` last may change tasks.json."""
    expected = load_meta().get("lead_token")
    if not expected:
        raise TeamError("no Team Lead has claimed the board: run `claim-lead` first")
    if not token or not secrets.compare_digest(token, expected):
        raise TeamError(
            "lead token mismatch: another Team Lead session claimed the board "
            "(or you are not the Team Lead). Re-read the state before acting."
        )


# --------------------------------------------------------------------------- events


def check_text(text: str, what: str) -> str:
    text = " ".join(str(text).split())
    if SECRET.search(text):
        raise TeamError(f"{what} looks like it contains a secret; rephrase without it")
    return text


def append_event(agent: str, task_id: str | None, type_: str, message: str) -> dict:
    if agent not in EVENT_AGENTS:
        raise TeamError(f"unknown agent {agent!r}; expected one of {', '.join(EVENT_AGENTS)}")
    if type_ not in EVENT_TYPES:
        raise TeamError(f"unknown event type {type_!r}; expected one of {', '.join(EVENT_TYPES)}")
    if task_id is not None and not TASK_ID.match(task_id):
        raise TeamError(f"bad task id {task_id!r} (expected TASK-001 style or none)")
    message = check_text(message, "message")
    if not message:
        raise TeamError("message is required")
    if len(message) > MAX_MESSAGE:
        message = message[: MAX_MESSAGE - 1] + "…"
    event = {"ts": now(), "agent": agent, "task_id": task_id, "type": type_, "message": message}
    line = json.dumps(event, ensure_ascii=False) + "\n"
    with locked():
        with open(team_dir() / "events.jsonl", "a", encoding="utf-8", newline="\n") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
    return event


def read_events(limit: int | None = None) -> list[dict]:
    path = team_dir() / "events.jsonl"
    if not path.exists():
        return []
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                events.append(
                    {
                        "ts": "?",
                        "agent": "?",
                        "task_id": None,
                        "type": "corrupt",
                        "message": line[:80],
                    }
                )
    return events[-limit:] if limit else events


# --------------------------------------------------------------------------- validation


def norm_path(p: str) -> str:
    p = p.replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return str(PurePosixPath(p)) + ("/" if p.endswith("/") else "")


def _static_prefix(p: str) -> str:
    cut = min([i for i in (p.find(c) for c in "*?[") if i >= 0], default=len(p))
    return p[:cut]


def paths_overlap(a: str, b: str) -> bool:
    """True when two ownership entries (file, dir/ or glob) can touch the same file."""
    a, b = norm_path(a), norm_path(b)
    if a == b or fnmatch.fnmatch(a, b) or fnmatch.fnmatch(b, a):
        return True
    pa, pb = _static_prefix(a), _static_prefix(b)
    glob_a, glob_b = pa != a, pb != b
    dir_a, dir_b = a.endswith("/") or glob_a, b.endswith("/") or glob_b
    pa_dir = pa if a.endswith("/") or glob_a else a
    pb_dir = pb if b.endswith("/") or glob_b else b

    def under(path: str, prefix: str) -> bool:
        if not prefix:
            return True
        if prefix.endswith("/") or "*" in prefix:
            return path.startswith(prefix)
        return path == prefix or path.startswith(prefix + "/")

    if dir_a and (under(b, pa_dir) or under(pb_dir, pa_dir)):
        return True
    if dir_b and (under(a, pb_dir) or under(pa_dir, pb_dir)):
        return True
    return False


def find_cycle(tasks: list[dict]) -> list[str] | None:
    graph = {t["id"]: list(t.get("depends_on") or []) for t in tasks if isinstance(t, dict)}
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(node: str) -> list[str] | None:
        state[node] = 1
        stack.append(node)
        for dep in graph.get(node, []):
            if state.get(dep) == 1:
                return stack[stack.index(dep) :] + [dep]
            if dep in graph and state.get(dep) is None:
                found = visit(dep)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None

    for node in graph:
        if state.get(node) is None:
            found = visit(node)
            if found:
                return found
    return None


def ownership_conflicts(tasks: list[dict], candidate: dict | None = None) -> list[str]:
    """Overlapping file ownership between active tasks (or between candidate and active ones)."""
    active = [t for t in tasks if t.get("status") in ACTIVE]
    problems = []
    pairs = (
        [(candidate, t) for t in active if t["id"] != candidate["id"]]
        if candidate
        else [(a, b) for i, a in enumerate(active) for b in active[i + 1 :]]
    )
    for a, b in pairs:
        for fa in a.get("files") or []:
            for fb in b.get("files") or []:
                if paths_overlap(fa, fb):
                    problems.append(f"{a['id']} and {b['id']} both own {fa!r} / {fb!r}")
    return problems


def validate(tasks: list[dict]) -> list[str]:
    problems: list[str] = []
    ids: set[str] = set()
    for i, t in enumerate(tasks):
        where = f"task #{i}"
        if not isinstance(t, dict):
            problems.append(f"{where}: not an object")
            continue
        unknown = set(t) - set(TASK_FIELDS)
        missing = set(TASK_FIELDS) - set(t)
        if unknown:
            problems.append(f"{where}: unknown fields {sorted(unknown)}")
        if missing:
            problems.append(f"{where}: missing fields {sorted(missing)}")
            continue
        tid = t["id"]
        where = tid if isinstance(tid, str) else where
        if not isinstance(tid, str) or not TASK_ID.match(tid):
            problems.append(f"{where}: id must look like TASK-001")
        elif tid in ids:
            problems.append(f"{where}: duplicate id")
        else:
            ids.add(tid)
        if not isinstance(t["title"], str) or not t["title"].strip():
            problems.append(f"{where}: title is required")
        if t["owner"] not in AGENTS:
            problems.append(f"{where}: owner must be one of {', '.join(AGENTS)}")
        if t["priority"] not in PRIORITIES:
            problems.append(f"{where}: priority must be one of {', '.join(PRIORITIES)}")
        if t["status"] not in STATUSES:
            problems.append(f"{where}: status must be one of {', '.join(STATUSES)}")
        for field in ("depends_on", "files", "acceptance_criteria", "verification"):
            value = t[field]
            if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
                problems.append(f"{where}: {field} must be a list of strings")
        if not isinstance(t["attempts"], int) or t["attempts"] < 0:
            problems.append(f"{where}: attempts must be a non-negative integer")
        if t["owner"] in ("frontend-dev", "backend-dev", "qa-engineer"):
            if not t["acceptance_criteria"]:
                problems.append(f"{where}: implementation tasks need acceptance_criteria")
            if not t["files"]:
                problems.append(f"{where}: implementation tasks need file ownership (files)")
        if t["status"] == "failed" and not t["blocker"]:
            problems.append(f"{where}: failed tasks need a reason in blocker")
        if t["status"] == "blocked" and not t["blocker"]:
            problems.append(f"{where}: blocked tasks need a reason in blocker")
        if t["status"] == "done" and not t["commit_sha"] and t["owner"] != "team-lead":
            problems.append(f"{where}: done tasks need commit_sha")
        for field in ("title", "description", "blocker"):
            if isinstance(t[field], str) and SECRET.search(t[field]):
                problems.append(f"{where}: {field} looks like it contains a secret")
    for t in tasks:
        if isinstance(t, dict) and isinstance(t.get("depends_on"), list):
            for dep in t["depends_on"]:
                if dep not in ids:
                    problems.append(f"{t.get('id')}: depends on unknown task {dep}")
                if dep == t.get("id"):
                    problems.append(f"{t.get('id')}: depends on itself")
    if not problems:
        cycle = find_cycle(tasks)
        if cycle:
            problems.append("circular dependency: " + " -> ".join(cycle))
        problems += ownership_conflicts(tasks)
    return problems


def deps_done(task: dict, by_id: dict[str, dict]) -> list[str]:
    return [d for d in task["depends_on"] if by_id.get(d, {}).get("status") != "done"]


# --------------------------------------------------------------------------- status view


def current_milestone(meta: dict) -> str:
    if meta.get("milestone"):
        return meta["milestone"]
    path = repo_root() / "docs" / "milestones.md"
    if path.exists():
        heads = re.findall(r"^## (M\d+.*)$", path.read_text(encoding="utf-8"), re.MULTILINE)
        if heads:
            return heads[-1].strip() + " (latest in docs/milestones.md)"
    return "not set"


def render_status() -> str:
    tasks, meta, events = load_tasks(), load_meta(), read_events(limit=15)
    by_status: dict[str, list[dict]] = {s: [] for s in STATUSES}
    for t in tasks:
        by_status.setdefault(t["status"], []).append(t)
    by_id = {t["id"]: t for t in tasks}

    def line(t: dict, extra: str = "") -> str:
        return f"- **{t['id']}** {t['title']} — `{t['owner']}`, {t['priority']}{extra}"

    out = [
        "# Team status",
        "",
        "> Generated by `teamctl.py status` from tasks.json and events.jsonl. Do not edit;",
        "> tasks.json is the source of truth.",
        "",
        f"- Last updated: {now()}",
        f"- Current milestone: {current_milestone(meta)}",
        f"- Integration branch: {meta.get('integration_branch') or 'not set'}",
        f"- Team Lead claimed: {meta.get('lead_claimed_at') or 'no'}",
        "",
        "## Active agents",
    ]
    active = [t for t in tasks if t["status"] in ACTIVE]
    owners = sorted({t["owner"] for t in active})
    out += [
        f"- `{o}`: " + ", ".join(f"{t['id']} ({t['status']})" for t in active if t["owner"] == o)
        for o in owners
    ] or ["- none"]
    sections = [
        ("In progress", "in_progress", lambda t: f" — branch `{t['branch'] or '?'}`"),
        (
            "Awaiting review / testing",
            ("review", "testing"),
            lambda t: f" — {t['status']}, commit `{(t['commit_sha'] or '?')[:10]}`",
        ),
        ("Blocked", "blocked", lambda t: f" — **{t['blocker']}**"),
        ("Failed", "failed", lambda t: f" — {t['blocker']} (attempts {t['attempts']})"),
        ("Integration (merging)", "merging", lambda t: f" — `{t['branch'] or '?'}`"),
    ]
    for title, statuses, extra in sections:
        statuses = (statuses,) if isinstance(statuses, str) else statuses
        items = [t for s in statuses for t in by_status.get(s, [])]
        out += ["", f"## {title}"] + ([line(t, extra(t)) for t in items] or ["- none"])
    upcoming = []
    for t in by_status["todo"]:
        waiting = deps_done(t, by_id)
        upcoming.append(line(t, f" — waits for {', '.join(waiting)}" if waiting else " — ready"))
    out += ["", "## Upcoming"] + (upcoming or ["- none"])
    done = sorted(by_status["done"], key=lambda t: t["completed_at"] or "", reverse=True)[:10]
    out += ["", "## Recently completed"] + (
        [line(t, f" — {t['completed_at']}, `{(t['commit_sha'] or '')[:10]}`") for t in done]
        or ["- none"]
    )
    out += ["", "## Latest activity"] + (
        [
            f"- {e['ts']} `{e['agent']}` {e['task_id'] or '-'} **{e['type']}**: {e['message']}"
            for e in reversed(events)
        ]
        or ["- none"]
    )
    return "\n".join(out) + "\n"


def write_status() -> str:
    text = render_status()
    atomic_write(team_dir() / "STATUS.md", text)
    return text


# --------------------------------------------------------------------------- hook guards

DESTRUCTIVE = [
    (r"\bgit\s+push\b[^|;&]*(\s--force\b|\s-f\b|--force-with-lease|\s\+\S)", "force push"),
    (r"\bgit\s+reset\s+[^|;&]*--hard\b", "git reset --hard"),
    (r"\bgit\s+clean\b[^|;&]*\s-[a-zA-Z]*f", "git clean -f"),
    (r"\bgit\s+(checkout|restore)\s+[^|;&]*(--\s|\s\.(\s|$))", "discarding changes"),
    (r"\bgit\s+branch\s+[^|;&]*-D\b", "git branch -D"),
    (r"\bgit\s+worktree\s+remove\b[^|;&]*--force", "git worktree remove --force"),
    (r"\bgit\s+stash\s+(drop|clear)\b", "dropping stashes"),
    (
        r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r|Remove-Item\b[^|;&]*-Recurse",
        "recursive delete",
    ),
    (r"\b(alembic\s+downgrade|DROP\s+(DATABASE|TABLE|SCHEMA))\b", "destructive database command"),
]
NEEDS_OWNER = [
    (r"\bgit\s+push\b", "git push"),
    (r"\bgit\s+rebase\b", "git rebase"),
    (r"\bgit\s+worktree\s+remove\b", "removing a worktree"),
    (r"\b(docker\s+compose|docker-compose)\s+(up|down|rm|run)\b", "starting/stopping services"),
    (
        r"\b(npm|pnpm|yarn)\s+(install|add|i)\s+\S|\buv\s+(add|remove)\b|\bpip\s+install\b",
        "installing dependencies",
    ),
]


def hook_input() -> dict:
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def git_out(cwd: Path, *args: str) -> str:
    try:
        return subprocess.run(  # noqa: S603
            ["git", *args],  # noqa: S607
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,  # noqa: S607
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def deny(reason: str) -> int:
    print(f"teamctl guard: blocked - {reason}", file=sys.stderr)
    return 2


def ask(reason: str) -> int:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": f"teamctl guard: owner approval needed - {reason}",
                }
            }
        )
    )
    return 0


def guard_edit(allow: list[str], require_worktree: bool, main_only: bool = False) -> int:
    """PreToolUse(Edit|Write|NotebookEdit): keep an agent inside its worktree and its scope.

    Hooks of a main-session agent (`claude --agent team-lead`) also fire for its subagents;
    with main_only the guard ignores calls made inside a subagent (they carry `agent_id`),
    which have their own guards.
    """
    data = hook_input()
    if main_only and data.get("agent_id"):
        return 0
    tool_input = data.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not raw:
        return 0
    cwd = Path(data.get("cwd") or os.getcwd())
    target = Path(raw)
    if not target.is_absolute():
        target = cwd / target
    target = target.resolve()
    probe = target.parent
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    top = git_out(probe, "rev-parse", "--show-toplevel")
    if not top:
        return deny(f"{raw} is outside any git repository")
    top_path = Path(top).resolve()
    main = repo_root().resolve()
    if require_worktree and top_path == main:
        return deny(
            "implementation happens in your isolated worktree, never in the primary checkout "
            f"({main}); you edited {target}"
        )
    rel = target.relative_to(top_path).as_posix()
    if rel.startswith(".claude/team/"):
        return deny("coordination files change only through teamctl.py")
    if allow and not any(
        fnmatch.fnmatch(rel, pat) or (pat.endswith("/") and rel.startswith(pat)) for pat in allow
    ):
        return deny(
            f"{rel} is outside your scope ({', '.join(allow)}). "
            "Ask the Team Lead for additional file ownership."
        )
    return 0


def guard_bash(main_only_for_owner: bool) -> int:
    """PreToolUse(Bash|PowerShell): block destructive commands, ask the owner for risky ones."""
    data = hook_input()
    cmd = (data.get("tool_input") or {}).get("command") or ""
    for pattern, what in DESTRUCTIVE:
        if re.search(pattern, cmd, re.IGNORECASE):
            return deny(f"{what} is not allowed for agents; ask the project owner")
    cwd = Path(data.get("cwd") or os.getcwd())
    branch = git_out(cwd, "rev-parse", "--abbrev-ref", "HEAD")
    if (
        main_only_for_owner
        and branch in ("main", "master")
        and re.search(r"\bgit\s+(commit|merge|cherry-pick|am|revert)\b", cmd)
    ):
        return ask(f"writing to {branch} (`{cmd[:80]}`)")
    for pattern, what in NEEDS_OWNER:
        if re.search(pattern, cmd, re.IGNORECASE):
            return ask(f"{what} (`{cmd[:80]}`)")
    return 0


# --------------------------------------------------------------------------- commands


def cmd_init(_: argparse.Namespace) -> None:
    d = team_dir()
    d.mkdir(parents=True, exist_ok=True)
    created = []
    for name, content in (("tasks.json", "[]\n"), ("events.jsonl", "")):
        if not (d / name).exists():
            atomic_write(d / name, content)
            created.append(name)
    if not (d / "STATUS.md").exists():
        write_status()
        created.append("STATUS.md")
    print(f"team dir: {d}")
    print("created: " + (", ".join(created) or "nothing (already initialised)"))


def cmd_where(_: argparse.Namespace) -> None:
    print(team_dir())


def cmd_claim_lead(args: argparse.Namespace) -> None:
    with locked():
        meta = load_meta()
        if meta.get("lead_token") and not args.takeover:
            raise TeamError(
                f"the board was claimed at {meta.get('lead_claimed_at')} "
                f"({meta.get('lead_label')}). "
                "If that session is gone, rerun with --takeover (its writes will then be refused)."
            )
        meta.update(
            lead_token=secrets.token_hex(8),
            lead_claimed_at=now(),
            lead_label=args.label or "team-lead",
        )
        save_meta(meta)
    append_event(
        "team-lead",
        None,
        "resumed" if args.takeover else "progress",
        f"Team Lead session claimed the board ({meta['lead_label']})",
    )
    print(meta["lead_token"])


def cmd_meta(args: argparse.Namespace) -> None:
    with locked():
        require_lead(args.token)
        meta = load_meta()
        for pair in args.pairs:
            key, _, value = pair.partition("=")
            if key not in ("milestone", "integration_branch", "integration_base"):
                raise TeamError(f"unknown meta key {key!r}")
            meta[key] = check_text(value, key) or None
        save_meta(meta)
    write_status()


def parse_value(key: str, value: str):
    if key in ("depends_on", "files", "acceptance_criteria", "verification"):
        value = value.strip()
        return json.loads(value) if value.startswith("[") else [v for v in value.split(",") if v]
    if key == "attempts":
        return int(value)
    return None if value in ("", "null") else value


def cmd_add(args: argparse.Namespace) -> None:
    spec = json.loads(Path(args.file).read_text(encoding="utf-8") if args.file else args.json)
    specs = spec if isinstance(spec, list) else [spec]
    with locked():
        require_lead(args.token)
        tasks = load_tasks()
        stamp = now()
        new = []
        for s in specs:
            if "status" in s and s["status"] != "todo":
                raise TeamError("new tasks start as todo")
            task = {**json.loads(json.dumps(TASK_FIELDS)), **s}
            task.update(
                status="todo",
                attempts=0,
                created_at=stamp,
                updated_at=stamp,
                started_at=None,
                completed_at=None,
            )
            tasks.append(task)
            new.append(task)
        save_tasks(tasks)
    for task in new:
        append_event("team-lead", task["id"], "task_created", f"{task['title']} -> {task['owner']}")
    write_status()
    print("added: " + ", ".join(t["id"] for t in new))


def cmd_set(args: argparse.Namespace) -> None:
    with locked():
        require_lead(args.token)
        tasks = load_tasks()
        by_id = {t["id"]: t for t in tasks}
        task = by_id.get(args.task_id)
        if not task:
            raise TeamError(f"unknown task {args.task_id}")
        old_status = task["status"]
        changes = {}
        for pair in args.pairs:
            key, _, value = pair.partition("=")
            if key not in TASK_FIELDS or key in (
                "id",
                "created_at",
                "started_at",
                "updated_at",
                "completed_at",
                "attempts",
            ):
                raise TeamError(f"field {key!r} cannot be set directly")
            changes[key] = parse_value(key, value)
        new_status = changes.get("status", old_status)
        if new_status != old_status:
            if new_status not in TRANSITIONS.get(old_status, set()):
                raise TeamError(f"{old_status} -> {new_status} is not an allowed transition")
            if new_status == "in_progress":
                waiting = deps_done(task, by_id)
                if waiting:
                    raise TeamError(f"dependencies not done: {', '.join(waiting)}")
                if old_status == "todo":
                    if task["attempts"] >= MAX_ATTEMPTS:
                        raise TeamError(
                            f"{task['id']} already had {task['attempts']} attempts; "
                            "re-plan it or ask the owner"
                        )
                    task["attempts"] += 1
                    task["started_at"] = task["started_at"] or now()
            if new_status in ("todo", "in_progress", "review", "testing", "merging"):
                changes.setdefault("blocker", None)
            if new_status == "done":
                task["completed_at"] = now()
        task.update(changes)
        if new_status in ACTIVE:
            conflicts = ownership_conflicts(tasks, task)
            if conflicts:
                raise TeamError("file ownership conflict:\n  " + "\n  ".join(conflicts))
        task["updated_at"] = now()
        save_tasks(tasks)
    if new_status != old_status:
        etype = STATUS_EVENT[new_status] if new_status in STATUS_EVENT else "progress"
        if old_status == "blocked" and new_status == "in_progress":
            etype = "resumed"
        message = args.message or f"{old_status} -> {new_status}"
        if new_status in ("blocked", "failed") and task["blocker"]:
            message = f"{message}: {task['blocker']}"
        append_event("team-lead", task["id"], etype, message)
    elif args.message:
        append_event("team-lead", task["id"], "progress", args.message)
    write_status()
    print(
        f"{task['id']}: {old_status} -> {new_status}"
        if new_status != old_status
        else f"{task['id']}: updated {', '.join(changes)}"
    )


def cmd_event(args: argparse.Namespace) -> None:
    event = append_event(args.agent, args.task, args.type, args.message)
    print(json.dumps(event, ensure_ascii=False))


def cmd_validate(args: argparse.Namespace) -> None:
    tasks = json.loads(Path(args.file).read_text(encoding="utf-8")) if args.file else load_tasks()
    problems = validate(tasks)
    bad_events = [
        e
        for e in read_events()
        if e.get("type") not in EVENT_TYPES
        or set(e) != {"ts", "agent", "task_id", "type", "message"}
    ]
    if bad_events and not args.file:
        problems.append(f"events.jsonl: {len(bad_events)} malformed line(s)")
    if problems:
        print("INVALID:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print(f"ok: {len(tasks)} task(s)")


def cmd_ready(_: argparse.Namespace) -> None:
    """Todo tasks whose dependencies are done and whose files don't clash with active work."""
    tasks = load_tasks()
    by_id = {t["id"]: t for t in tasks}
    chosen: list[dict] = []
    for t in sorted(tasks, key=lambda t: PRIORITIES.index(t["priority"]), reverse=True):
        if t["status"] != "todo" or deps_done(t, by_id):
            continue
        reserved = [*[x for x in tasks if x["status"] in ACTIVE], *chosen]
        clash = [
            x["id"]
            for x in reserved
            if any(paths_overlap(a, b) for a in t["files"] for b in x["files"])
        ]
        if clash:
            print(f"wait  {t['id']} {t['owner']:<13} clashes with {', '.join(clash)}")
        else:
            chosen.append(t)
            print(f"ready {t['id']} {t['owner']:<13} {t['title']}")
    if not chosen:
        print("no task is ready to start")


def cmd_show(args: argparse.Namespace) -> None:
    task = next((t for t in load_tasks() if t["id"] == args.task_id), None)
    if not task:
        raise TeamError(f"unknown task {args.task_id}")
    print(json.dumps(task, indent=2, ensure_ascii=False))


def cmd_status(args: argparse.Namespace) -> None:
    text = write_status()
    if not args.quiet:
        print(text)


def cmd_events(args: argparse.Namespace) -> None:
    for e in read_events(limit=args.limit):
        if not args.task or e.get("task_id") == args.task:
            print(json.dumps(e, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="teamctl", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create missing runtime files").set_defaults(fn=cmd_init)
    sub.add_parser("where", help="print the shared team directory").set_defaults(fn=cmd_where)

    s = sub.add_parser("claim-lead", help="become the only writer of tasks.json; prints a token")
    s.add_argument("--label")
    s.add_argument("--takeover", action="store_true", help="replace a lead session that is gone")
    s.set_defaults(fn=cmd_claim_lead)

    s = sub.add_parser("meta", help="set milestone / integration_branch / integration_base")
    s.add_argument("--token", required=True)
    s.add_argument("pairs", nargs="+", metavar="key=value")
    s.set_defaults(fn=cmd_meta)

    s = sub.add_parser("add", help="add task(s) from JSON (object or array)")
    s.add_argument("--token", required=True)
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--json")
    g.add_argument("--file")
    s.set_defaults(fn=cmd_add)

    s = sub.add_parser("set", help="update task fields / status (validated transition)")
    s.add_argument("--token", required=True)
    s.add_argument("task_id")
    s.add_argument("pairs", nargs="+", metavar="field=value")
    s.add_argument("-m", "--message", help="event message for this change")
    s.set_defaults(fn=cmd_set)

    s = sub.add_parser("event", help="append an event (any agent)")
    s.add_argument("--agent", required=True, choices=EVENT_AGENTS)
    s.add_argument("--task", default=None)
    s.add_argument("--type", required=True, choices=EVENT_TYPES)
    s.add_argument("--message", "-m", required=True)
    s.set_defaults(fn=cmd_event)

    s = sub.add_parser("validate", help="validate tasks.json (or --file) and events.jsonl")
    s.add_argument("--file")
    s.set_defaults(fn=cmd_validate)

    sub.add_parser("ready", help="tasks that can start now, in parallel").set_defaults(fn=cmd_ready)
    s = sub.add_parser("show", help="print one task")
    s.add_argument("task_id")
    s.set_defaults(fn=cmd_show)
    s = sub.add_parser("status", help="regenerate STATUS.md and print it")
    s.add_argument("--quiet", "-q", action="store_true")
    s.set_defaults(fn=cmd_status)
    s = sub.add_parser("events", help="print recent events")
    s.add_argument("--limit", type=int, default=20)
    s.add_argument("--task")
    s.set_defaults(fn=cmd_events)

    s = sub.add_parser("guard-edit", help="PreToolUse hook for Edit/Write (reads hook JSON)")
    s.add_argument("--allow", action="append", default=[], help="allowed path or glob (repeat)")
    s.add_argument("--require-worktree", action="store_true")
    s.add_argument("--main-only", action="store_true", help="skip calls made inside subagents")
    s = sub.add_parser("guard-bash", help="PreToolUse hook for Bash/PowerShell (reads hook JSON)")
    s.add_argument(
        "--protect-main", action="store_true", help="ask the owner before commit/merge on main"
    )

    args = p.parse_args(argv)
    if args.cmd == "guard-edit":
        return guard_edit(args.allow, args.require_worktree, args.main_only)
    if args.cmd == "guard-bash":
        return guard_bash(args.protect_main)
    try:
        args.fn(args)
    except TeamError as e:
        print(f"teamctl: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
