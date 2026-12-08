"""Tests for teamctl.py. Run: python -m unittest discover -s .claude/team/tests -v

Every test uses a throw-away TEAMCTL_DIR, never the real board.
"""
# ruff: noqa: S603 - the tests start this repo's own script

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "teamctl.py"
sys.path.insert(0, str(HERE.parent))
import teamctl  # noqa: E402

REPO = teamctl.repo_root()


def task(tid, owner="backend-dev", files=None, deps=None, **extra):
    t = {
        "id": tid,
        "title": f"title {tid}",
        "owner": owner,
        "files": files if files is not None else [f"backend/app/{tid.lower()}.py"],
        "depends_on": deps or [],
        "acceptance_criteria": ["works"],
    }
    t.update(extra)
    return t


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = {**os.environ, "TEAMCTL_DIR": self.tmp.name}
        os.environ["TEAMCTL_DIR"] = self.tmp.name
        self.run_ok("init")
        self.token = self.run_ok("claim-lead", "--label", "test").strip()

    def tearDown(self):
        os.environ.pop("TEAMCTL_DIR", None)
        self.tmp.cleanup()

    def run_cli(self, *args, stdin=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            env=self.env,
            input=stdin,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def run_ok(self, *args):
        r = self.run_cli(*args)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r.stdout

    def run_fail(self, *args):
        r = self.run_cli(*args)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        return r.stderr + r.stdout

    def add(self, *tasks):
        return self.run_ok("add", "--token", self.token, "--json", json.dumps(list(tasks)))

    def set(self, tid, *pairs):
        return self.run_cli("set", "--token", self.token, tid, *pairs)

    def tasks(self):
        return {t["id"]: t for t in json.loads((Path(self.tmp.name) / "tasks.json").read_text())}

    def events(self):
        lines = (Path(self.tmp.name) / "events.jsonl").read_text(encoding="utf-8").splitlines()
        return [json.loads(x) for x in lines if x]


class PathOverlap(unittest.TestCase):
    def test_cases(self):
        yes = [
            ("frontend/src/a.vue", "frontend/src/a.vue"),
            ("frontend/src/", "frontend/src/views/A.vue"),
            ("frontend/src/**/*.spec.ts", "frontend/src/views/A.spec.ts"),
            ("backend/app/api/*.py", "backend/app/api/"),
            ("./backend\\app\\x.py", "backend/app/x.py"),
            ("backend/", "backend/app/*.py"),
        ]
        no = [
            ("frontend/src/a.vue", "frontend/src/b.vue"),
            ("frontend/src/views/", "frontend/src/viewsX/A.vue"),
            ("backend/app/api/orders.py", "frontend/src/api/orders.ts"),
            ("backend/tests/test_a.py", "backend/app/"),
        ]
        for a, b in yes:
            self.assertTrue(teamctl.paths_overlap(a, b), (a, b))
            self.assertTrue(teamctl.paths_overlap(b, a), (b, a))
        for a, b in no:
            self.assertFalse(teamctl.paths_overlap(a, b), (a, b))
            self.assertFalse(teamctl.paths_overlap(b, a), (b, a))


class Validation(Base):
    def test_init_is_idempotent_and_empty(self):
        self.assertIn("nothing", self.run_ok("init"))
        self.assertEqual(self.tasks(), {})
        self.run_ok("validate")

    def test_rejects_cycle_unknown_dep_duplicates_and_bad_fields(self):
        out = self.run_fail(
            "add",
            "--token",
            self.token,
            "--json",
            json.dumps([task("TASK-001", deps=["TASK-002"]), task("TASK-002", deps=["TASK-001"])]),
        )
        self.assertIn("circular dependency", out)
        out = self.run_fail(
            "add", "--token", self.token, "--json", json.dumps(task("TASK-001", deps=["TASK-404"]))
        )
        self.assertIn("unknown task TASK-404", out)
        self.add(task("TASK-001"))
        self.assertIn(
            "duplicate id",
            self.run_fail("add", "--token", self.token, "--json", json.dumps(task("TASK-001"))),
        )
        bad = task("TASK-002", owner="designer", priority="urgent")
        out = self.run_fail("add", "--token", self.token, "--json", json.dumps(bad))
        for text in ("owner must be", "priority must be"):
            self.assertIn(text, out)
        bad = task("TASK-002", acceptance_criteria=[], files=[])
        out = self.run_fail("add", "--token", self.token, "--json", json.dumps(bad))
        for text in ("acceptance_criteria", "file ownership"):
            self.assertIn(text, out)
        self.assertIn(
            "unknown fields",
            self.run_fail(
                "add", "--token", self.token, "--json", json.dumps(task("TASK-003", foo=1))
            ),
        )
        self.assertEqual(list(self.tasks()), ["TASK-001"])  # failed adds wrote nothing

    def test_validate_file_for_dry_runs(self):
        path = Path(self.tmp.name) / "plan.json"
        full = [{**teamctl.TASK_FIELDS, **task("TASK-001")}]
        path.write_text(json.dumps(full))
        self.assertIn("ok: 1", self.run_ok("validate", "--file", str(path)))

    def test_rejects_secrets(self):
        out = self.run_fail(
            "event",
            "--agent",
            "backend-dev",
            "--type",
            "progress",
            "-m",
            "using key sk-ant-abc123456789",
        )
        self.assertIn("secret", out)
        out = self.run_fail(
            "add",
            "--token",
            self.token,
            "--json",
            json.dumps(task("TASK-001", description="db postgresql://u:hunter22@host/db")),
        )
        self.assertIn("secret", out)


class Lifecycle(Base):
    def test_full_lifecycle_and_events(self):
        self.add(
            task("TASK-001"),
            task("TASK-002", owner="frontend-dev", files=["frontend/src/x.vue"], deps=["TASK-001"]),
        )
        self.assertIn("dependencies not done", self.set("TASK-002", "status=in_progress").stderr)
        for status in ("in_progress", "review", "testing", "merging"):
            self.assertEqual(self.set("TASK-001", f"status={status}").returncode, 0)
        self.assertIn("commit_sha", self.set("TASK-001", "status=done").stderr)
        self.assertEqual(self.set("TASK-001", "status=done", "commit_sha=abc123").returncode, 0)
        t = self.tasks()["TASK-001"]
        self.assertEqual((t["status"], t["attempts"]), ("done", 1))
        self.assertTrue(t["started_at"] and t["completed_at"])
        self.assertEqual(self.set("TASK-002", "status=in_progress").returncode, 0)
        types = [e["type"] for e in self.events() if e["task_id"] == "TASK-001"]
        self.assertEqual(
            types,
            [
                "task_created",
                "task_started",
                "review_requested",
                "testing_started",
                "merge_started",
                "done",
            ],
        )
        status = (Path(self.tmp.name) / "STATUS.md").read_text(encoding="utf-8")
        self.assertIn("TASK-002", status)
        self.assertIn("Recently completed", status)

    def test_illegal_transitions_and_reasons(self):
        self.add(task("TASK-001"))
        self.assertIn("not an allowed transition", self.set("TASK-001", "status=done").stderr)
        self.set("TASK-001", "status=in_progress")
        self.assertIn("need a reason", self.set("TASK-001", "status=blocked").stderr)
        r = self.set("TASK-001", "status=blocked", "blocker=waiting for API contract")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.events()[-1]["type"], "blocked")
        self.set("TASK-001", "status=in_progress")
        self.assertEqual(self.events()[-1]["type"], "resumed")
        self.assertIsNone(self.tasks()["TASK-001"]["blocker"])
        self.assertIn("cannot be set", self.set("TASK-001", "attempts=0").stderr)

    def test_bounded_retries(self):
        self.add(task("TASK-001"))
        for _ in range(teamctl.MAX_ATTEMPTS):
            self.assertEqual(self.set("TASK-001", "status=in_progress").returncode, 0)
            self.set("TASK-001", "status=failed", "blocker=tests fail")
            self.set("TASK-001", "status=todo")
        self.assertIn("attempts", self.set("TASK-001", "status=in_progress").stderr)

    def test_file_ownership_conflicts(self):
        self.add(
            task("TASK-001", files=["backend/app/api/"]),
            task("TASK-002", files=["backend/app/api/orders.py"]),
            task("TASK-003", files=["backend/app/models/x.py"]),
        )
        ready = self.run_ok("ready")
        self.assertIn("ready TASK-001", ready)
        self.assertIn("wait  TASK-002", ready)  # would clash with TASK-001 if both started
        self.assertIn("ready TASK-003", ready)
        self.set("TASK-001", "status=in_progress")
        self.set("TASK-003", "status=in_progress")
        self.assertIn("ownership conflict", self.set("TASK-002", "status=in_progress").stderr)
        self.set("TASK-001", "status=failed", "blocker=x")  # releases ownership
        self.assertEqual(self.set("TASK-002", "status=in_progress").returncode, 0)


