"""Offline behavior tests. No user files or model calls."""
import json
import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cross-agent/scripts"))
import ask_cli as ca


def cli(*args, data=b"", depth="0"):
    return subprocess.run([sys.executable, ca.__file__, *args], input=data, capture_output=True,
                          env=dict(os.environ, AGENT_BRIDGE_DEPTH=depth), timeout=5)


def plan(*args):
    response = cli("plan", *args)
    assert response.returncode == 0, response.stderr
    return json.loads(response.stdout)


class Routing(unittest.TestCase):
    def test_scoped_picks(self):
        for task, model in [("academic", "claude-opus-5-6"), ("extract", "gemini-helium-medium"),
                            ("evidence", "gemini-4-carbon-medium"), ("code", "claude-sonnet-5-6")]:
            pick = plan("--caller", "codex", "--task", task, "--risk", "normal")
            self.assertEqual(pick["calls"][0]["model"], model)
        for task in ca.CONFIG["preferences"]:
            for tier in ("fast", "standard", "deep"):
                for route, info in ca.ROUTES.items():
                    model, effort = ca.CONFIG["overrides"].get(task, {}).get(route, {}).get(tier, info[tier])
                    self.assertIn(model, ca.CONFIG["inventory"][info["cli"]])
                    if info["cli"] == "agy":
                        self.assertTrue(model.endswith("-" + effort))

    def test_new_release_stops_both_calls(self):
        unknown = "gemini-new-test-medium"
        def fake(cli, cwd):
            return ca.CONFIG["inventory"][cli] + ([unknown] if cli == "agy" else [])
        args = ["ask_cli.py", "run", "--caller", "codex", "--mode", "council",
                "--allow", "claude", "--allow", "agy"]
        output = io.StringIO()
        with patch.object(ca, "catalog", side_effect=fake), patch.object(ca, "consult") as dispatched, \
             patch.object(ca.shutil, "which", return_value="/unused"), patch.object(sys, "argv", args), \
             patch.object(sys, "stdin", io.TextIOWrapper(io.BytesIO(b"private packet"))), \
             contextlib.redirect_stdout(output):
            self.assertEqual(ca.main(), 2)
            dispatched.assert_not_called()
        report = json.loads(output.getvalue())
        self.assertFalse(report["dispatched"])
        self.assertEqual(report["checks"]["agy"]["new"], [unknown])
        self.assertNotIn("private packet", output.getvalue())

    def test_claude_discovery_no_prompt(self):
        raw = {"type":"control_response","response":{"response":{"models":[
            {"value":"opus","resolvedModel":"claude-opus-new"}]}}}
        with patch.object(ca, "execute", return_value=(0,json.dumps(raw),"")) as run:
            self.assertEqual(ca.catalog("claude", Path("/unused")), ["claude-opus-new"])
            self.assertEqual(json.loads(run.call_args.args[1])["request"], {"subtype":"initialize"})

    def test_unknown_override_and_missing_model(self):
        self.assertEqual(cli("plan", "--caller", "agy", "--origin", "gemini", "--to", "codex",
                             "--model", "gpt-new", "--effort", "high").returncode, 2)
        with patch.object(ca, "scan", return_value={"status":"ok","models":["a"]}):
            self.assertEqual(ca.preflight([{"cli":"agy","model":"b"}])["agy"]["status"],
                             "selected_model_unavailable")

    def test_auto(self):
        base = ["--caller", "codex"]
        self.assertEqual(plan(*base)["calls"], [])
        self.assertEqual(plan(*base, "--task", "extract", "--risk", "normal")["mode"], "delegate")
        review = plan(*base, "--task", "academic", "--risk", "high")
        self.assertEqual((review["mode"], review["calls"][0]["effort"]), ("blind", "high"))
        self.assertEqual(plan(*base, "--risk", "critical")["mode"], "council")

    def test_independent(self):
        for caller, family in [("codex", "gpt"), ("claude", "claude"),
                               ("agy", "gemini"), ("agy", "claude")]:
            origin = ["--origin", family] if caller == "agy" else []
            calls = plan("--caller", caller, *origin, "--mode", "council")["calls"]
            self.assertEqual(len(calls), 2)
            self.assertEqual({family, *(r["family"] for r in calls)}, {"gpt", "claude", "gemini"})
            self.assertTrue(all(c["mode"] == "blind" for c in calls))

    def test_guardrails(self):
        self.assertEqual(cli("plan", "--caller", "agy").returncode, 2)
        self.assertEqual(cli("doctor", depth="1").returncode, 2)
        self.assertEqual(cli("plan", "--caller", "claude", "--to", "agy-claude").returncode, 2)
        self.assertEqual(cli("plan", "--caller", "codex", "--to", "agy", "--model",
                             "gemini-4-neon-low", "--effort", "high").returncode, 2)

    def test_authorization_and_limits(self):
        opts = ["run", "--caller", "codex", "--to", "claude"]
        for flags, data in [([], b"sample"), (["--allow", "agy"], b"sample"),
                            (["--allow", "claude"], b"x" * (ca.LIMIT + 1)),
                            (["--allow", "claude"], b"")]:
            self.assertEqual(cli(*opts, *flags, data=data).returncode, 2)
        self.assertEqual(cli("run", "--caller", "codex", "--mode", "council",
                             "--allow", "claude", data=b"sample").returncode, 2)

    def test_single_packet(self):
        sample = 'Åäö $HOME "test"\n{"event":"user"}'
        for route in ["agy", "claude", "codex"]:
            call = plan("--caller", "codex" if route != "codex" else "claude",
                        "--to", route)["calls"][0]
            with patch.object(ca, "seatbelt", return_value="policy"):
                args, payload = ca.invocation(call, sample, Path("/tmp/space test"), 9)
            self.assertNotIn(sample, " ".join(args))
            if route == "agy":
                self.assertEqual(len(payload.splitlines()), 1)
                self.assertTrue(json.loads(payload)["message"]["content"].endswith(sample))
            else:
                self.assertIn(sample, payload.decode())


