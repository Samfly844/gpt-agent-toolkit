#!/usr/bin/env bash
# Szinkron-ellenőrző: a toolkit-repó agents/ tartalmát (kanonikus tükör)
# veti össze a projekt- és/vagy user-szintű agents-mappákkal (maestro B/4).
# Használat: scripts/sync-check.sh <projekt-agents-mappa> [user-agents-mappa]
# Kilépés: 0 = 0 drift; 1 = drift (a tanítási kör nem zárható le); 2 = hibás hívás.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CANON="$ROOT/agents"
DRIFT=0
[ $# -lt 1 ] && { echo "Használat: $0 <projekt-agents-mappa> [user-agents-mappa]"; exit 2; }
for TARGET in "$@"; do
  echo "== Összevetés: $CANON <-> $TARGET"
  if [ ! -d "$TARGET" ]; then
    echo "  HIÁNYZÓ MAPPA: $TARGET"; DRIFT=1; continue
  fi
  for f in "$CANON"/*.md; do
    name="$(basename "$f")"
    if [ ! -f "$TARGET/$name" ]; then
      echo "  HIÁNYZIK: $name"; DRIFT=1
    elif ! diff -q "$f" "$TARGET/$name" >/dev/null 2>&1; then
      echo "  DRIFT:    $name"; DRIFT=1
    fi
  done
  for f in "$TARGET"/*.md; do
    [ -e "$f" ] || continue
    name="$(basename "$f")"
    [ -f "$CANON/$name" ] || { echo "  TÖBBLET (nincs a kanonikusban): $name"; DRIFT=1; }
  done
done
if [ "$DRIFT" -eq 0 ]; then echo "OK: 0 drift"; else echo "DRIFT — átvezetés kötelező a tanítási kör lezárása előtt."; fi
exit "$DRIFT"
