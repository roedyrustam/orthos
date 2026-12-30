#!/usr/bin/env python3
"""Zero-dependency unit tests for scripts/orthos_audit.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "orthos_audit.py"


def run_audit(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd or ROOT,
        capture_output=True,
        text=True,
    )


def init_git_repo(repo: Path) -> str:
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    f = repo / "app.py"
    f.write_text("a = 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "app.py"], cwd=repo, check=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "commit",
            "-qm",
            "init",
        ],
        cwd=repo,
        check=True,
    )
    sha = subprocess.check_output(
        ["git", "rev-parse", "--short=7", "HEAD"], cwd=repo, text=True
    ).strip()
    return sha


class TestOrthosAudit(unittest.TestCase):
    def test_claims_pass_on_clean_doc(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "plan.md"
            doc.write_text(
                "# Plan\n"
                "- [VERIFIED: app.py:10] Confirmed.\n"
                "- Example `[UNVERIFIED: literal]` inside inline code.\n"
                "```md\n"
                "[UNVERIFIED: inside code fence]\n"
                "OPEN_LOOP: inside code fence\n"
                "```\n",
                encoding="utf-8",
            )
            res = run_audit("claims", str(doc))
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("PASS", res.stdout)

    def test_claims_fail_and_json_format(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "plan.md"
            doc.write_text("Need to check [UNVERIFIED: cache TTL]\n", encoding="utf-8")
            res = run_audit("claims", str(doc), "--format", "json")
            self.assertEqual(res.returncode, 1)
            data = json.loads(res.stdout)
            self.assertEqual(data["status"], "fail")
            self.assertEqual(len(data["unverified"]), 1)

    def test_claims_open_loop_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "handoff.md"
            doc.write_text("- OPEN_LOOP: Verify staging rollback.\n", encoding="utf-8")
            strict = run_audit("claims", str(doc))
            self.assertEqual(strict.returncode, 1)
            relaxed = run_audit("claims", str(doc), "--allow-open-loops")
            self.assertEqual(relaxed.returncode, 0)
            self.assertIn("WARN", relaxed.stdout)

    def test_anchors_pass_missing_out_of_range_and_fence_skip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "src").mkdir()
            (base / "src" / "main.py").write_text("line1\nline2\n", encoding="utf-8")
            doc = base / "handoff.md"

            doc.write_text(
                "See `src/main.py:1-2`.\n"
                "```md\n"
                "Example `src/fake_in_fence.py:99` ignored.\n"
                "```\n",
                encoding="utf-8",
            )
            ok = run_audit("anchors", str(doc), "--root", str(base))
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

            doc.write_text("See `src/main.py:1-5`.\n", encoding="utf-8")
            oob = run_audit("anchors", str(doc), "--root", str(base))
            self.assertEqual(oob.returncode, 1)
            self.assertIn("out of bounds", oob.stdout)

            doc.write_text("See `src/missing.py:42`.\n", encoding="utf-8")
            bad = run_audit("anchors", str(doc), "--root", str(base))
            self.assertEqual(bad.returncode, 1)
            self.assertIn("src/missing.py", bad.stdout)

    def test_anchors_check_sha(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            sha = init_git_repo(repo)
            doc = repo / "handoff.md"
            doc.write_text(f"Base commit: `{sha}` in `app.py:1`.\n", encoding="utf-8")
            ok = run_audit("anchors", str(doc), "--root", str(repo), "--check-sha")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

            doc.write_text("Base commit: `deadbeef1` in `app.py:1`.\n", encoding="utf-8")
            bad = run_audit("anchors", str(doc), "--root", str(repo), "--check-sha")
            self.assertEqual(bad.returncode, 1)
            self.assertIn("deadbeef1", bad.stdout)

    def test_diff_staged_strict_and_budget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo)
            f = repo / "app.py"
            f.write_text("a = 1\nb = 2\n# TODO: clean up\ndebugger;\n", encoding="utf-8")

            ok = run_audit("diff", "--max-added", "10", cwd=repo)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("WARN", ok.stdout)

            strict_fail = run_audit("diff", "--max-added", "10", "--strict", cwd=repo)
            self.assertEqual(strict_fail.returncode, 1)
            self.assertIn("FAIL", strict_fail.stdout)

            budget_fail = run_audit("diff", "--max-added", "2", cwd=repo)
            self.assertEqual(budget_fail.returncode, 1)

            # Staged diff should be empty until staged
            empty_staged = run_audit("diff", "--staged", cwd=repo)
            self.assertEqual(empty_staged.returncode, 0)
            self.assertIn("empty git diff", empty_staged.stdout)

            subprocess.run(["git", "add", "app.py"], cwd=repo, check=True)
            staged_strict = run_audit(
                "diff", "--staged", "--strict", "--format", "json", cwd=repo
            )
            self.assertEqual(staged_strict.returncode, 1)
            data = json.loads(staged_strict.stdout)
            self.assertTrue(data["staged"])
            self.assertTrue(data["strict"])
            self.assertEqual(len(data["stubs"]), 2)

    def test_handoff_combined_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            sha = init_git_repo(repo)
            doc = repo / "handoff.md"
            doc.write_text(
                f"## Verified State\n"
                f"- Commit: `{sha}`\n"
                f"- Anchor: `app.py:1`\n"
                f"## Open Loops\n"
                f"- OPEN_LOOP: Check staging smoke test.\n",
                encoding="utf-8",
            )
            res = run_audit(
                "handoff", str(doc), "--root", str(repo), "--check-sha", "--format", "json"
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            data = json.loads(res.stdout)
            self.assertEqual(data["status"], "pass")
            self.assertEqual(len(data["claims"]["open_loops"]), 1)

            doc.write_text("See `app.py:1` [UNVERIFIED: env var]\n", encoding="utf-8")
            fail = run_audit("handoff", str(doc), "--root", str(repo))
            self.assertEqual(fail.returncode, 1)

    def test_verify_combined_pre_finish_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            sha = init_git_repo(repo)
            doc = repo / "handoff.md"
            doc.write_text(
                f"## Verified State\n- Commit: `{sha}`\n- Anchor: `app.py:1`\n",
                encoding="utf-8",
            )
            f = repo / "app.py"
            f.write_text("a = 1\nb = 2\n", encoding="utf-8")

            ok = run_audit(
                "verify",
                "--strict",
                "--max-added",
                "10",
                "--handoff",
                str(doc),
                "--root",
                str(repo),
                "--check-sha",
                "--format",
                "json",
                cwd=repo,
            )
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            data = json.loads(ok.stdout)
            self.assertEqual(data["status"], "pass")
            self.assertEqual(data["diff"]["status"], "pass")
            self.assertEqual(data["handoff"]["status"], "pass")

            # Add stub marker -> strict verify must fail
            stub_line = "# TO" + "DO: fix later\n"
            f.write_text("a = 1\nb = 2\n" + stub_line, encoding="utf-8")
            fail = run_audit(
                "verify",
                "--strict",
                "--handoff",
                str(doc),
                "--root",
                str(repo),
                cwd=repo,
            )
            self.assertEqual(fail.returncode, 1)
            self.assertIn("FAIL: verify gate failed.", fail.stdout)

    def test_missing_file_returns_exit_2(self) -> None:
        res = run_audit("claims", "/nonexistent/orthos_missing_file.md")
        self.assertEqual(res.returncode, 2)


if __name__ == "__main__":
    unittest.main()
