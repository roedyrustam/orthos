#!/usr/bin/env python3
"""Zero-dependency deterministic verifier for the Orthos precision skill.

Subcommands:
  claims <file>   Fail if unresolved [UNVERIFIED: ...] tags remain in a markdown file.
  anchors <file>  Verify that backticked relative/absolute file anchors exist on disk.
  diff            Audit staged/unstaged git diff for bloat, TODO stubs, and scope stats.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

UNVERIFIED_RE = re.compile(r"\[UNVERIFIED(?::[^\]]*)?\]", re.IGNORECASE)
OPEN_LOOP_RE = re.compile(r"\bOPEN_LOOP\s*:", re.IGNORECASE)
ANCHOR_RE = re.compile(
    r"`((?:\.{0,2}/)?[A-Za-z0-9_.\-/]+\.[A-Za-z0-9]{1,10})(?::(\d+)(?:-\d+)?)?`"
)
STUB_RE = re.compile(
    r"^\+.*\b(TODO|FIXME|XXX|PLACEHOLDER|console\.log\(|breakpoint\(\)|pdb\.set_trace\()",
    re.IGNORECASE,
)


INLINE_CODE_RE = re.compile(r"`[^`]*`")


def cmd_claims(path: Path, allow_open_loops: bool) -> int:
    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2

    unverified: list[tuple[int, str]] = []
    open_loops: list[tuple[int, str]] = []
    in_fence = False

    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        prose = INLINE_CODE_RE.sub("", line)
        if UNVERIFIED_RE.search(prose):
            unverified.append((lineno, line.strip()))
        if OPEN_LOOP_RE.search(prose):
            open_loops.append((lineno, line.strip()))

    if unverified:
        print(f"FAIL: {len(unverified)} unresolved [UNVERIFIED] claim(s) in {path}:")
        for lineno, text in unverified:
            print(f"  L{lineno}: {text}")

    if open_loops:
        level = "WARN" if allow_open_loops else "FAIL"
        print(f"{level}: {len(open_loops)} OPEN_LOOP item(s) in {path}:")
        for lineno, text in open_loops:
            print(f"  L{lineno}: {text}")

    if unverified or (open_loops and not allow_open_loops):
        return 1

    print(f"PASS: 0 unresolved [UNVERIFIED] claims in {path}.")
    return 0


def cmd_anchors(path: Path, root: Path) -> int:
    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2

    checked = 0
    missing: list[tuple[int, str]] = []

    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        for match in ANCHOR_RE.finditer(line):
            raw = match.group(1)
            # Ignore obvious URLs, version numbers, or template placeholders
            if raw.startswith("http") or "/" not in raw and raw.startswith("v"):
                continue
            target = Path(raw) if os.path.isabs(raw) else (root / raw)
            checked += 1
            if not target.exists():
                missing.append((lineno, raw))

    if missing:
        print(f"FAIL: {len(missing)}/{checked} anchor(s) missing on disk (root={root}):")
        for lineno, raw in missing:
            print(f"  L{lineno}: `{raw}`")
        return 1

    print(f"PASS: {checked} anchor(s) verified on disk (root={root}).")
    return 0


def cmd_diff(max_added: int, base: str | None) -> int:
    cmd = ["git", "diff", "--unified=0"]
    if base:
        cmd.append(base)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"ERROR: git diff failed: {proc.stderr.strip()}", file=sys.stderr)
        return 2

    diff_text = proc.stdout
    if not diff_text.strip():
        print("PASS: empty git diff.")
        return 0

    files_changed: list[str] = []
    added = 0
    removed = 0
    current_file = "<unknown>"
    stubs: list[str] = []

    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            files_changed.append(current_file)
        elif line.startswith("+") and not line.startswith("+++"):
            added += 1
            if STUB_RE.search(line):
                stubs.append(f"{current_file}: {line[1:].strip()}")
        elif line.startswith("-") and not line.startswith("---"):
            removed += 1

    print(
        f"DIFF STATS: {len(files_changed)} file(s), +{added} / -{removed} lines "
        f"(max_added={max_added})"
    )
    if stubs:
        print(f"WARN: {len(stubs)} added stub/debug marker(s):")
        for item in stubs[:20]:
            print(f"  {item}")

    if added > max_added:
        print(
            f"FAIL: added lines ({added}) exceed threshold ({max_added}); "
            "run counterfactual diff minimization (P5)."
        )
        return 1

    print("PASS: diff within configured precision budget.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Orthos deterministic precision verifier")
    sub = parser.add_subparsers(dest="command", required=True)

    p_claims = sub.add_parser("claims", help="Check for unresolved [UNVERIFIED] tags")
    p_claims.add_argument("file", type=Path, help="Markdown file to audit")
    p_claims.add_argument(
        "--allow-open-loops",
        action="store_true",
        help="Warn instead of fail on OPEN_LOOP markers",
    )

    p_anchors = sub.add_parser("anchors", help="Verify cited file paths exist on disk")
    p_anchors.add_argument("file", type=Path, help="Handoff or plan markdown file")
    p_anchors.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Base directory for resolving relative paths",
    )

    p_diff = sub.add_parser("diff", help="Audit git diff size and added stub/debug markers")
    p_diff.add_argument("--max-added", type=int, default=250, help="Max added lines")
    p_diff.add_argument("--base", type=str, default=None, help="Optional git base ref")

    args = parser.parse_args()
    if args.command == "claims":
        return cmd_claims(args.file, args.allow_open_loops)
    if args.command == "anchors":
        return cmd_anchors(args.file, args.root)
    if args.command == "diff":
        return cmd_diff(args.max_added, args.base)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
