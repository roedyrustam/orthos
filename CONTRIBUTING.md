# Contributing to Orthos

Thank you for helping keep **Orthos** sharp, lean, and useful for frontier coding agents.

## Principles

1. **No tutorial bloat:** Frontier models already know standard framework syntax. Every addition should be an invariant, verification gate, or executable check.
2. **Progressive disclosure:** Keep `SKILL.md` concise; place templates or examples under `references/` or `examples/`.
3. **Zero external dependencies:** `scripts/orthos_audit.py` and tests must run with Python 3.8+ standard library only.

## Local Checks

Before opening a pull request, run:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/orthos_audit.py claims SKILL.md
python3 scripts/orthos_audit.py claims README.md
python3 scripts/orthos_audit.py claims examples/sample-handoff.md --allow-open-loops
python3 scripts/orthos_audit.py anchors examples/sample-handoff.md --root .
```
