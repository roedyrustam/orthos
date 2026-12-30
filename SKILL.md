---
name: orthos
description: >-
  Evergreen verification gates and zero-dependency auditor for frontier coding
  agents. Activate only on high-risk or multi-session tasks (ambiguous specs,
  money/parsers/concurrency, flaky bugs, multi-file diffs, or handoffs). Do not
  activate on trivial single-line edits or simple Q&A.
---

# Orthos

Apply only the gate(s) matching the active risk. Every gate ends in an
executable check or an explicit stop condition.

| Risk Signal | Gate | Stop Condition |
| :--- | :--- | :--- |
| Ambiguous spec / contract change | **P1** Negative Space | Behavior-changing gaps resolved (ask once or pin default in P2). |
| Non-trivial assumption | **P2** Claim Ledger | Zero `[UNVERIFIED]` items before irreversible edits. |
| Money / math / parser / concurrency | **P3** Oracle First | Independent invariant test fails on broken baseline, passes after. |
| Failing / flaky / regression bug | **P4** Single Hypothesis | One falsifiable hypothesis proven by probe *before* patching code. |
| Ready to declare code done | **P5** Diff Gate | `orthos_audit.py diff --strict` exits `0`; every hunk required. |
| Session handoff / compaction | **P6** Anchored Handoff | `orthos_audit.py handoff <file> --check-sha` exits `0`. |

## Contracts

- **P2 tags** (prose only): `[VERIFIED: <file:line|cmd>]`, `[INFERRED: <basis>]`, `[UNVERIFIED: <probe>]`.
- **P5 ablation**: revert any changed hunk whose removal breaks no requirement or test.
- **P6 anchors**: cite exact `` `path/to/file.ext:start-end` `` and `` `<sha>` ``; flag unresolved work as `OPEN_LOOP: <item>`.

## Verifier CLI (Zero-Dependency Python 3.8+)

```bash
# Claims gate (fails on unresolved [UNVERIFIED] and OPEN_LOOP unless allowed)
python3 scripts/orthos_audit.py claims <file.md> [--allow-open-loops]

# Verify cited file paths, line bounds (:start-end), and optional git SHAs
python3 scripts/orthos_audit.py anchors <file.md> --root . [--check-sha]

# Diff budget & stub/debug marker gate
python3 scripts/orthos_audit.py diff [--staged] [--strict] [--max-added 250]

# Combined P6 handoff gate
python3 scripts/orthos_audit.py handoff <handoff.md> --root . [--check-sha]

# Combined pre-finish gate (P5 diff + optional P6 handoff)
python3 scripts/orthos_audit.py verify [--staged] [--strict] [--handoff <handoff.md> --check-sha]
```

Add `--format json` to any command for machine-readable output.
Templates (load only when needed): [references/protocols.md](./references/protocols.md)
