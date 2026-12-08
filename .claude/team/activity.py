#!/usr/bin/env python3
"""Live activity of the agent team, recorded from Claude Code hooks (stdlib only).

Hooks call `python .../activity.py` with the hook JSON on stdin. The script records what the
team agents are actually doing, so the dashboard shows observed state instead of guesses:

  live.json       current state: lead sessions and subagent instances (atomic rewrite)
  activity.jsonl  append-only log of state transitions (not every tool call)

Events used (configured in .claude/settings.json and the team-lead agent's frontmatter):
  SessionStart / SessionEnd / UserPromptSubmit / Stop / Notification  -> Team Lead session
  SubagentStart / SubagentStop                                        -> subagent instances
  PreToolUse / PostToolUse                                            -> current tool, heartbeat

Only team agents are recorded (agent_type in teamctl.AGENTS); other sessions are ignored.
A hook must never break the session: every error is swallowed, nothing is printed, exit 0.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teamctl  # noqa: E402

KEEP_FINISHED = timedelta(hours=24)
# A running instance that has been silent this long has ended without SubagentStop (crash,
# killed session): mark it finished so it does not stay "working" forever.
PRESUME_ENDED = timedelta(hours=12)
DETAIL_MAX = 90
SUBAGENTS = tuple(a for a in teamctl.AGENTS if a != "team-lead")


def now() -> str:
    return teamctl.now()


def parse_ts(ts: str | None) -> datetime | None:
    try:
        return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC) if ts else None
    except ValueError:
        return None


def live_path() -> Path:
    return teamctl.team_dir() / "live.json"


def load_live() -> dict:
    try:
        data = json.loads(live_path().read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data.setdefault("leads", {})
            data.setdefault("instances", {})
            return data
    except (OSError, ValueError):
        pass
    return {"version": 1, "leads": {}, "instances": {}}


def short_path(raw: str, cwd: str | None) -> str:
    path = raw.replace("\\", "/")
    base = (cwd or "").replace("\\", "/").rstrip("/")
    if base and path.lower().startswith(base.lower() + "/"):
        path = path[len(base) + 1 :]
    parts = [p for p in path.split("/") if p]
    return "/".join(parts[-4:]) if len(parts) > 4 else "/".join(parts)


def tool_detail(tool: str, tool_input: dict, cwd: str | None) -> str:
    """A short, human-readable, secret-free description of a tool call."""
    ti = tool_input or {}
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit", "Read"):
        verb = "Reading" if tool == "Read" else "Editing"
        target = ti.get("file_path") or ti.get("notebook_path") or ""
        detail = f"{verb} {short_path(target, cwd)}" if target else verb
    elif tool in ("Bash", "PowerShell"):
        detail = ti.get("description") or (str(ti.get("command") or "").split() or ["shell"])[0]
    elif tool in ("Grep", "Glob"):
        detail = "Searching the code"
    elif tool == "Agent":
        who = ti.get("subagent_type") or "agent"
        detail = f"Starting {who}: {ti.get('description') or ''}".rstrip(": ")
    elif tool == "SendMessage":
        detail = "Messaging an agent"
    elif tool == "AskUserQuestion":
        detail = "Asking the owner"
    else:
        detail = tool
    detail = " ".join(str(detail).split())
    if teamctl.SECRET.search(detail):
        detail = tool
    return detail[: DETAIL_MAX - 1] + "…" if len(detail) > DETAIL_MAX else detail


def append_transition(agent: str, agent_id: str | None, state: str, detail: str = "") -> None:
    line = {
        "ts": now(),
        "agent": agent,
        "agent_id": agent_id,
        "state": state,
        "detail": detail,
    }
    with open(teamctl.team_dir() / "activity.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")


def set_state(entry: dict, agent: str, key: str | None, state: str, detail: str = "") -> None:
    if entry.get("state") != state:
        entry["state"] = state
        entry["since"] = now()
        append_transition(agent, key, state, detail)
    entry["last_seen"] = now()


def finish_instance(live: dict, agent_id: str, detail: str) -> bool:
    """Mark a subagent instance finished (no SubagentStop arrives for stopped or lost runs)."""
    entry = live["instances"].get(agent_id)
    if not entry or entry.get("state") == "finished":
        return False
    entry["state"] = "finished"
    entry["since"] = entry["ended_at"] = now()
    entry["tool"] = None
    append_transition(entry.get("agent_type") or "?", agent_id, "finished", detail)
    return True


def prune(live: dict) -> None:
    stale = datetime.now(UTC) - PRESUME_ENDED
    for key, entry in list(live["instances"].items()):
        seen = parse_ts(entry.get("last_seen"))
        if entry.get("state") in ("working", "waiting") and (not seen or seen < stale):
            finish_instance(live, key, "no signal for 12 h, presumed ended")
    cutoff = datetime.now(UTC) - KEEP_FINISHED
    for group in ("instances", "leads"):
        for key in list(live[group]):
            entry = live[group][key]
            seen = parse_ts(entry.get("last_seen"))
            if entry.get("state") in ("finished", "offline") and (not seen or seen < cutoff):
                del live[group][key]


def handle(data: dict) -> None:
    event = data.get("hook_event_name") or ""
    agent_type = data.get("agent_type") or ""
    agent_id = data.get("agent_id")
    cwd = data.get("cwd")
    if agent_type not in teamctl.AGENTS:
        return
    in_subagent = bool(agent_id) and agent_type in SUBAGENTS
    if agent_type == "team-lead" and agent_id:
        return  # a team-lead running as a subagent is not the orchestrating session

    with teamctl.locked(timeout=5):
        live = load_live()
        if in_subagent:
            entry = live["instances"].setdefault(
                agent_id, {"agent_type": agent_type, "started_at": now(), "tool": None}
            )
            entry["cwd"] = cwd or entry.get("cwd")
            label, key = agent_type, agent_id
        else:
            sid = data.get("session_id") or "unknown"
            entry = live["leads"].setdefault(sid, {"started_at": now(), "tool": None})
            entry["cwd"] = cwd or entry.get("cwd")
            label, key = "team-lead", sid

        if event == "SubagentStart":
            set_state(entry, label, key, "working", "started")
        elif event == "SubagentStop":
            entry["tool"] = None
            entry["ended_at"] = now()
            set_state(entry, label, key, "finished", "finished its run")
        elif event == "SessionStart":
            set_state(entry, label, key, "idle", "session started")
        elif event == "SessionEnd":
            entry["tool"] = None
            set_state(entry, label, key, "offline", "session ended")
        elif event == "UserPromptSubmit":
            set_state(entry, label, key, "working", "got a request from the owner")
        elif event == "Stop":
            entry["tool"] = None
            set_state(entry, label, key, "idle", "waiting for the owner")
        elif event == "Notification":
            kind = str(data.get("notification_type") or "")
            message = str(data.get("message") or "")
            if "permission" in kind or "permission" in message.lower():
                set_state(entry, label, key, "waiting", "needs the owner's approval")
        elif event == "PreToolUse":
            tool = data.get("tool_name") or "tool"
            entry["tool"] = {
                "name": tool,
                "detail": tool_detail(tool, data.get("tool_input") or {}, cwd),
                "started": now(),
            }
            entry["tool_calls"] = int(entry.get("tool_calls") or 0) + 1
            if entry.get("state") in (None, "idle", "waiting", "offline", "finished"):
                set_state(entry, label, key, "working", entry["tool"]["detail"])
            entry["last_seen"] = now()
        elif event == "PostToolUse":
            ti = data.get("tool_input") or {}
            if data.get("tool_name") == "TaskStop" and not in_subagent:
                # a subagent stopped by the lead gets no SubagentStop hook
                target = str(ti.get("task_id") or ti.get("shell_id") or "")
                finish_instance(live, target, "stopped by the lead")
            entry["tool"] = None
            if entry.get("state") == "waiting":
                set_state(entry, label, key, "working", "approved, continuing")
            entry["last_seen"] = now()
        else:
            return
        prune(live)
        live["updated_at"] = now()
        teamctl.atomic_write(live_path(), json.dumps(live, indent=1, ensure_ascii=False) + "\n")


def main() -> int:
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
        if isinstance(data, dict) and os.environ.get("TEAM_ACTIVITY_DISABLED") != "1":
            handle(data)
    except Exception:  # noqa: BLE001, S110 - a hook must never break the session
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
