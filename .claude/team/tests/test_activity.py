"""Tests for activity.py (the hook that records live agent activity).

Run: python -m unittest discover -s .claude/team/tests -v. Uses a throw-away TEAMCTL_DIR.
"""
# ruff: noqa: S603 - the tests start this repo's own script

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "activity.py"
CWD = "G:/prntcz/.claude/worktrees/agent-abc"


class Activity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.env = {**os.environ, "TEAMCTL_DIR": self.tmp.name}

    def tearDown(self):
        self.tmp.cleanup()

    def hook(self, event, raw=None, **fields):
        payload = raw if raw is not None else json.dumps({"hook_event_name": event, **fields})
        r = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=payload,
            env=self.env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "")  # UserPromptSubmit stdout would reach the model
        return r

    def lead(self, event, **fields):
        return self.hook(event, session_id="s1", agent_type="team-lead", cwd="G:/prntcz", **fields)

    def sub(self, event, **fields):
        return self.hook(
            event, session_id="s1", agent_type="backend-dev", agent_id="a1", cwd=CWD, **fields
        )

    def live(self):
        return json.loads((self.dir / "live.json").read_text(encoding="utf-8"))

    def transitions(self):
        path = self.dir / "activity.jsonl"
        if not path.exists():
            return []
        return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x]

    def test_ignores_sessions_that_are_not_team_agents(self):
        self.hook("UserPromptSubmit", session_id="s9", cwd="G:/prntcz")
        self.hook(
            "PreToolUse",
            session_id="s9",
            agent_type="Explore",
            agent_id="x",
            tool_name="Read",
            tool_input={"file_path": "a.py"},
        )
        self.assertFalse((self.dir / "live.json").exists())
        self.assertEqual(self.transitions(), [])

    def test_lead_session_lifecycle(self):
        self.lead("SessionStart")
        self.assertEqual(self.live()["leads"]["s1"]["state"], "idle")
        self.lead("UserPromptSubmit", prompt="build it")
        self.lead(
            "PreToolUse",
            tool_name="Bash",
            tool_input={"command": "uv run pytest -q", "description": "Run backend tests"},
        )
        lead = self.live()["leads"]["s1"]
        self.assertEqual(lead["state"], "working")
        self.assertEqual(lead["tool"]["detail"], "Run backend tests")
        self.lead(
            "Notification",
            notification_type="permission_prompt",
            message="Claude needs your permission to use Bash",
        )
        self.assertEqual(self.live()["leads"]["s1"]["state"], "waiting")
        self.lead("PostToolUse", tool_name="Bash", tool_input={})
        lead = self.live()["leads"]["s1"]
        self.assertEqual((lead["state"], lead["tool"]), ("working", None))
        self.lead("Notification", notification_type="idle_prompt", message="waiting for input")
        self.assertEqual(self.live()["leads"]["s1"]["state"], "working")  # not an approval
        self.lead("Stop")
        self.assertEqual(self.live()["leads"]["s1"]["state"], "idle")
        self.lead("SessionEnd", reason="exit")
        self.assertEqual(self.live()["leads"]["s1"]["state"], "offline")
        states = [t["state"] for t in self.transitions()]
        self.assertEqual(states, ["idle", "working", "waiting", "working", "idle", "offline"])
        self.assertTrue(all(t["agent"] == "team-lead" for t in self.transitions()))

    def test_subagent_instance_lifecycle_and_tool_details(self):
        self.sub("SubagentStart")
        self.sub(
            "PreToolUse",
            tool_name="Edit",
            tool_input={"file_path": f"{CWD}/backend/app/api/orders.py"},
        )
        inst = self.live()["instances"]["a1"]
        self.assertEqual(inst["agent_type"], "backend-dev")
        self.assertEqual(inst["state"], "working")
        self.assertEqual(inst["tool"]["detail"], "Editing backend/app/api/orders.py")
        self.assertEqual(inst["cwd"], CWD)
        self.assertEqual(inst["tool_calls"], 1)
        self.sub("SubagentStop")
        inst = self.live()["instances"]["a1"]
        self.assertEqual((inst["state"], inst["tool"]), ("finished", None))
        self.assertTrue(inst["ended_at"])
        self.assertEqual([t["state"] for t in self.transitions()], ["working", "finished"])
        self.assertNotIn("s1", self.live()["leads"])  # subagent calls don't touch the lead

    def test_no_secrets_in_details(self):
        self.lead(
            "PreToolUse",
            tool_name="Bash",
            tool_input={"command": "x", "description": "export API_KEY=sk-ant-abcdef12345"},
        )
        self.assertEqual(self.live()["leads"]["s1"]["tool"]["detail"], "Bash")
        long = "a" * 300
        self.lead("PreToolUse", tool_name="Bash", tool_input={"description": long})
        self.assertLessEqual(len(self.live()["leads"]["s1"]["tool"]["detail"]), 90)

    def test_bad_input_never_breaks_the_session(self):
        self.hook("", raw="not json")
        self.hook("", raw="")
        self.hook("", raw="[1, 2]")
        (self.dir / "live.json").write_text("{corrupt", encoding="utf-8")
        self.lead("UserPromptSubmit")
        self.assertEqual(self.live()["leads"]["s1"]["state"], "working")

    def test_finished_instances_are_pruned_after_a_day(self):
        old = (datetime.now(UTC) - timedelta(hours=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.dir / "live.json").write_text(
            json.dumps(
                {
                    "version": 1,
                    "leads": {},
                    "instances": {
                        "old": {"agent_type": "qa-engineer", "state": "finished", "last_seen": old},
                        "busy": {"agent_type": "qa-engineer", "state": "working", "last_seen": old},
                    },
                }
            ),
            encoding="utf-8",
        )
        self.lead("UserPromptSubmit")
        instances = self.live()["instances"]
        self.assertNotIn("old", instances)
        self.assertIn("busy", instances)  # never drop something that may still be running

    def test_disable_switch(self):
        self.env["TEAM_ACTIVITY_DISABLED"] = "1"
        self.lead("UserPromptSubmit")
        self.assertFalse((self.dir / "live.json").exists())


if __name__ == "__main__":
    unittest.main()
