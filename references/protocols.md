# Orthos Protocol Reference Templates

Load this file only when you need concrete templates for a complex task.

## 1. Epistemic Claim Ledger Template (P2)

```markdown
- [VERIFIED: src/billing.ts:42-58] Amounts are stored as integer minor units (cents).
- [INFERRED: based on Postgres DDL] `invoices.tenant_id` is indexed via composite PK.
- [UNVERIFIED: run `psql \d invoices` or inspect migrations] Whether RLS is enabled on `invoices`.
```

Collapse every `[UNVERIFIED]` item that gates an edit before writing code.

## 2. Independent Oracle Checklist (P3)

| Problem Class | Preferred Oracle |
| :--- | :--- |
| Sorting / Search / Indexing | Brute-force linear scan comparison on random inputs |
| Parser / Serializer / Codec | Round-trip `decode(encode(x)) == x` + fuzz malformed bytes |
| State Machine / Workflow | Allowed-transition matrix + illegal-event rejection |
| Financial / Ledger / Tax | Conservation law (`sum(in) == sum(out)`) + exact decimal fixtures |
| Cache / Optimization | Output equivalence against uncached reference path |
| Async / Queue / Webhook | Duplicate delivery idempotency + out-of-order replay |

## 3. Delta Localization Log (P4)

```markdown
- Minimal repro: `<exact command>` -> `<exact error line>`
- Narrowed scope: `<file/module/commit boundary>`
- Hypothesis: `<single falsifiable statement>`
- Evidence: `<probe result confirming or refuting>`
- Root-cause fix: `<smallest patch targeting the fault>`
```

## 4. Truth-Anchored Handoff Template (P6)

```markdown
## Verified State
- Commit/Branch: `<sha / branch>`
- Tests: `<exact command>` -> `<pass/fail counts>`
- Anchors: `path/to/file.ext:10-45` (reason)

## Decisions
- `<decision>` — evidence: `[VERIFIED: <source>]`

## Open Loops
- OPEN_LOOP: `<exact unresolved question or verification step>`
```
