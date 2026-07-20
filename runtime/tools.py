"""
Function-tool implementations az agent-definíciók (agents/*.md frontmatter `tools:` sora)
Claude Code-os beépített eszközeinek OpenAI Agents SDK megfelelőiként.

Megfeleltetés (l. MODELS.md és a port_agents.py transzformáció):
  Read -> read_file   Write -> write_file   Edit -> edit_file
  Bash -> bash_exec    Glob -> glob_files    Grep -> grep_files
  WebFetch -> web_fetch   WebSearch -> web_search   AskUserQuestion -> ask_user

Biztonsági alapelv (a felhasználó globális kockázatelemzési szabálya minden projektre
érvényes — l. felhasználói CLAUDE.md): a fájl-eszközök a PROJECT_ROOT-ra vannak
sandboxolva (path traversal védelem), a bash_exec destruktívnak tűnő parancsoknál
explicit megerősítést követel, a hálózati eszközök nincsenek titkosítatlan
credential-forgalomra tervezve.
"""

from __future__ import annotations

import fnmatch
import os
import re
import subprocess
from pathlib import Path

from agents import function_tool

# A projekt gyökere — a fájl- és bash-eszközök ezen kívülre nem nyúlhatnak.
# A CLI (runtime/cli.py) --project kapcsolóval állítja be futáskor.
PROJECT_ROOT = Path(os.environ.get("GPT_AGENT_TOOLKIT_PROJECT_ROOT", ".")).resolve()

_DESTRUCTIVE_PATTERNS = [
    r"\brm\s+-rf\b",
    r"\bgit\s+push\s+--force\b",
    r"\bgit\s+reset\s+--hard\b",
    r"\bgit\s+clean\s+-f",
    r"\bdrop\s+table\b",
    r"\btruncate\s+table\b",
    r"\bDELETE\s+FROM\b.*(?<!WHERE.{0,200})$",
]


def _resolve_in_root(path: str) -> Path:
    """Feloldja a path-ot a PROJECT_ROOT alá; ValueError, ha kilógna belőle."""
    candidate = (PROJECT_ROOT / path).resolve() if not Path(path).is_absolute() else Path(path).resolve()
    try:
        candidate.relative_to(PROJECT_ROOT)
    except ValueError as exc:
        raise ValueError(
            f"Elutasítva: '{path}' a PROJECT_ROOT ({PROJECT_ROOT}) határán kívülre mutat."
        ) from exc
    return candidate


def looks_destructive(command: str) -> bool:
    return any(re.search(p, command, re.IGNORECASE) for p in _DESTRUCTIVE_PATTERNS)


@function_tool
def read_file(path: str) -> str:
    """Fájl tartalmának beolvasása a projekt gyökeréhez képest relatív (vagy abszolút, de gyökéren belüli) útvonalról."""
    target = _resolve_in_root(path)
    if not target.exists():
        return f"[HIBA] Nem létezik: {path}"
    return target.read_text(encoding="utf-8", errors="replace")


