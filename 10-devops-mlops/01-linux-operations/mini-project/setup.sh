#!/usr/bin/env bash
# Idempotent developer machine setup (Debian/Ubuntu).
# Usage: bash setup.sh [--dry-run] [--skip-apt] [--home DIR]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY_RUN=0
SKIP_APT=0
HOME_DIR="$HOME"

BEGIN_MARK="# >>> dev-setup >>>"
END_MARK="# <<< dev-setup <<<"

usage() {
  cat <<'EOF'
Usage: bash setup.sh [options]
  --dry-run     print what would change, change nothing
  --skip-apt    skip package installation
  --home DIR    treat DIR as the home directory (useful for testing)
  -h, --help    show this help
Safe to run repeatedly: every step checks state first.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --skip-apt) SKIP_APT=1 ;;
    --home) HOME_DIR="${2:?--home needs a directory}"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

log()  { printf '[%s] %s\n' "$1" "$2"; }
run()  { if [[ "$DRY_RUN" -eq 1 ]]; then log dry-run "$*"; else "$@"; fi; }

ensure_dir() {
  local dir="$1" mode="${2:-755}"
  if [[ -d "$dir" ]]; then
    log ok "dir exists: $dir"
  else
    log change "create dir: $dir"
    run mkdir -p "$dir"
  fi
  run chmod "$mode" "$dir"
}

ensure_pkg() {
  local pkg="$1"
  if dpkg -s "$pkg" >/dev/null 2>&1; then
    log ok "package installed: $pkg"
  else
    log change "install package: $pkg"
    run sudo apt-get install -y "$pkg"
  fi
}

# Replace (or append) a marked block so repeated runs never duplicate content.
ensure_block() {
  local file="$1" content="$2" tmp
  if [[ "$DRY_RUN" -eq 1 ]]; then
    log dry-run "write managed block into $file"
    return
  fi
  touch "$file"
  tmp="$(mktemp)"
  awk -v b="$BEGIN_MARK" -v e="$END_MARK" '
    $0 == b { skip = 1; next }
    $0 == e { skip = 0; next }
    !skip
  ' "$file" > "$tmp"
  { cat "$tmp"; printf '%s\n%s\n%s\n' "$BEGIN_MARK" "$content" "$END_MARK"; } > "$file"
  rm -f "$tmp"
  log ok "managed block written in $file"
}

ensure_ssh_key() {
  local key="$HOME_DIR/.ssh/id_ed25519"
  ensure_dir "$HOME_DIR/.ssh" 700
  if [[ -f "$key" ]]; then
    log ok "ssh key exists: $key"
    run chmod 600 "$key"
  elif [[ -t 0 && "$DRY_RUN" -eq 0 ]]; then
    log change "generate ssh key (you will be asked for a passphrase)"
    ssh-keygen -t ed25519 -C "$(whoami)@$(hostname)" -f "$key"
  else
    log skip "no ssh key and no interactive terminal; run ssh-keygen -t ed25519 yourself"
  fi
}

main() {
  log info "home=$HOME_DIR dry_run=$DRY_RUN"

  if [[ "$SKIP_APT" -eq 0 ]]; then
    if ! command -v apt-get >/dev/null 2>&1; then
      log skip "apt-get not found; not a Debian/Ubuntu system"
    else
      [[ "$DRY_RUN" -eq 0 ]] && sudo apt-get update -y
      while IFS= read -r line; do
        pkg="${line%%#*}"; pkg="${pkg//[[:space:]]/}"
        [[ -z "$pkg" ]] && continue
        ensure_pkg "$pkg"
      done < "$SCRIPT_DIR/packages.txt"
    fi
  else
    log skip "package installation"
  fi

  ensure_dir "$HOME_DIR/projects"
  ensure_dir "$HOME_DIR/sandbox"
  ensure_dir "$HOME_DIR/.local/bin"
  ensure_dir "$HOME_DIR/reports"
  ensure_ssh_key

  ensure_block "$HOME_DIR/.bashrc" "$(cat "$SCRIPT_DIR/bashrc_block.sh")"

  log info "done. Open a new shell or run: source $HOME_DIR/.bashrc"
}

main
