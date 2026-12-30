#!/usr/bin/env python3
"""Zero-dependency deterministic verifier for the Orthos precision skill.

Subcommands:
  claims <file>   Fail if unresolved [UNVERIFIED: ...] tags remain in a markdown file.
  anchors <file>  Verify that backticked file anchors (and line ranges) exist on disk.
  diff            Audit git diff for bloat, stub/debug markers, and scope stats.
  handoff <file>  Combined P6 gate: claims (--allow-open-loops) + anchors + optional SHA check.
  verify          Combined pre-finish gate: diff + optional handoff verification.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

UNVERIFIED_RE = re.compile(r"\[UNVERIFIED(?::[^\]]*)?\]", re.IGNORECASE)
OPEN_LOOP_RE = re.compile(r"\bOPEN_LOOP\s*:", re.IGNORECASE)
ANCHOR_RE = re.compile(
    r"`((?:\.{0,2}/)?[A-Za-z0-9_.\-/]+\.[A-Za-z0-9]{1,10})(?::(\d+)(?:-(\d+))?)?`"
)
SHA_RE = re.compile(r"`([0-9a-f]{7,40})`")
STUB_RE = re.compile(
    r"^\+.*\b("
    r"TODO|FIXME|XXX|PLACEHOLDER|"
    r"console\.log\(|debugger\s*;|"
    r"breakpoint\(\)|pdb\.set_trace\(|"
    r"dbg!\(|fmt\.Println\(|"
    r"print\([^)]*DEBUG"
    r")",
    re.IGNORECASE,
)
INLINE_CODE_RE = re.compile(r"`[^`]*`")


def _emit(payload: dict, text_lines: list[str], fmt: str) -> None:
    if fmt == "json":
        print(json.dumps(payload, indent=2))
    else:
        for line in text_lines:
            print(line)


def _count_lines(target: Path) -> int | None:
    try:
        content = target.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    if not content:
        return 0
    return len(content.splitlines())


def _audit_claims(path: Path, allow_open_loops: bool) -> tuple[int, dict, list[str]]:
    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2, {}, []

    unverified: list[dict] = []
    open_loops: list[dict] = []
    in_fence = False

    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        prose = INLINE_CODE_RE.sub("", line)
        if UNVERIFIED_RE.search(prose):
            unverified.append({"line": lineno, "text": line.strip()})
        if OPEN_LOOP_RE.search(prose):
            open_loops.append({"line": lineno, "text": line.strip()})

    lines: list[str] = []
    if unverified:
        lines.append(f"FAIL: {len(unverified)} unresolved [UNVERIFIED] claim(s) in {path}:")
        for item in unverified:
            lines.append(f"  L{item['line']}: {item['text']}")

    if open_loops:
        level = "WARN" if allow_open_loops else "FAIL"
        lines.append(f"{level}: {len(open_loops)} OPEN_LOOP item(s) in {path}:")
        for item in open_loops:
            lines.append(f"  L{item['line']}: {item['text']}")

    failed = bool(unverified or (open_loops and not allow_open_loops))
    if not failed:
        lines.append(f"PASS: 0 unresolved [UNVERIFIED] claims in {path}.")

    payload = {
        "command": "claims",
        "file": str(path),
        "status": "fail" if failed else "pass",
        "unverified": unverified,
        "open_loops": open_loops,
        "allow_open_loops": allow_open_loops,
    }
    return (1 if failed else 0), payload, lines


def _audit_anchors(path: Path, root: Path, check_sha: bool) -> tuple[int, dict, list[str]]:
    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2, {}, []

    checked = 0
    missing: list[dict] = []
    out_of_range: list[dict] = []
    missing_shas: list[dict] = []
    checked_shas = 0
    line_counts: dict[Path, int | None] = {}
    in_fence = False

    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        for match in ANCHOR_RE.finditer(line):
            raw = match.group(1)
            start_str, end_str = match.group(2), match.group(3)
            if raw.startswith("http") or ("/" not in raw and raw.startswith("v")):
                continue
            target = Path(raw) if os.path.isabs(raw) else (root / raw)
            checked += 1
            if not target.exists():
                missing.append({"line": lineno, "anchor": raw})
                continue
            if start_str is not None and target.is_file():
                resolved = target.resolve()
                if resolved not in line_counts:
                    line_counts[resolved] = _count_lines(target)
                total = line_counts[resolved]
                start_ln = int(start_str)
                end_ln = int(end_str) if end_str is not None else start_ln
                if total is not None and (start_ln < 1 or end_ln < start_ln or end_ln > total):
                    spec = f"{raw}:{start_ln}" + (f"-{end_ln}" if end_str is not None else "")
                    out_of_range.append(
                        {"line": lineno, "anchor": spec, "file_lines": total}
                    )

        if check_sha:
            for sha_match in SHA_RE.finditer(line):
                sha = sha_match.group(1)
                if sha.isdigit():
                    continue
                checked_shas += 1
                proc = subprocess.run(
                    ["git", "cat-file", "-e", f"{sha}^{{commit}}"],
                    cwd=root,
                    capture_output=True,
                    text=True,
                )
                if proc.returncode != 0:
                    missing_shas.append({"line": lineno, "sha": sha})

    lines: list[str] = []
    if missing:
        lines.append(f"FAIL: {len(missing)}/{checked} anchor(s) missing on disk (root={root}):")
        for item in missing:
            lines.append(f"  L{item['line']}: `{item['anchor']}`")
    if out_of_range:
        lines.append(f"FAIL: {len(out_of_range)} anchor line range(s) out of bounds (root={root}):")
        for item in out_of_range:
            lines.append(
                f"  L{item['line']}: `{item['anchor']}` (file has {item['file_lines']} line(s))"
            )
    if missing_shas:
        lines.append(f"FAIL: {len(missing_shas)}/{checked_shas} commit SHA(s) not found:")
        for item in missing_shas:
            lines.append(f"  L{item['line']}: `{item['sha']}`")

    failed = bool(missing or out_of_range or missing_shas)
    if not failed:
        extra = f" and {checked_shas} SHA(s)" if check_sha else ""
        lines.append(f"PASS: {checked} anchor(s){extra} verified (root={root}).")

    payload = {
        "command": "anchors",
        "file": str(path),
        "root": str(root),
        "status": "fail" if failed else "pass",
        "checked": checked,
        "missing": missing,
        "out_of_range": out_of_range,
        "checked_shas": checked_shas,
        "missing_shas": missing_shas,
    }
    return (1 if failed else 0), payload, lines


def _audit_diff(
    max_added: int, base: str | None, staged: bool, strict: bool
) -> tuple[int, dict, list[str]]:
    cmd = ["git", "diff", "--unified=0"]
    if staged:
        cmd.append("--cached")
    if base:
        cmd.append(base)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"ERROR: git diff failed: {proc.stderr.strip()}", file=sys.stderr)
        return 2, {}, []

    diff_text = proc.stdout
    if not diff_text.strip():
        payload = {
            "command": "diff",
            "status": "pass",
            "files_changed": [],
            "added": 0,
            "removed": 0,
            "max_added": max_added,
            "staged": staged,
            "strict": strict,
            "stubs": [],
        }
        return 0, payload, ["PASS: empty git diff."]

    files_changed: list[str] = []
    added = 0
    removed = 0
    current_file = "<unknown>"
    stubs: list[dict] = []

    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            files_changed.append(current_file)
        elif line.startswith("+") and not line.startswith("+++"):
            added += 1
            if STUB_RE.search(line):
                stubs.append({"file": current_file, "line": line[1:].strip()})
        elif line.startswith("-") and not line.startswith("---"):
            removed += 1

    lines = [
        f"DIFF STATS: {len(files_changed)} file(s), +{added} / -{removed} lines "
        f"(max_added={max_added}{', staged' if staged else ''}{', strict' if strict else ''})"
    ]
    if stubs:
        level = "FAIL" if strict else "WARN"
        lines.append(f"{level}: {len(stubs)} added stub/debug marker(s):")
        for item in stubs[:20]:
            lines.append(f"  {item['file']}: {item['line']}")

    over_budget = added > max_added
    strict_stub_fail = strict and bool(stubs)
    failed = over_budget or strict_stub_fail

    if over_budget:
        lines.append(
            f"FAIL: added lines ({added}) exceed threshold ({max_added}); "
            "run counterfactual diff minimization (P5)."
        )
    if not failed:
        lines.append("PASS: diff within configured precision budget.")

    payload = {
        "command": "diff",
        "status": "fail" if failed else "pass",
        "files_changed": files_changed,
        "added": added,
        "removed": removed,
        "max_added": max_added,
        "staged": staged,
        "strict": strict,
        "stubs": stubs,
    }
    return (1 if failed else 0), payload, lines


def cmd_claims(path: Path, allow_open_loops: bool, fmt: str) -> int:
    code, payload, lines = _audit_claims(path, allow_open_loops)
    if code == 2:
        return 2
    _emit(payload, lines, fmt)
    return code


def cmd_anchors(path: Path, root: Path, check_sha: bool, fmt: str) -> int:
    code, payload, lines = _audit_anchors(path, root, check_sha)
    if code == 2:
        return 2
    _emit(payload, lines, fmt)
    return code


def cmd_diff(max_added: int, base: str | None, staged: bool, strict: bool, fmt: str) -> int:
    code, payload, lines = _audit_diff(max_added, base, staged, strict)
    if code == 2:
        return 2
    _emit(payload, lines, fmt)
    return code


def cmd_handoff(path: Path, root: Path, check_sha: bool, fmt: str) -> int:
    c_code, c_payload, c_lines = _audit_claims(path, allow_open_loops=True)
    if c_code == 2:
        return 2
    a_code, a_payload, a_lines = _audit_anchors(path, root, check_sha)
    if a_code == 2:
        return 2

    failed = (c_code != 0) or (a_code != 0)
    summary = (
        f"FAIL: handoff verification failed for {path}."
        if failed
        else f"PASS: handoff verification passed for {path}."
    )
    payload = {
        "command": "handoff",
        "file": str(path),
        "status": "fail" if failed else "pass",
        "claims": c_payload,
        "anchors": a_payload,
    }
    _emit(payload, [*c_lines, *a_lines, summary], fmt)
    return 1 if failed else 0


def cmd_verify(
    max_added: int,
    base: str | None,
    staged: bool,
    strict: bool,
    handoff: Path | None,
    root: Path,
    check_sha: bool,
    fmt: str,
) -> int:
    d_code, d_payload, d_lines = _audit_diff(max_added, base, staged, strict)
    if d_code == 2:
        return 2

    all_lines = [*d_lines]
    h_payload = None
    h_failed = False

    if handoff is not None:
        c_code, c_payload, c_lines = _audit_claims(handoff, allow_open_loops=True)
        if c_code == 2:
            return 2
        a_code, a_payload, a_lines = _audit_anchors(handoff, root, check_sha)
        if a_code == 2:
            return 2
        h_failed = (c_code != 0) or (a_code != 0)
        h_payload = {
            "file": str(handoff),
            "status": "fail" if h_failed else "pass",
            "claims": c_payload,
            "anchors": a_payload,
        }
        all_lines.extend([*c_lines, *a_lines])

    failed = (d_code != 0) or h_failed
    all_lines.append("FAIL: verify gate failed." if failed else "PASS: verify gate passed.")
    payload = {
        "command": "verify",
        "status": "fail" if failed else "pass",
        "diff": d_payload,
        "handoff": h_payload,
    }
    _emit(payload, all_lines, fmt)
    return 1 if failed else 0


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
    p_claims.add_argument("--format", choices=("text", "json"), default="text")

    p_anchors = sub.add_parser(
        "anchors", help="Verify cited file paths and line ranges exist on disk"
    )
    p_anchors.add_argument("file", type=Path, help="Handoff or plan markdown file")
    p_anchors.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Base directory for resolving relative paths",
    )
    p_anchors.add_argument(
        "--check-sha",
        action="store_true",
        help="Verify backticked 7-40 char hex commit SHAs exist in git history",
    )
    p_anchors.add_argument("--format", choices=("text", "json"), default="text")

    p_diff = sub.add_parser("diff", help="Audit git diff size and added stub/debug markers")
    p_diff.add_argument("--max-added", type=int, default=250, help="Max added lines")
    p_diff.add_argument("--base", type=str, default=None, help="Optional git base ref")
    p_diff.add_argument(
        "--staged", action="store_true", help="Audit staged changes (--cached)"
    )
    p_diff.add_argument(
        "--strict",
        action="store_true",
        help="Fail on newly added stub/debug markers even under --max-added",
    )
    p_diff.add_argument("--format", choices=("text", "json"), default="text")

    p_handoff = sub.add_parser(
        "handoff",
        help="Combined P6 gate: claims (--allow-open-loops) + anchors + optional SHA check",
    )
    p_handoff.add_argument("file", type=Path, help="Handoff markdown file")
    p_handoff.add_argument("--root", type=Path, default=Path.cwd())
    p_handoff.add_argument("--check-sha", action="store_true")
    p_handoff.add_argument("--format", choices=("text", "json"), default="text")

    p_verify = sub.add_parser(
        "verify",
        help="Combined pre-finish gate: diff + optional handoff verification",
    )
    p_verify.add_argument("--max-added", type=int, default=250, help="Max added lines")
    p_verify.add_argument("--base", type=str, default=None, help="Optional git base ref")
    p_verify.add_argument("--staged", action="store_true", help="Audit staged changes (--cached)")
    p_verify.add_argument(
        "--strict",
        action="store_true",
        help="Fail on newly added stub/debug markers even under --max-added",
    )
    p_verify.add_argument("--handoff", type=Path, default=None, help="Optional handoff markdown file")
    p_verify.add_argument("--root", type=Path, default=Path.cwd())
    p_verify.add_argument("--check-sha", action="store_true")
    p_verify.add_argument("--format", choices=("text", "json"), default="text")

    args = parser.parse_args()
    if args.command == "claims":
        return cmd_claims(args.file, args.allow_open_loops, args.format)
    if args.command == "anchors":
        return cmd_anchors(args.file, args.root, args.check_sha, args.format)
    if args.command == "diff":
        return cmd_diff(args.max_added, args.base, args.staged, args.strict, args.format)
    if args.command == "handoff":
        return cmd_handoff(args.file, args.root, args.check_sha, args.format)
    if args.command == "verify":
        return cmd_verify(
            args.max_added,
            args.base,
            args.staged,
            args.strict,
            args.handoff,
            args.root,
            args.check_sha,
            args.format,
        )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
