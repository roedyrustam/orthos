#!/usr/bin/env bash
set -euo pipefail

# Orthos Skill Installer for Google Antigravity and SKILL.md-compatible agents.
# Usage:
#   ./install.sh --global              # installs to ~/.gemini/config/skills/orthos
#   ./install.sh --project /path/repo  # installs to /path/repo/.agents/skills/orthos
#   ./install.sh --global --dry-run    # preview copy target without writing

MODE=""
TARGET_DIR=""
DRY_RUN=0

usage() {
  cat <<'EOF'
Orthos Skill Installer

Options:
  --global           Install globally to ~/.gemini/config/skills/orthos
  --project <path>   Install into <path>/.agents/skills/orthos
  --dry-run          Print target path and files without writing
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --global)
      MODE="global"
      shift
      ;;
    --project)
      if [[ $# -lt 2 ]]; then
        echo "ERROR: --project requires a directory path" >&2
        exit 2
      fi
      MODE="project"
      TARGET_DIR="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "ERROR: unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ -z "$MODE" ]]; then
  echo "ERROR: choose --global or --project <path>" >&2
  usage >&2
  exit 2
fi

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ "$MODE" == "global" ]]; then
  DEST_DIR="${HOME}/.gemini/config/skills/orthos"
else
  DEST_DIR="${TARGET_DIR%/}/.agents/skills/orthos"
fi

FILES=(
  "SKILL.md"
  "README.md"
  "LICENSE"
  "references/protocols.md"
  "scripts/orthos_audit.py"
)

if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "DRY RUN: would install Orthos to: $DEST_DIR"
  for f in "${FILES[@]}"; do
    echo "  - $f"
  done
  exit 0
fi

mkdir -p "$DEST_DIR/references" "$DEST_DIR/scripts"
cp "$SRC_DIR/SKILL.md" "$DEST_DIR/SKILL.md"
cp "$SRC_DIR/README.md" "$DEST_DIR/README.md"
cp "$SRC_DIR/LICENSE" "$DEST_DIR/LICENSE"
cp "$SRC_DIR/references/protocols.md" "$DEST_DIR/references/protocols.md"
cp "$SRC_DIR/scripts/orthos_audit.py" "$DEST_DIR/scripts/orthos_audit.py"
chmod +x "$DEST_DIR/scripts/orthos_audit.py"

echo "Installed Orthos to: $DEST_DIR"
echo "Verify with: python3 \"$DEST_DIR/scripts/orthos_audit.py\" claims \"$DEST_DIR/SKILL.md\""
