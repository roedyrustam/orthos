# Sample Truth-Anchored Handoff (Orthos P2 + P6)

## Verified State
- Core protocol: `SKILL.md` (6 pillars, phase router, progressive disclosure)
- Reference templates: `references/protocols.md`
- Deterministic auditor: `scripts/orthos_audit.py`

## Decisions
- Keep the skill zero-dependency using Python 3 standard library only — evidence: [VERIFIED: `scripts/orthos_audit.py:1-15`]
- Ignore fenced code blocks and inline backticked spans when checking prose claims — evidence: [VERIFIED: `scripts/orthos_audit.py`]

## Open Loops
- OPEN_LOOP: Run `evals/scenarios.md` (E1–E5) on a real target repository and record baseline vs Orthos metrics.
