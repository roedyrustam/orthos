#!/usr/bin/env bash
set -euo pipefail

# Orthos Skill & Plugin Installer for Google Antigravity and SKILL.md-compatible agents.
# Usage:
#   ./install.sh --global              # standalone skill -> ~/.gemini/config/skills/orthos
#   ./install.sh --plugin              # Antigravity plugin -> ~/.gemini/config/plugins/orthos
#   ./install.sh --project /path/repo  # workspace skill -> /path/repo/.agents/skills/orthos
#   ./install.sh --plugin --dry-run    # preview copy target without writing

MODE=""
TARGET_DIR=""
DRY_RUN=0

usage() {
  cat <<'EOF'
Orthos Skill & Plugin Installer

Options:
  --global           Install standalone skill to ~/.gemini/config/skills/orthos
  --plugin           Install full plugin bundle to ~/.gemini/config/plugins/orthos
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
    --plugin)
      MODE="plugin"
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
  echo "ERROR: choose --global, --plugin, or --project <path>" >&2
  usage >&2
  exit 2
fi

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ "$MODE" == "plugin" ]]; then
  DEST_DIR="${HOME}/.gemini/config/plugins/orthos"
  SKILL_DIR="${DEST_DIR}/skills/orthos"
  PLUGIN_FILES=(
    "plugin.json"
    "README.md"
    "LICENSE"
    "CHANGELOG.md"
    "assets/logo.png"
    "assets/thumbnail.png"
  )
elif [[ "$MODE" == "global" ]]; then
  DEST_DIR="${HOME}/.gemini/config/skills/orthos"
  SKILL_DIR="$DEST_DIR"
else
  DEST_DIR="${TARGET_DIR%/}/.agents/skills/orthos"
  SKILL_DIR="$DEST_DIR"
fi

SKILL_FILES=(
  "SKILL.md"
  "README.md"
  "LICENSE"
  "references/protocols.md"
  "scripts/orthos_audit.py"
  "examples/sample-handoff.md"
  "examples/sample-oracle-test.py"
)

if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "DRY RUN: would install Orthos ($MODE) to: $DEST_DIR"
  if [[ "$MODE" == "plugin" ]]; then
    for f in "${PLUGIN_FILES[@]}"; do
      echo "  - $f -> $DEST_DIR/$f"
    done
  fi
  for f in "${SKILL_FILES[@]}"; do
    echo "  - $f -> $SKILL_DIR/$f"
  done
  exit 0
fi

if [[ "$MODE" == "plugin" ]]; then
  mkdir -p "$DEST_DIR/assets"
  for f in "${PLUGIN_FILES[@]}"; do
    [[ -f "$SRC_DIR/$f" ]] && cp "$SRC_DIR/$f" "$DEST_DIR/$f"
  done
fi

mkdir -p "$SKILL_DIR/references" "$SKILL_DIR/scripts" "$SKILL_DIR/examples"
for f in "${SKILL_FILES[@]}"; do
  cp "$SRC_DIR/$f" "$SKILL_DIR/$f"
done
chmod +x "$SKILL_DIR/scripts/orthos_audit.py"

echo "Installed Orthos ($MODE) to: $DEST_DIR"
echo "Verify with: python3 \"$SKILL_DIR/scripts/orthos_audit.py\" claims \"$SKILL_DIR/SKILL.md\""