class LeadFencing(Base):
    def test_only_current_lead_writes(self):
        self.assertIn(
            "token mismatch",
            self.run_fail("add", "--token", "nope", "--json", json.dumps(task("TASK-001"))),
        )
        self.assertIn("--takeover", self.run_fail("claim-lead"))
        new = self.run_ok("claim-lead", "--takeover").strip()
        self.assertNotEqual(new, self.token)
        self.assertIn(
            "token mismatch",
            self.run_fail("add", "--token", self.token, "--json", json.dumps(task("TASK-001"))),
        )
        self.run_ok("add", "--token", new, "--json", json.dumps(task("TASK-001")))


class Concurrency(Base):
    def test_concurrent_event_appends_never_interleave(self):
        code = (
            "import sys, teamctl\n"
            "for i in range(40):\n"
            "    teamctl.append_event('backend-dev', 'TASK-001', 'progress',\n"
            "                         f'worker {sys.argv[1]} step {i} ' + 'x' * 200)\n"
        )
        env = {**self.env, "PYTHONPATH": str(SCRIPT.parent)}
        procs = [subprocess.Popen([sys.executable, "-c", code, str(n)], env=env) for n in range(6)]
        for p in procs:
            self.assertEqual(p.wait(timeout=120), 0)
        events = [e for e in self.events() if e["agent"] == "backend-dev"]
        self.assertEqual(len(events), 240)
        for n in range(6):
            steps = [
                e["message"].split()[3] for e in events if e["message"].startswith(f"worker {n} ")
            ]
            self.assertEqual(steps, [str(i) for i in range(40)])  # per-writer order kept

    def test_concurrent_task_updates_are_not_lost(self):
        self.add(*[task(f"TASK-{i:03d}") for i in range(1, 9)])
        procs = [
            subprocess.Popen(
                [
                    sys.executable,
                    str(SCRIPT),
                    "set",
                    "--token",
                    self.token,
                    f"TASK-{i:03d}",
                    f"description=updated {i}",
                ],
                env=self.env,
            )
            for i in range(1, 9)
        ]
        for p in procs:
            self.assertEqual(p.wait(timeout=120), 0)
        tasks = self.tasks()
        for i in range(1, 9):
            self.assertEqual(tasks[f"TASK-{i:03d}"]["description"], f"updated {i}")
        self.run_ok("validate")
        leftovers = [p.name for p in Path(self.tmp.name).iterdir() if p.suffix == ".tmp"]
        self.assertEqual(leftovers, [])


