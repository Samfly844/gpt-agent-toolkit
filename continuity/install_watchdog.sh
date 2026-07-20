#!/usr/bin/env bash
# gpt-agent-toolkit watchdog telepítése cron-ba (Linux/macOS).
# Használat: ./continuity/install_watchdog.sh
set -euo pipefail

TOOLKIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="$(command -v python3 || command -v python)"

if [ -z "$PYTHON_BIN" ]; then
  echo "Nem található python3/python a PATH-on. Telepítsd előbb a függőségeket (pip install -r requirements.txt)." >&2
  exit 1
fi

CRON_LINE="*/15 * * * * $PYTHON_BIN $TOOLKIT_ROOT/continuity/watchdog.py >> $HOME/.gpt-agent-toolkit/continuity/watchdog.cron.log 2>&1"
MARKER="# gpt-agent-toolkit-watchdog"

( crontab -l 2>/dev/null | grep -v "$MARKER" ; echo "$CRON_LINE $MARKER" ) | crontab -

echo "Telepítve: cron bejegyzés, 15 percenként futtatja a watchdog.py-t."
echo "Ellenőrzés: crontab -l | grep gpt-agent-toolkit"
echo "Eltávolítás: crontab -l | grep -v gpt-agent-toolkit-watchdog | crontab -"
