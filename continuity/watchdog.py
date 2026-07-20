"""
gpt-agent-toolkit folytonossági watchdog (a Claude Code-os continuity/watchdog.ps1 portja).

Cél: egy félbeszakadt maestro-misszió (crash, kontextusablak-kifutás, kézi leállítás)
AKKOR IS újrainduljon, ha a `python -m runtime.cli` folyamat időközben leállt.
Üresjáratban nulla API-költség: csak ACTIVE misszió esetén indít új folyamatot,
LÁTHATÓ konzolablakban (hogy az emberi jóváhagyást igénylő lépések — pl. bash_exec
megerősítés — ne akadjanak el észrevétlenül).

Telepítés (egyszer):
  Windows: continuity/install_watchdog.ps1 (Task Scheduler, 15 percenként)
  Linux/macOS: continuity/install_watchdog.sh (cron, */15 * * * *)

Használat (a maestro.md 🔒 FOLYTONOSSÁGI PROTOKOLL szerint):
  - Misszió elején: a repó abszolút útja bekerül a ~/.gpt-agent-toolkit/continuity/missions.txt-be
    (ezt a `runtime/cli.py --mission` végzi), és a <repo>/.superpowers/resume.md első sora "STATUS: ACTIVE"
  - Misszió végén: első sor "STATUS: DONE" + a repó törlése a missions.txt-ből (`--mission-done`)
"""

from __future__ import annotations

import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path.home() / ".gpt-agent-toolkit" / "continuity"
REGISTRY = BASE / "missions.txt"
DOUBLE_LAUNCH_GUARD = timedelta(hours=4.5)


def _log(repo: Path, message: str) -> None:
    log_path = repo / ".superpowers" / "watchdog.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} {message}\n")


def _recently_launched(repo: Path) -> bool:
    lock = repo / ".superpowers" / "watchdog.lock"
    if not lock.exists():
        return False
    try:
        last = datetime.fromisoformat(lock.read_text(encoding="utf-8").strip())
    except ValueError:
        return False
    return datetime.now() < last + DOUBLE_LAUNCH_GUARD


def _mark_launched(repo: Path) -> None:
    lock = repo / ".superpowers" / "watchdog.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text(datetime.now().isoformat(), encoding="utf-8")


def _is_active(repo: Path) -> bool:
    resume = repo / ".superpowers" / "resume.md"
    if not resume.exists():
        return False
    first_line = resume.read_text(encoding="utf-8").splitlines()[0] if resume.stat().st_size else ""
    return first_line.strip() == "STATUS: ACTIVE"


def _launch_resume(repo: Path) -> None:
    """Látható konzolablakban indítja a `python -m runtime.cli --resume` folyamatot."""
    toolkit_root = Path(__file__).resolve().parent.parent
    cmd = [sys.executable, "-m", "runtime.cli", "--resume", "--project", str(repo)]
    if sys.platform == "win32":
        subprocess.Popen(
            cmd,
            cwd=toolkit_root,
            creationflags=subprocess.CREATE_NEW_CONSOLE,  # type: ignore[attr-defined]
        )
    else:
        # Linux/macOS: legjobb erőfeszítéssel egy terminál-emulátorban; ha nincs,
        # legalább egy háttérfolyamatként fut (a felhasználó a naplóban látja).
        subprocess.Popen(cmd, cwd=toolkit_root)


def run_once() -> int:
    if not REGISTRY.exists():
        return 0
    launched = 0
    for line in REGISTRY.read_text(encoding="utf-8").splitlines():
        repo = Path(line.strip())
        if not line.strip() or not repo.exists():
            continue
        if not _is_active(repo):
            continue
        if _recently_launched(repo):
            continue
        _mark_launched(repo)
        _log(repo, "INDÍTÁS (látható ablak, resume)")
        _launch_resume(repo)
        launched += 1
    return launched


if __name__ == "__main__":
    n = run_once()
    print(f"watchdog: {n} misszió újraindítva")