class Guards(Base):
    def guard(self, kind, payload, *args):
        return self.run_cli(f"guard-{kind}", *args, stdin=json.dumps(payload))

    def test_edit_guard(self):
        main_file = str(REPO / "frontend" / "src" / "App.vue")
        r = self.guard("edit", {"tool_input": {"file_path": main_file}}, "--require-worktree")
        self.assertEqual(r.returncode, 2)
        self.assertIn("isolated worktree", r.stderr)
        r = self.guard("edit", {"tool_input": {"file_path": main_file}}, "--allow", "backend/")
        self.assertEqual(r.returncode, 2)
        self.assertIn("outside your scope", r.stderr)
        r = self.guard("edit", {"tool_input": {"file_path": main_file}}, "--allow", "frontend/")
        self.assertEqual(r.returncode, 0, r.stderr)
        spec = str(REPO / "frontend" / "src" / "views" / "New.spec.ts")
        r = self.guard(
            "edit", {"tool_input": {"file_path": spec}}, "--allow", "frontend/src/*.spec.ts"
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        r = self.guard("edit", {"tool_input": {"file_path": str(REPO / ".claude/team/x.json")}})
        self.assertEqual(r.returncode, 2)
        # the lead's guard (main session) must not fire for calls made inside subagents
        lead = ("--main-only", "--allow", "docs/")
        r = self.guard("edit", {"tool_input": {"file_path": main_file}}, *lead)
        self.assertEqual(r.returncode, 2)
        r = self.guard(
            "edit",
            {
                "tool_input": {"file_path": main_file},
                "agent_id": "a1",
                "agent_type": "frontend-dev",
            },
            *lead,
        )
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_bash_guard(self):
        blocked = [
            "git push --force origin x",
            "git push -f",
            "git reset --hard HEAD~1",
            "git clean -fd",
            "git checkout -- .",
            "git branch -D team/x",
            "git worktree remove --force .claude/worktrees/a",
            "rm -rf frontend",
            "Remove-Item -Recurse -Force x",
            "uv run alembic downgrade -1",
        ]
        for cmd in blocked:
            r = self.guard("bash", {"tool_input": {"command": cmd}, "cwd": str(REPO)})
            self.assertEqual(r.returncode, 2, cmd)
        asks = [
            "git push origin team/x",
            "npm install lodash",
            "uv add httpx",
            "docker compose up -d",
            "git rebase main",
        ]
        for cmd in asks:
            r = self.guard("bash", {"tool_input": {"command": cmd}, "cwd": str(REPO)})
            self.assertEqual(r.returncode, 0, cmd)
            self.assertEqual(
                json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"], "ask", cmd
            )
        fine = ["git status", "git commit -m x", "npm ci", "uv run pytest", "git merge team/x"]
        for cmd in fine:
            r = self.guard("bash", {"tool_input": {"command": cmd}, "cwd": str(REPO)})
            self.assertEqual((r.returncode, r.stdout), (0, ""), cmd)


if __name__ == "__main__":
    unittest.main()