class Transport(unittest.TestCase):
    def test_deadlines(self):
        agy = {"cli": "agy"}
        self.assertEqual(ca.time_limit(agy, "evidence", 12000, None), 480)
        self.assertEqual(ca.time_limit(agy, "evidence", 11999, None), 180)
        self.assertEqual(ca.time_limit(agy, "evidence", 14000, 300), 300)
        self.assertEqual(ca.time_limit({"cli": "claude"}, "evidence", 14000, None), 180)

    def test_termination_diagnostics(self):
        step = {"event":"step_update", "step_update":{"step_type":"read_file","state":"FAILED",
                "error":"permission denied for privatefile", "text_delta":"PRIVATE"}}
        partial = (json.dumps(step) + '\n{"event":').encode()
        call = plan("--caller", "codex", "--to", "agy")["calls"][0]
        with patch.object(ca, "record") as log, patch.object(ca, "execute") as run, \
             patch.object(ca.shutil, "which", return_value="/unused"), patch.object(ca, "seatbelt", return_value="policy"):
            run.side_effect = subprocess.TimeoutExpired(["agy"], 315, output=partial, stderr=b"secret")
            res = ca.consult(call, "private data", "test", 300)
            self.assertEqual(run.call_args.args[-1], 315)
            self.assertIn("300s", run.call_args.args[0])
            self.assertEqual((res["timeout_source"], res["last_event"], res["last_step"]),
                             ("runner", "step_update", "read_file"))
            self.assertTrue(res["permission_denied"])
            self.assertNotRegex(str(log.call_args).lower(), "private|secret")
            run.side_effect = None
            run.return_value = (0, json.dumps({"event":"result","result":{"finished_reason":"print_timeout",
                                "status":"SUCCESS","response":"private response"}}), "")
            res = ca.consult(call, "private", "test", 1)
            self.assertEqual((res["timeout_source"], res["last_event"], res["exit_code"]), ("agy", "result", 0))
            self.assertNotIn("answer", res)

    def test_reject_incomplete(self):
        partial = {"event":"result","result":{"status":"SUCCESS","response":"unfinished",
                                             "finished_reason":"print_timeout"}}
        self.assertEqual(ca.parse("agy", json.dumps(partial)), {"status": "timeout"})
        self.assertEqual(ca.parse("agy", '{"event":"init","init":{"model":"a"}}')["status"], "incomplete")
        self.assertEqual(ca.parse("agy", '{"event":"result","result":{"status":"SUCCESS","denied_actions":[1]}}')["status"], "permission")
        self.assertEqual(ca.parse("claude", '{"is_error":true,"result":"quota"}')["status"], "quota")
        self.assertEqual(ca.parse("codex", '{"type":"turn.started"}')["status"], "incomplete")

    def test_only_final(self):
        events = [{"type": "item.completed", "item": {"type": "agent_message", "text": t, "phase": p}}
                  for t, p in [("working", "commentary"), ("done", "final_answer")]]
        events.append({"type": "turn.completed"})
        self.assertEqual(ca.parse("codex", "\n".join(map(json.dumps, events)))["answer"], "done")

    def test_timeout(self):
        with tempfile.TemporaryDirectory() as work:
            with self.assertRaises(subprocess.TimeoutExpired):
                ca.execute([sys.executable, "-c", "import time;time.sleep(20)"], b"", Path(work), .15)

    def test_no_prompt_log_or_failed_answer(self):
        call = plan("--caller", "codex", "--to", "claude")["calls"][0]
        with tempfile.TemporaryDirectory() as work, patch.object(ca, "LOG", Path(work)/"private.jsonl"), \
             patch.object(ca.shutil, "which", return_value="/unused"), patch.object(ca, "execute") as run:
            run.side_effect = [(0,json.dumps({"result":"private answer","subtype":"success",
                                               "modelUsage":{call["model"]: {}}}),""),
                               (0, "private garbage", ""), (1, "", "OAuth session expired")]
            for expected in ["ok", "invalid_response", "auth"]:
                result = ca.consult(call, "private prompt", "test", 15)
                self.assertEqual(result["status"], expected)
            self.assertNotIn("private", ca.LOG.read_text())
            self.assertEqual(ca.LOG.stat().st_mode & 0o777, 0o600)
            self.assertEqual(len(ca.LOG.read_text().splitlines()), 3)

    @unittest.skipUnless(sys.platform == "darwin", "macOS seatbelt")
    def test_write_guard(self):
        with tempfile.TemporaryDirectory() as work:
            cwd = Path(work).resolve()
            tmp = cwd / "scratch"
            tmp.mkdir()
            (cwd / "protected").write_text("original")
            for name in ("claude", "codex", "agy"):
                for target in ["protected", "new", "scratch/test"]:
                    rc, _, _ = ca.execute(["/usr/bin/sandbox-exec", "-p", ca.seatbelt(tmp, name),
                                           "/usr/bin/touch", target], b"", cwd, 5)
                    self.assertEqual(rc == 0, target.startswith("scratch"))
            self.assertFalse((cwd / "new").exists())
            self.assertEqual((cwd / "protected").read_text(), "original")

    def test_proxy_secrets_and_tool_policies(self):
        with tempfile.TemporaryDirectory() as work, patch.dict(os.environ,
                {"ANTHROPIC_BASE_URL":"https://example.invalid","TEST_SECRET":"sensitive"}):
            rc, out, _ = ca.execute([sys.executable, "-c",
                'import os;print(os.getenv("ANTHROPIC_BASE_URL"),os.getenv("TEST_SECRET"))'],
                b"", Path(work), 5)
            self.assertEqual((rc, out.strip()), (0, "None None"))
        for action in ("mcp", "command", "read_url", "execute_url", "read_file", "write_file"):
            self.assertIn(action + "(*)", ca.AGY_POLICY["permissions"]["deny"])

    @unittest.skipUnless(sys.platform == "darwin", "macOS seatbelt")
    def test_private_read_and_configuration_write_denied(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve()
            scratch = root / "tmp"
            scratch.mkdir()
            protected = root / "Documents" / "example.txt"
            protected.parent.mkdir()
            protected.write_text("synthetic")
            for name, config in [("agy", ".gemini/antigravity-cli/settings.json"),
                                 ("codex", ".codex/config.toml"), ("claude", ".claude/settings.json")]:
                settings = root / config
                settings.parent.mkdir(parents=True)
                settings.write_text("unchanged")
                with patch.object(Path, "home", return_value=root):
                    sandbox = ["/usr/bin/sandbox-exec", "-p", ca.seatbelt(scratch, name)]
                rc, out, _ = ca.execute(sandbox + ["/bin/cat", str(protected)], b"", root, 5)
                self.assertNotEqual(rc, 0)
                self.assertEqual(out, "")
                rc, _, _ = ca.execute(sandbox + ["/usr/bin/touch", str(settings)], b"", root, 5)
                self.assertNotEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
