"""
Folytonossági protokoll segédfüggvényei — a maestro.md 🔒 FOLYTONOSSÁGI PROTOKOLL
szakaszának gépi oldala: resume.md írás/olvasás, missions.txt regisztráció.

A `continuity/watchdog.py` ezeket a fájlformátumokat olvassa API-hívás (modellköltség)
nélkül, ezért itt a formátum stabilitása fontosabb, mint a kényelem.
"""

from __future__ import annotations

from pathlib import Path

USER_HOME_TOOLKIT_DIR = Path.home() / ".gpt-agent-toolkit"
MISSIONS_FILE = USER_HOME_TOOLKIT_DIR / "continuity" / "missions.txt"
RESUME_RELATIVE_PATH = Path(".superpowers") / "resume.md"


def resume_path(project_root: Path) -> Path:
    return project_root / RESUME_RELATIVE_PATH


def read_status(project_root: Path) -> str | None:
    """Visszaadja a resume.md első sorának STATUS-értékét ('ACTIVE'/'DONE'), vagy None, ha nincs fájl."""
    p = resume_path(project_root)
    if not p.exists():
        return None
    first_line = p.read_text(encoding="utf-8").splitlines()[0] if p.stat().st_size else ""
    if first_line.startswith("STATUS:"):
        return first_line.split(":", 1)[1].strip()
    return None


def write_resume(project_root: Path, mission_one_liner: str, status: str, body_lines: list[str]) -> None:
    """
    Felülírja a resume.md-t. `status` 'ACTIVE' vagy 'DONE'. `body_lines` a maestro.md
    1. pontja szerinti tartalom (kész lépések, következő lépés, fájl-hivatkozások) —
    ez a hívó (maestro-vezénylés) felelőssége, itt csak formázunk és írunk.
    """
    p = resume_path(project_root)
    p.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"STATUS: {status}", f"MISSION: {mission_one_liner}", "", *body_lines]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def register_mission(project_root: Path) -> None:
    MISSIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    existing = set(MISSIONS_FILE.read_text(encoding="utf-8").splitlines()) if MISSIONS_FILE.exists() else set()
    existing.add(str(project_root.resolve()))
    MISSIONS_FILE.write_text("\n".join(sorted(existing)) + "\n", encoding="utf-8")


def unregister_mission(project_root: Path) -> None:
    if not MISSIONS_FILE.exists():
        return
    existing = set(MISSIONS_FILE.read_text(encoding="utf-8").splitlines())
    existing.discard(str(project_root.resolve()))
    MISSIONS_FILE.write_text("\n".join(sorted(existing)) + ("\n" if existing else ""), encoding="utf-8")


def list_active_missions() -> list[Path]:
    if not MISSIONS_FILE.exists():
        return []
    roots = [Path(line) for line in MISSIONS_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [r for r in roots if read_status(r) == "ACTIVE"]
