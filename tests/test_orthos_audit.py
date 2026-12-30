#!/usr/bin/env python3
"""Zero-dependency unit tests for scripts/orthos_audit.py."""

from __future__ import annotations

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

    def test_claims_fail_on_unverified_prose(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "plan.md"
            doc.write_text("Need to check [UNVERIFIED: cache TTL]\n", encoding="utf-8")
            res = run_audit("claims", str(doc))
            self.assertEqual(res.returncode, 1)
            self.assertIn("FAIL", res.stdout)

    def test_claims_open_loop_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "handoff.md"
            doc.write_text("- OPEN_LOOP: Verify staging rollback.\n", encoding="utf-8")
            strict = run_audit("claims", str(doc))
            self.assertEqual(strict.returncode, 1)
            relaxed = run_audit("claims", str(doc), "--allow-open-loops")
            self.assertEqual(relaxed.returncode, 0)
            self.assertIn("WARN", relaxed.stdout)

    def test_anchors_pass_and_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "src").mkdir()
            (base / "src" / "main.py").write_text("print('ok')\n", encoding="utf-8")
            doc = base / "handoff.md"

            doc.write_text("See `src/main.py:1-1`.\n", encoding="utf-8")
            ok = run_audit("anchors", str(doc), "--root", str(base))
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

            doc.write_text("See `src/missing.py:42`.\n", encoding="utf-8")
            bad = run_audit("anchors", str(doc), "--root", str(base))
            self.assertEqual(bad.returncode, 1)
            self.assertIn("src/missing.py", bad.stdout)

    def test_diff_passes_and_exceeds_budget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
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

            f.write_text("a = 1\nb = 2\n# TODO: clean up\nc = 3\n", encoding="utf-8")
            ok = run_audit("diff", "--max-added", "10", cwd=repo)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("WARN", ok.stdout)

            bad = run_audit("diff", "--max-added", "2", cwd=repo)
            self.assertEqual(bad.returncode, 1)
            self.assertIn("FAIL", bad.stdout)

    def test_missing_file_returns_exit_2(self) -> None:
        res = run_audit("claims", "/nonexistent/orthos_missing_file.md")
        self.assertEqual(res.returncode, 2)


if __name__ == "__main__":
    unittest.main()
