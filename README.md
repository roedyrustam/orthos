<p align="center">
  <img src="assets/thumbnail.png" alt="Orthos — Meta-Cognitive Precision Protocol" width="100%">
</p>

# Orthos

[![CI](https://github.com/roedyrustam/orthos/actions/workflows/ci.yml/badge.svg)](https://github.com/roedyrustam/orthos/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-06B6D4.svg)](LICENSE)

**Meta-cognitive precision protocol for frontier coding agents.**

Instead of bundling verbose framework tutorials that frontier models already know, **Orthos** ships six lean, high-leverage verification gates—plus a zero-dependency Python auditor—designed to make autonomous agents more accurate, skeptical of their own assumptions, and surgical in their edits.

> **Bahasa Indonesia:** *Orthos* (dari bahasa Yunani: lurus, tepat, presisi) adalah skill/plugin meta-kognitif untuk agent frontier seperti Google Antigravity. Fokusnya bukan mengajari sintaks framework, melainkan menjaga presisi penalaran, bukti faktual, pengujian independen, dan kebersihan *diff* lintas sesi.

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
├── plugin.json               # Antigravity plugin manifest
├── README.md                 # Documentation
├── LICENSE                   # MIT License
├── CHANGELOG.md              # Release history
├── CONTRIBUTING.md           # Contribution guide & local checks
├── install.sh                # Installer for macOS / Linux (skill & plugin)
├── install.ps1               # Installer for Windows PowerShell (skill & plugin)
├── .pre-commit-hooks.yaml    # Ready-to-use pre-commit hooks
├── .github/workflows/ci.yml  # GitHub Actions CI (tests + self-audit)
├── assets/
│   ├── logo.png              # 1:1 plugin icon
│   └── thumbnail.png         # 16:9 repository banner
├── references/
│   └── protocols.md          # On-demand templates (P2, P3, P4, P6)
├── examples/
│   ├── sample-handoff.md     # Example truth-anchored handoff (P2 + P6)
│   └── sample-oracle-test.py # Example independent invariant oracle test (P3)
├── evals/
│   └── scenarios.md          # Benchmark scenarios & rubric (E1–E5)
├── scripts/
│   └── orthos_audit.py       # Zero-dependency Python 3 deterministic verifier
└── tests/
    └── test_orthos_audit.py  # Zero-dependency unittest suite
```

## Installation

### macOS / Linux (`install.sh`)

```bash
chmod +x install.sh

# Full Antigravity plugin: ~/.gemini/config/plugins/orthos/
./install.sh --plugin

# Standalone global skill: ~/.gemini/config/skills/orthos/
./install.sh --global

# Per-workspace (team-shared): <path>/.agents/skills/orthos/
./install.sh --project /path/to/your-repo

# Preview without writing
./install.sh --plugin --dry-run
```

### Windows PowerShell (`install.ps1`)

```powershell
# Full Antigravity plugin: ~/.gemini/config/plugins/orthos/
.\install.ps1 -Plugin

# Standalone global skill: ~/.gemini/config/skills/orthos/
.\install.ps1 -Global

# Per-workspace: <path>/.agents/skills/orthos/
.\install.ps1 -Project C:\path\to\your-repo

# Preview without writing
.\install.ps1 -Plugin -DryRun
```

### Manual Installation

- **Antigravity Plugin:** copy `plugin.json`, `assets/`, `README.md`, `LICENSE`, `CHANGELOG.md` to `~/.gemini/config/plugins/orthos/` and the skill files to `~/.gemini/config/plugins/orthos/skills/orthos/`.
- **Global Skill:** copy `SKILL.md`, `references/`, `scripts/`, `examples/` to `~/.gemini/config/skills/orthos/`.
- **Per-workspace:** copy the skill files to `.agents/skills/orthos/` at your project root.

## Deterministic Verifier (`orthos_audit.py`)

Requires Python 3.8+ with **no external packages**. All subcommands support `--format json` for CI and agent integration.

```bash
# 1. Fail if unresolved [UNVERIFIED] claims or OPEN_LOOP items remain (prose only)
python3 scripts/orthos_audit.py claims path/to/plan.md
python3 scripts/orthos_audit.py claims path/to/handoff.md --allow-open-loops

# 2. Verify cited file paths, line ranges (:start-end), and optional git SHAs
python3 scripts/orthos_audit.py anchors path/to/handoff.md --root . --check-sha

# 3. Audit git diff size and newly added stub/debug markers
python3 scripts/orthos_audit.py diff --staged --strict --max-added 250
python3 scripts/orthos_audit.py diff --base main --max-added 400 --format json

# 4. Combined P6 handoff gate (claims --allow-open-loops + anchors + SHA check)
python3 scripts/orthos_audit.py handoff path/to/handoff.md --root . --check-sha

# 5. Combined pre-finish gate (P5 diff + optional P6 handoff)
python3 scripts/orthos_audit.py verify --staged --strict --handoff path/to/handoff.md --check-sha
```

Exit codes: `0` pass, `1` audit violation, `2` missing file or git error.

### Pre-commit Hooks

Add to `.pre-commit-config.yaml` in any repository to automate **P5** diff and **P2** claim checks:

```yaml
repos:
  - repo: https://github.com/roedyrustam/orthos
    rev: v1.1.0
    hooks:
      - id: orthos-diff
      - id: orthos-claims
```

## Run Tests Locally

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest examples/sample-oracle-test.py -v
```

## Design Principle

- **Lean context:** Keep `SKILL.md` compact; pull `references/protocols.md` only when needed.
- **Evidence over prose:** Every pillar ends with a concrete stop condition or executable check.
- **Zero lock-in:** Works alongside existing domain skill packs without overlapping framework rules.

## License

MIT