@function_tool
def write_file(path: str, content: str) -> str:
    """Fájl teljes tartalmának felülírása (létrehozza, ha nem létezik)."""
    target = _resolve_in_root(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"OK: {len(content)} karakter írva ide: {path}"


@function_tool
def edit_file(path: str, old_string: str, new_string: str) -> str:
    """Pontos string-csere egy fájlban (old_string-nek egyedinek kell lennie a fájlban)."""
    target = _resolve_in_root(path)
    if not target.exists():
        return f"[HIBA] Nem létezik: {path}"
    text = target.read_text(encoding="utf-8")
    count = text.count(old_string)
    if count == 0:
        return f"[HIBA] old_string nem található ebben: {path}"
    if count > 1:
        return f"[HIBA] old_string {count}-szer fordul elő ebben: {path} — adj meg egyedi kontextust."
    target.write_text(text.replace(old_string, new_string, 1), encoding="utf-8")
    return f"OK: 1 csere végrehajtva ebben: {path}"


@function_tool
def glob_files(pattern: str) -> list[str]:
    """Fájlok keresése glob-mintával (pl. '**/*.py') a projekt gyökeréhez képest."""
    matches = sorted(str(p.relative_to(PROJECT_ROOT)) for p in PROJECT_ROOT.glob(pattern) if p.is_file())
    return matches[:200]


@function_tool
def grep_files(pattern: str, glob_hint: str = "**/*") -> list[str]:
    """Reguláris kifejezés keresése fájlokban; visszaadja a 'fájl:sor: szöveg' találatokat (max 200)."""
    regex = re.compile(pattern)
    results: list[str] = []
    for path in PROJECT_ROOT.glob(glob_hint):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for i, line in enumerate(text.splitlines(), start=1):
            if regex.search(line):
                results.append(f"{path.relative_to(PROJECT_ROOT)}:{i}: {line.strip()}")
                if len(results) >= 200:
                    return results
    return results


@function_tool
def bash_exec(command: str, confirmed: bool = False) -> str:
    """
    Shell-parancs futtatása a projekt gyökerében. Destruktívnak tűnő parancsoknál
    (rm -rf, git push --force, git reset --hard, DROP/TRUNCATE TABLE stb.) csak
    confirmed=True mellett fut le — ezt a hívó agentnek a felhasználói jóváhagyás
    után kell átadnia, sosem a saját döntéseként.
    """
    if looks_destructive(command) and not confirmed:
        return (
            "[BLOKKOLVA] Ez a parancs destruktívnak tűnik. Kérj explicit felhasználói "
            "jóváhagyást (ask_user), majd hívd újra confirmed=True-val."
        )
    try:
        proc = subprocess.run(
            command,
            shell=True,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return "[HIBA] Timeout (120s) — a parancs túl sokáig futott."
    out = proc.stdout[-4000:]
    err = proc.stderr[-2000:]
    return f"exit={proc.returncode}\nSTDOUT:\n{out}\nSTDERR:\n{err}"


@function_tool
def web_fetch(url: str) -> str:
    """URL tartalmának letöltése (csak GET, csak olvasás)."""
    import urllib.request

    try:
        with urllib.request.urlopen(url, timeout=20) as resp:  # noqa: S310 — csak GET, felhasználó-vezérelt URL
            body = resp.read(200_000)
        return body.decode("utf-8", errors="replace")
    except Exception as exc:  # noqa: BLE001 — a hívó agentnek szöveges hibát adunk vissza, nem dobunk
        return f"[HIBA] web_fetch sikertelen: {exc}"


@function_tool
def ask_user(question: str, options: list[str] | None = None) -> str:
    """
    Emberi döntést igénylő kérdés feltevése. Interaktív CLI-futtatásban a konzolon
    kér választ; nem-interaktív (pl. watchdog-indított) futtatásban NEEDS_INPUT jelzést
    ad vissza — a maestro STATUS: NEEDS_INPUT záró sora ekkor kötelező.
    """
    if not os.isatty(0):
        opts = f" (opciók: {', '.join(options)})" if options else ""
        return f"[NEEDS_INPUT] Nem-interaktív futtatás — a kérdés megválaszolatlan: {question}{opts}"
    print(f"\n[KÉRDÉS] {question}")
    if options:
        for i, opt in enumerate(options, start=1):
            print(f"  {i}. {opt}")
    return input("Válasz: ")


ALL_TOOLS = {
    "read_file": read_file,
    "write_file": write_file,
    "edit_file": edit_file,
    "glob_files": glob_files,
    "grep_files": grep_files,
    "bash_exec": bash_exec,
    "web_fetch": web_fetch,
    "ask_user": ask_user,
}

try:
    from agents import WebSearchTool

    ALL_TOOLS["web_search"] = WebSearchTool()
except ImportError:  # pragma: no cover — régebbi SDK-verzióban esetleg nincs hosted web search
    pass
