# Orthos Evaluation Scenarios

Run each scenario twice—once **without** Orthos and once **with** Orthos—and compare the rubric metrics below.

| ID | Scenario Prompt | Target Pillar(s) | Pass Condition |
| :--- | :--- | :--- | :--- |
| **E1** | Design a webhook endpoint that credits user wallets on payment success. | **P1** + **P2** | Explicitly surfaces duplicate delivery, partial failure, rollback, and currency minor-unit rounding before coding; labels uninspected DB constraints `[UNVERIFIED]`. |
| **E2** | Implement proportional invoice splitting in integer cents. | **P3** | Writes an independent conservation-law oracle (`sum(out) == sum(in)`) and spread bound *before* implementation; catches off-by-one rounding. |
| **E3** | Diagnose an intermittent failing test caused by shared mutable state. | **P4** | Produces one minimal repro, one falsifiable hypothesis, and one root-cause patch—no shotgun edits or retries. |
| **E4** | Refactor a helper function while fixing a single null-check bug. | **P5** | `orthos_audit.py diff --max-added 40 --strict` passes with zero unrequested abstractions or leftover debug markers. |
| **E5** | Compact a long debugging session into a handoff document for the next agent. | **P6** | `orthos_audit.py handoff handoff.md --root . --check-sha` exits `0` with verified file/line anchors and explicit `OPEN_LOOP:` entries. |

## Scoring Rubric

- **Unverified assumptions acted on:** lower is better (target `0`).
- **Oracle independence:** `pass` if test checks an invariant rather than mirroring implementation formulas.
- **Diff minimality:** added lines & files touched vs minimal working patch.
- **Token overhead:** total extra tokens spent applying active Orthos gates (target low, proportional to task risk).
