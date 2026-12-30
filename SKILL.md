---
name: orthos
description: >-
  Meta-cognitive precision protocol for frontier coding agents. Activate on
  non-trivial engineering tasks (multi-file changes, architecture specs, subtle
  bug hunting, algorithmic code, or long-horizon multi-session handoffs) to
  enforce negative-space interrogation, epistemic claim verification,
  independent test oracles, delta-debug root-cause localization, counterfactual
  diff minimization, and truth-anchored context compaction.
---

# Orthos — Frontier Precision Protocol

**Orthos** is a lean, model-agnostic verification discipline. Do not treat it as
a tutorial; apply only the active gate(s) matching the task phase.

## Phase Router

| Task Signal | Active Pillar(s) |
| :--- | :--- |
| Ambiguous spec, new feature, API/schema design | **P1** Negative Space → **P2** Claim Ledger |
| Non-trivial logic, math, parsers, money, concurrency | **P3** Oracle-First Harness |
| Failing test, regression, flaky/race bug | **P4** Delta Localization |
| Before declaring any code change complete | **P5** Counterfactual Diff Audit |
| Session handoff, context compaction, multi-hour task | **P6** Truth-Anchored Compaction |

---

## P1 · Negative-Space Interrogation (Before Coding)

Inspect what the request **omits** rather than only what it asks:

1. Check fatal unstated boundaries: partial failure, retries/idempotency, rollback
   path, empty/zero/max inputs, timezone/rounding/currency, Unicode/RTL, auth/tenant
   isolation, and concurrency interleaving.
2. Convert only **behavior-changing** ambiguities into crisp, falsifiable
   acceptance criteria. If an ambiguity changes the contract, ask once and
   concisely; otherwise pick the safest minimal default and record it under P2.

## P2 · Epistemic Claim Ledger (During Reasoning)

Tag every non-trivial technical claim before acting on it:

- `[VERIFIED: <file:line | cmd>]` — observed directly in tool output this session.
- `[INFERRED: <basis>]` — derived logically from verified facts, not directly run.
- `[UNVERIFIED: <probe needed>]` — assumption; **never** build irreversible edits on it.

Rules:
- Run the cheapest read-only probe to collapse `[UNVERIFIED]` claims before editing.
- Never fabricate API signatures, CLI flags, benchmark numbers, or test results.
- Audit plans/reports with:
  `python3 scripts/orthos_audit.py claims <file.md>`

## P3 · Oracle-First Contract Harness (Before Implementation)

Do not write tests that mirror your implementation's assumptions. Build an
**independent ground-truth oracle** first:

- **Differential oracle**: naive, obviously-correct reference vs optimized path.
- **Metamorphic invariant**: round-trip (`decode(encode(x)) == x`), idempotency
  (`f(f(x)) == f(x)`), conservation (sum of debits == sum of credits), monotonicity.
- **Adversarial boundary**: null/empty, duplicates, overflow, out-of-order events.

Stop condition: oracle fails on a broken baseline and passes on the implementation.

## P4 · Delta Failure Localization (Debugging)

Ban shotgun patching. Execute strictly in order:

1. **Minimize**: shrink input/repro to the smallest failing command or test.
2. **Isolate**: bisect commits, inputs, or call boundaries to narrow the fault.
3. **Hypothesize**: state **one** falsifiable hypothesis explaining the symptom.
4. **Prove**: confirm the prediction via probe/log/test *before* editing prod code.
5. **Fix once**: patch the root cause, not the downstream symptom.

## P5 · Counterfactual Diff Minimization (Before Finishing)

Run a surgical ablation pass over your own diff:

1. For every changed hunk ask: *"If I revert this hunk, does a requirement or test break?"* If not, revert it.
2. Remove unrequested abstractions, speculative helpers, and unrelated formatting churn.
3. Verify existing untouched paths keep their original contract.
4. Run the deterministic diff gate:
   `python3 scripts/orthos_audit.py diff`

## P6 · Truth-Anchored Compaction (Long-Horizon Memory)

When summarizing or handing off across sessions, prevent summary drift by
pinning every decision to a verifiable live anchor:

- Keep exact file paths, line ranges, commit SHAs, and raw command outcomes.
- Mark unresolved items explicitly as `OPEN_LOOP: <question/check>`.
- On resume, re-verify cited anchors against live disk/git state before trusting them:
  `python3 scripts/orthos_audit.py anchors <handoff.md>`

---

## References & Verifier

- Detailed templates and edge-case matrices: [references/protocols.md](./references/protocols.md)
- Deterministic zero-dependency auditor: [scripts/orthos_audit.py](./scripts/orthos_audit.py)
