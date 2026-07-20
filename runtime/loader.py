"""
Betölti az agents/*.md fájlokat (YAML frontmatter + Markdown body), és
OpenAI Agents SDK `Agent` objektumokat épít belőlük.

Frontmatter formátum (megegyezik az eredeti Claude Code-os agent-fájlokéval,
csak a `tools:` és `model:` értékek vannak portolva):
    ---
    name: maestro
    description: ...
    tools: read_file, glob_files, grep_files, bash_exec, write_file, edit_file
    model: sol
    ---
    <instructions markdown body>
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from agents import Agent

from runtime.tools import ALL_TOOLS

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_AGENTS_DIR = REPO_ROOT / "agents"
DEFAULT_MODELS_CONFIG = REPO_ROOT / "config" / "models.yaml"


@dataclass
class AgentDef:
    name: str
    description: str
    tool_names: list[str]
    tier: str
    instructions: str


def _parse_frontmatter(raw: str) -> tuple[dict, str]:
    """
    Sor-alapú (nem szigorú YAML) frontmatter-parser. Az agent-leírások gyakran
    tartalmaznak beágyazott kettőspontot (pl. 'Trigger: "x", "y"'), ami valódi
    YAML-parsert elhasalna a plain-scalar szabályok miatt — ugyanezt az egyszerű
    `kulcs: érték` (első kettőspontig) sémát követi a Claude Code-os eredeti
    frontmatter-értelmezés is, ezért itt szándékosan nem yaml.safe_load-ot használunk.
    """
    if not raw.startswith("---"):
        raise ValueError("Hiányzó frontmatter (a fájlnak '---'-tal kell kezdődnie).")
    _, fm_text, body = raw.split("---", 2)
    meta: dict[str, str] = {}
    for line in fm_text.splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, body.strip()


def load_agent_def(path: Path) -> AgentDef:
    raw = path.read_text(encoding="utf-8")
    meta, body = _parse_frontmatter(raw)
    tools_raw = meta.get("tools", "")
    tool_names = [t.strip() for t in tools_raw.split(",") if t.strip()] if tools_raw else []
    return AgentDef(
        name=meta["name"],
        description=meta.get("description", ""),
        tool_names=tool_names,
        tier=meta.get("model", "luna"),
        instructions=body,
    )


def load_all_agent_defs(agents_dir: Path = DEFAULT_AGENTS_DIR) -> dict[str, AgentDef]:
    defs = {}
    for path in sorted(agents_dir.glob("*.md")):
        try:
            d = load_agent_def(path)
        except (ValueError, KeyError) as exc:
            raise ValueError(f"Hibás agent-definíció: {path.name}: {exc}") from exc
        defs[d.name] = d
    return defs


def resolve_model(tier: str, config_path: Path = DEFAULT_MODELS_CONFIG) -> str:
    """
    sol/luna/terra tier -> tényleges OpenAI modell-azonosító.
    Elsőbbség: env var (MODEL_SOL/MODEL_LUNA/MODEL_TERRA) > config/models.yaml > hiba.
    L. MODELS.md — az alapértékek nem ellenőrzött placeholderek.
    """
    env_key = f"MODEL_{tier.upper()}"
    if env_key in os.environ:
        return os.environ[env_key]

    if not config_path.exists():
        raise FileNotFoundError(
            f"Nincs modell-config ({config_path}) és nincs {env_key} env var sem — "
            f"l. MODELS.md."
        )
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    tiers = cfg.get("tiers", {})
    if tier not in tiers:
        raise KeyError(f"Ismeretlen tier '{tier}' — várt: sol/luna/terra (l. MODELS.md).")
    return tiers[tier]


def build_agent(agent_def: AgentDef, config_path: Path = DEFAULT_MODELS_CONFIG) -> Agent:
    tools = []
    for tool_name in agent_def.tool_names:
        tool = ALL_TOOLS.get(tool_name)
        if tool is None:
            raise KeyError(
                f"'{agent_def.name}' agent ismeretlen tool-t hivatkozik: '{tool_name}' "
                f"(elérhető: {sorted(ALL_TOOLS)})"
            )
        tools.append(tool)
    model = resolve_model(agent_def.tier, config_path)
    return Agent(
        name=agent_def.name,
        instructions=agent_def.instructions,
        model=model,
        tools=tools,
    )


def build_all_agents(agents_dir: Path = DEFAULT_AGENTS_DIR) -> dict[str, Agent]:
    defs = load_all_agent_defs(agents_dir)
    return {name: build_agent(d) for name, d in defs.items()}
