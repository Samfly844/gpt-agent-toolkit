#!/usr/bin/env bash
# Szinkron-ellenőrző: a toolkit-repó .claude/agents/ tartalmát (kanonikus tükör)
# veti össze a projekt- és/vagy user-szintű agents-mappákkal (maestro B/4).
#
# Használat: scripts/sync-check.sh <projekt-agents-mappa> [user-agents-mappa]
# Kilépés: 0 = nincs blokkoló eltérés; 1 = blokkoló drift; 2 = hibás hívás.
#
# Blokkoló vs. szándékos eltérés
# ------------------------------
# BLOKKOLÓ mindig: a kanonikusban ÉS a célmappában is meglévő fájl TARTALMI eltérése
#   (DRIFT) — ilyenkor a két példány szétcsúszott, dönteni kell, melyik a helyes.
# NEM blokkoló, ha whitelistelve van: hiányzó fájl (a célhely szándékosan részhalmaz,
#   pl. egy projektnek nem kell a 8 domain-specialista) és többlet-fájl (idegen, nem
#   toolkit-eredetű agent, pl. skill-creator `grader.md`).
# Ok: ha a script a szándékos eltérések miatt SOHA nem tud zöldre menni, a maestro B/4
#   kapuja rutinszerű felülbírálattá válik ("ez a szokásos zaj") — és akkor egy VALÓDI
#   drift is átcsúszik ugyanazon a legyintésen. Egy mindig piros lámpát senki nem néz.
#
# Whitelist forrásai (a kettő összeadódik):
#   1) `.syncignore` fájl A CÉLMAPPA SZÜLŐJÉBEN (pl. `.claude/agents` -> `.claude/.syncignore`;
#      az agents-mappába nem-.md fájl NEM kerülhet, mert az agent-betöltő azt is beolvassa)
#      — soronként `missing <minta>` vagy `extra <minta>`
#      (`#` komment, üres sor megengedett; a <minta> shell-glob, pl. `*-virtuoso.md`).
#   2) `ALLOW_MISSING` / `ALLOW_EXTRA` környezeti változók — szóközzel elválasztott minták,
#      minden célmappára érvényesek. Pl.:
#         ALLOW_EXTRA="grader.md" scripts/sync-check.sh ~/.claude/agents
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CANON="$ROOT/agents"
DRIFT=0
ALLOWED=0
ALLOW_MISSING="${ALLOW_MISSING:-}"
ALLOW_EXTRA="${ALLOW_EXTRA:-}"

[ $# -lt 1 ] && { echo "Használat: $0 <projekt-agents-mappa> [user-agents-mappa]"; exit 2; }
[ -d "$CANON" ] || { echo "HIBA: nincs kanonikus mappa: $CANON"; exit 2; }

# matches <fájlnév> <minta-lista> -> 0, ha bármelyik glob illeszkedik
matches() {
  local name="$1"; shift
  local pat
  for pat in $*; do
    # shellcheck disable=SC2254
    case "$name" in $pat) return 0 ;; esac
  done
  return 1
}

# read_ignore <célmappa> <kulcs: missing|extra> -> a minták szóközzel elválasztva
read_ignore() {
  # FONTOS: a .syncignore a célmappa SZÜLŐJÉBEN van, nem az agents-mappában —
  # az agent-betöltő az agents-mappa teljes tartalmát olvassa, oda nem-.md fájl nem kerülhet.
  local dir="$1" key="$2" file="$(dirname "$1")/.syncignore" k p
  [ -f "$file" ] || return 0
  while read -r k p _; do
    case "$k" in ''|'#'*) continue ;; esac
    [ "$k" = "$key" ] && [ -n "${p:-}" ] && printf '%s ' "$p"
  done < "$file"
}

for TARGET in "$@"; do
  echo "== Összevetés: $CANON <-> $TARGET"
  if [ ! -d "$TARGET" ]; then
    echo "  HIÁNYZÓ MAPPA: $TARGET"; DRIFT=1; continue
  fi

  allow_missing="$ALLOW_MISSING $(read_ignore "$TARGET" missing)"
  allow_extra="$ALLOW_EXTRA $(read_ignore "$TARGET" extra)"

  for f in "$CANON"/*.md; do
    name="$(basename "$f")"
    if [ ! -f "$TARGET/$name" ]; then
      if matches "$name" "$allow_missing"; then
        echo "  ok (szándékos hiány):   $name"; ALLOWED=$((ALLOWED+1))
      else
        echo "  HIÁNYZIK: $name"; DRIFT=1
      fi
    elif ! diff -q "$f" "$TARGET/$name" >/dev/null 2>&1; then
      # Tartalmi eltérés SOHA nem whitelistelhető — ez a script valódi tárgya.
      echo "  DRIFT:    $name"; DRIFT=1
    fi
  done

  for f in "$TARGET"/*.md; do
    [ -e "$f" ] || continue
    name="$(basename "$f")"
    [ -f "$CANON/$name" ] && continue
    if matches "$name" "$allow_extra"; then
      echo "  ok (idegen, engedett):  $name"; ALLOWED=$((ALLOWED+1))
    else
      echo "  TÖBBLET (nincs a kanonikusban): $name"; DRIFT=1
    fi
  done
done

[ "$ALLOWED" -gt 0 ] && echo "-- $ALLOWED szándékos eltérés whitelistelve (.syncignore / ALLOW_MISSING / ALLOW_EXTRA)"
if [ "$DRIFT" -eq 0 ]; then
  echo "OK: 0 blokkoló drift"
else
  echo "DRIFT — átvezetés kötelező a tanítási kör lezárása előtt."
fi
exit "$DRIFT"
