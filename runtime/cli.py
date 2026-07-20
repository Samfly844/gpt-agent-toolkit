"""
Belépési pont: `python -m runtime.cli "feladat leírása" [--project PATH] [--mission] [--resume]`

  --project PATH   a projekt gyökere, ahol a fájl-/bash-eszközök dolgoznak (alapértelmezés: cwd)
  --mission        misszió-regisztráció: felveszi a projektet a continuity/missions.txt-be és
                    STATUS: ACTIVE-ra állítja a resume.md-t (l. maestro.md 🔒 FOLYTONOSSÁGI PROTOKOLL)
  --resume         a resume.md alapján folytatja (a watchdog ezzel indítja újra a folyamatot)
  --mission-done   misszió lezárása: STATUS: DONE + törlés a missions.txt-ből
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from runtime import continuity
from runtime.orchestrator import run_mission_sync


def main() -> int:
    parser = argparse.ArgumentParser(description="gpt-agent-toolkit — maestro-vezénylés futtatása")
    parser.add_argument("task", nargs="?", help="A feladat leírása (kihagyható --resume esetén)")
    parser.add_argument("--project", default=".", help="Projekt gyökere (alapértelmezés: cwd)")
    parser.add_argument("--mission", action="store_true", help="Misszió-regisztráció indításkor")
    parser.add_argument("--resume", action="store_true", help="Folytatás a resume.md alapján")
    parser.add_argument("--mission-done", action="store_true", help="Misszió lezárása")
    args = parser.parse_args()

    project_root = Path(args.project).resolve()
    os.environ["GPT_AGENT_TOOLKIT_PROJECT_ROOT"] = str(project_root)

    if args.mission_done:
        continuity.write_resume(project_root, mission_one_liner="lezárva", status="DONE", body_lines=[])
        continuity.unregister_mission(project_root)
        print(f"Misszió lezárva: {project_root}")
        return 0

    if args.resume:
        status = continuity.read_status(project_root)
        if status != "ACTIVE":
            print(f"Nincs folytatható (ACTIVE) misszió itt: {project_root} (STATUS={status})")
            return 0
        resume_file = continuity.resume_path(project_root)
        task = (
            f"Olvasd be a {resume_file} fájlt, és ha van befejezetlen munka, "
            f"folytasd pontosan onnan a maestro-vezénylést; a történetet és a "
            f"terveket ne olvasd újra (l. maestro.md 🔒 FOLYTONOSSÁGI PROTOKOLL 4. pont)."
        )
    else:
        if not args.task:
            parser.error("task kötelező, ha nincs --resume")
        task = args.task

    if args.mission or args.resume:
        continuity.register_mission(project_root)

    agents_dir = Path(__file__).resolve().parent.parent / "agents"
    run_mission_sync(task, agents_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
