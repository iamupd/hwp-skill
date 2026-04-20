#!/usr/bin/env bash
# hwp-skill installer (POSIX).
# One-liner:
#   curl -fsSL https://raw.githubusercontent.com/iamupd/hwp-skill/main/install.sh | bash
set -euo pipefail

REPO_URL="${HWP_SKILL_REPO:-https://github.com/iamupd/hwp-skill.git}"
INSTALL_DIR="${HWP_SKILL_DIR:-$HOME/.hwp-skill}"
CLAUDE_SKILL_DIR="$HOME/.claude/skills/hwp"
CURSOR_RULES_DIR="$HOME/.cursor/rules"

REINSTALL_ONLY="${1:-}"

log()  { printf '[hwp-skill] %s\n' "$*"; }
fail() { printf '[hwp-skill][error] %s\n' "$*" >&2; exit 1; }

need() {
  command -v "$1" >/dev/null 2>&1 || fail "missing required tool: $1"
}

need git
need node
need python3 || need python

# ---- 1. sync repo ----
if [[ "$REINSTALL_ONLY" != "--reinstall-only" ]]; then
  if [[ -d "$INSTALL_DIR/.git" ]]; then
    log "updating $INSTALL_DIR"
    git -C "$INSTALL_DIR" pull --ff-only
  else
    log "cloning into $INSTALL_DIR"
    git clone --depth=1 "$REPO_URL" "$INSTALL_DIR"
  fi

  # ---- 2. deps ----
  log "installing Node dependencies (@rhwp/core, sharp)"
  ( cd "$INSTALL_DIR" && npm ci --omit=dev --no-fund --no-audit )

  log "installing Python dependencies (lxml, markdown-it-py)"
  PY="$(command -v python3 || command -v python)"
  "$PY" -m pip install --upgrade --quiet -e "$INSTALL_DIR" || \
    "$PY" -m pip install --upgrade --quiet --user -e "$INSTALL_DIR"
fi

# ---- 3. claude skill placement ----
log "placing Claude skill at $CLAUDE_SKILL_DIR"
mkdir -p "$(dirname "$CLAUDE_SKILL_DIR")"
rm -rf "$CLAUDE_SKILL_DIR"
cp -R "$INSTALL_DIR/skill" "$CLAUDE_SKILL_DIR"

# ---- 4. cursor rule placement (best-effort) ----
if [[ -d "$HOME/.cursor" || -d "$HOME/Library/Application Support/Cursor" ]]; then
  log "placing Cursor rule at $CURSOR_RULES_DIR/hwp.mdc"
  mkdir -p "$CURSOR_RULES_DIR"
  cp "$INSTALL_DIR/adapters/cursor/hwp.mdc" "$CURSOR_RULES_DIR/hwp.mdc"
else
  log "cursor not detected — skipping .cursor/rules placement"
fi

# ---- 5. smoke test ----
log "running smoke test"
PY="$(command -v python3 || command -v python)"
"$PY" "$INSTALL_DIR/skill/scripts/to_markdown.py" \
  "$INSTALL_DIR/skill/evals/fixtures/sample.hwpx" >/dev/null

log "done. installed at $INSTALL_DIR"
log "  Claude skill: $CLAUDE_SKILL_DIR"
log "  update later: cd $INSTALL_DIR && git pull && bash install.sh --reinstall-only"
