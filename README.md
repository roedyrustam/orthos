# Orthos

**Meta-cognitive precision protocol for frontier coding agents.**

Instead of bundling verbose framework tutorials that frontier models already know, **Orthos** ships six lean, high-leverage verification gates—plus a zero-dependency Python auditor—designed to make autonomous agents more accurate, skeptical of their own assumptions, and surgical in their edits.

> **Bahasa Indonesia:** *Orthos* (dari bahasa Yunani: lurus, tepat, presisi) adalah skill meta-kognitif untuk agent frontier seperti Google Antigravity. Fokusnya bukan mengajari sintaks framework, melainkan menjaga presisi penalaran, bukti faktual, pengujian independen, dan kebersihan *diff* lintas sesi.

---

## Why Orthos?

As coding models grow stronger, the main failure modes shift from *not knowing syntax* to:

1. Sounding confident on unverified assumptions.
2. Writing tests that mirror their own bugs.
3. Shotgun-patching symptoms instead of localizing root causes.
4. Over-editing and introducing unrequested abstractions.
5. Drifting across long, compacted multi-session tasks.

Orthos closes those five gaps with progressive-disclosure instructions (`SKILL.md` + `references/protocols.md`) and deterministic checks (`scripts/orthos_audit.py`).

## The Six Pillars

| Pillar | Gate | Purpose |
| :--- | :--- | :--- |
| **P1** | Negative-Space Interrogation | Surface unstated edge cases (partial failure, idempotency, rollback, rounding, concurrency) *before* coding. |
| **P2** | Epistemic Claim Ledger | Label non-trivial claims as `[VERIFIED]`, `[INFERRED]`, or `[UNVERIFIED]`; probe before acting. |
| **P3** | Oracle-First Contract Harness | Build an independent differential or metamorphic test oracle *before* implementing. |
| **P4** | Delta Failure Localization | Minimize → bisect → state one falsifiable hypothesis → prove → fix the root cause once. |
| **P5** | Counterfactual Diff Minimization | Ablate every changed hunk to strip speculative code, churn, and unnecessary abstractions. |
| **P6** | Truth-Anchored Compaction | Pin handoff decisions to live file paths, line ranges, commit SHAs, and explicit `OPEN_LOOP` flags. |

## Structure

```text
orthos/
├── SKILL.md                  # Core protocol & phase router (progressive disclosure)
├── README.md                 # Documentation
├── LICENSE                   # MIT License
├── CHANGELOG.md              # Release history
├── CONTRIBUTING.md           # Contribution guide & local checks
├── install.sh                # One-command installer (Antigravity global/project)
├── .github/workflows/ci.yml  # GitHub Actions CI (unit tests + self-audit)
├── references/
│   └── protocols.md          # On-demand templates (P2, P3, P4, P6)
├── examples/
│   └── sample-handoff.md     # Example truth-anchored handoff (P2 + P6)
├── scripts/
│   └── orthos_audit.py       # Zero-dependency Python 3 deterministic verifier
└── tests/
    └── test_orthos_audit.py  # Zero-dependency unittest suite
```

## Installation

### One-Command Installer (Recommended)

```bash
chmod +x install.sh

# Global (all workspaces): ~/.gemini/config/skills/orthos/
./install.sh --global

# Per-workspace (team-shared): <path>/.agents/skills/orthos/
./install.sh --project /path/to/your-repo

# Preview without writing
./install.sh --global --dry-run
```

### Manual Installation

- **Global (all workspaces):** copy `orthos/` to `~/.gemini/config/skills/orthos/`
- **Per-workspace:** copy `orthos/` to `.agents/skills/orthos/` at your project root

Because Orthos follows the standard `SKILL.md` folder format, it also works across other coding agents that load `SKILL.md` directories.

## Deterministic Verifier (`orthos_audit.py`)

Requires Python 3.8+ with **no external packages**.

```bash
# 1. Fail if unresolved [UNVERIFIED] claims or OPEN_LOOP items remain (prose only)
python3 scripts/orthos_audit.py claims path/to/plan.md
python3 scripts/orthos_audit.py claims path/to/handoff.md --allow-open-loops

# 2. Verify cited file path anchors in a handoff/report actually exist on disk
python3 scripts/orthos_audit.py anchors path/to/handoff.md --root .

# 3. Audit git diff size and newly added TODO/FIXME/debug markers
python3 scripts/orthos_audit.py diff --max-added 250
python3 scripts/orthos_audit.py diff --base main --max-added 400
```

Exit codes: `0` pass, `1` audit violation, `2` missing file or git error.

## Run Tests Locally

```bash
python3 -m unittest discover -s tests -v
```

## Design Principle

- **Lean context:** Keep `SKILL.md` compact; pull `references/protocols.md` only when needed.
- **Evidence over prose:** Every pillar ends with a concrete stop condition or executable check.
- **Zero lock-in:** Works alongside existing domain skill packs without overlapping framework rules.

## License

MIT
