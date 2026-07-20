#!/usr/bin/env bash
# Telepítő (Linux/macOS): klónozás után egy parancs.
#   1) Python venv + függőségek (requirements.txt)
#   2) Agent-definíciók telepítése user-szintre (~/.gpt-agent-toolkit/agents/) — csak a
#      változott fájlok, backup-pal — és opcionálisan projekt-szintre
#   3) Szinkron-ellenőrzés (sync-check.sh)
# Használat: scripts/install.sh [--project <projekt-gyökér>] [--dry-run]
#   --project:  a projekt .gpt-agent-toolkit/agents mappájába IS telepít
#   --dry-run:  csak kiírja, mit tenne
# Semmit nem töröl véglegesen: minden felülírt elem a ~/.gpt-agent-toolkit/backup-<időbélyeg>/ alá kerül.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLKIT_HOME="${GPT_AGENT_TOOLKIT_HOME:-$HOME/.gpt-agent-toolkit}"
SRC="$ROOT/agents"
DST="$TOOLKIT_HOME/agents"
BACKUP="$TOOLKIT_HOME/backup-$(date +%Y%m%d-%H%M%S)"
DRY=0; PROJECT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --project) PROJECT="${2:?--project után útvonal kell}"; shift ;;
    *) echo "Ismeretlen kapcsoló: $1"; exit 2 ;;
  esac; shift
done
say() { echo "$@"; }
act() { if [ "$DRY" -eq 1 ]; then say "[DRY] $*"; else "$@"; fi; }

say "== 1/3 Python venv + függőségek"
if [ "$DRY" -eq 1 ]; then
  say "[DRY] python3 -m venv $ROOT/.venv && pip install -r requirements.txt"
else
  python3 -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/pip" install --quiet -r "$ROOT/requirements.txt"
  say "  venv kész: $ROOT/.venv"
fi

install_to() { # $1 = cél agents-mappa
  local dst="$1" new=0 upd=0 same=0
  act mkdir -p "$dst"
  for f in "$SRC"/*.md; do
    local name; name="$(basename "$f")"
    if [ ! -f "$dst/$name" ]; then
      act cp "$f" "$dst/$name"; new=$((new+1))
    elif ! diff -q "$f" "$dst/$name" >/dev/null 2>&1; then
      act mkdir -p "$BACKUP/agents"
      act cp "$dst/$name" "$BACKUP/agents/$name"
      act cp "$f" "$dst/$name"; upd=$((upd+1))
    else same=$((same+1)); fi
  done
  say "  $dst — új: $new, frissítve: $upd (régi backupban), változatlan: $same"
}

say "== 2/3 Agentek telepítése user-szintre"
install_to "$DST"
if [ -n "$PROJECT" ]; then
  say "== 2b/3 Telepítés projekt-szintre: $PROJECT/.gpt-agent-toolkit/agents"
  install_to "$PROJECT/.gpt-agent-toolkit/agents"
fi

say "== 3/3 Szinkron-ellenőrzés"
if [ "$DRY" -eq 1 ]; then say "[DRY] sync-check kihagyva"; else
  ARGS=("$DST"); [ -n "$PROJECT" ] && ARGS+=("$PROJECT/.gpt-agent-toolkit/agents")
  "$ROOT/scripts/sync-check.sh" "${ARGS[@]}"
fi
say "Kész. Backup (ha keletkezett): $BACKUP"
say "Következő lépés: cp .env.example .env, töltsd ki az OPENAI_API_KEY-t és a MODEL_* értékeket (l. MODELS.md)."
