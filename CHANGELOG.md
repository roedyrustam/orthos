# Changelog

All notable changes to **Orthos** will be documented in this file.

## [1.1.0] - 2026-12-30

### Added
- `plugin.json` manifest and brand assets (`assets/logo.png`, `assets/thumbnail.png`).
- Windows PowerShell installer (`install.ps1`) and `--plugin` mode in both `install.sh` and `install.ps1`.
- `orthos_audit.py` enhancements:
  - Line-range bounds checking and fenced code-block skipping in `anchors`.
  - `--check-sha` flag to verify backticked commit SHAs against git history.
  - `--staged`, `--strict`, and expanded stub/debug marker detection in `diff`.
  - `--format json` across all subcommands.
  - New combined `handoff` subcommand for P6 verification.
- Independent P3 oracle example (`examples/sample-oracle-test.py`), evaluation scenarios (`evals/scenarios.md`), and `.pre-commit-hooks.yaml`.

## [1.0.0] - 2026-12-30

### Added
- Unified 6-pillar meta-cognitive precision protocol in `SKILL.md`:
  - **P1** Negative-Space Interrogation
  - **P2** Epistemic Claim Ledger (`[VERIFIED]`, `[INFERRED]`, `[UNVERIFIED]`)
  - **P3** Oracle-First Contract Harness
  - **P4** Delta Failure Localization
  - **P5** Counterfactual Diff Minimization
  - **P6** Truth-Anchored Compaction
- On-demand templates and checklists in `references/protocols.md`.
- Zero-dependency deterministic Python 3 verifier (`scripts/orthos_audit.py`) with `claims`, `anchors`, and `diff` subcommands.
- Unit test suite (`tests/test_orthos_audit.py`), GitHub Actions CI workflow, one-command installer (`install.sh`), and example handoff (`examples/sample-handoff.md`).
