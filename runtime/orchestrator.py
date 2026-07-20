"""
A "fő session" szerepe a portolt rendszerben: lefuttatja a maestro-t VEZÉNYLÉS
módban, a szöveges vezénylési tervet gépileg végrehajtható lépéslistává alakítja,
majd sorban (vagy a jelölt lépéseknél párhuzamosan) lefuttatja a megnevezett
agenteket — pontosan úgy, ahogy a Claude Code-os eredetiben a fő session hajtja
végre a maestro tervét (a maestro maga NEM indít más agentet, l. agents/maestro.md).
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path

from agents import Agent, Runner
from pydantic import BaseModel

from runtime.loader import build_all_agents, load_all_agent_defs

MAX_RETRIES_PER_STEP = 2  # maestro.md A-üzemmód 14. pont: korlátos retry


class PlanStep(BaseModel):
    agent: str
    prompt: str
    success_gate: str


class DispatchPlan(BaseModel):
    steps: list[PlanStep]
    reasoning: str


@dataclass
class StepResult:
    step: PlanStep
    output: str
    status: str  # OK | BLOCK | NEEDS_INPUT | UNKNOWN
    attempts: int


def _extract_status(text: str) -> str:
    for line in reversed(text.strip().splitlines()):
        line = line.strip()
        if line.startswith("STATUS:"):
            value = line.split(":", 1)[1].strip()
            if value in {"OK", "BLOCK", "NEEDS_INPUT"}:
                return value
    return "UNKNOWN"


async def get_dispatch_plan(maestro_agent: Agent, task: str) -> DispatchPlan:
    """
    Lefuttatja a maestro-t, majd egy strukturált-kimenetű extractor-agenttel
    (terra tier — l. loader.resolve_model) gépi lépéslistává alakítja a szöveges
    vezénylési tervet. A maestro.md szándékosan szabad szöveges kimenetet ír elő
    (emberi olvashatóság); ez a lépés a "fő session értelmezi a tervet" analógja.
    """
    plan_result = await Runner.run(maestro_agent, task)
    free_text_plan = plan_result.final_output

    extractor = Agent(
        name="plan-extractor",
        instructions=(
            "A bemenet egy Maestro-vezénylési terv szabad szöveges formában. "
            "Alakítsd DispatchPlan struktúrává: minden lépéshez az agent NEVE "
            "(pontosan, ahogy a tervben szerepel — pl. 'qa-sentinel'), a PONTOS "
            "indító prompt, és a 'Kész akkor, ha' siker-kapu szövege. Ne "
            "változtass a terv tartalmán, csak formázz."
        ),
        model="gpt-5.6-nano",  # l. MODELS.md — placeholder, config/models.yaml felülírja
        output_type=DispatchPlan,
    )
    structured = await Runner.run(extractor, free_text_plan)
    return structured.final_output_as(DispatchPlan)


async def execute_step(agents: dict[str, Agent], step: PlanStep) -> StepResult:
    agent = agents.get(step.agent)
    if agent is None:
        return StepResult(step=step, output=f"[HIBA] Ismeretlen agent: {step.agent}", status="BLOCK", attempts=0)

    prompt = step.prompt
    for attempt in range(1, MAX_RETRIES_PER_STEP + 2):  # 1 kísérlet + max 2 retry
        result = await Runner.run(agent, prompt)
        output = result.final_output
        status = _extract_status(output)
        if status in {"OK", "NEEDS_INPUT"}:
            return StepResult(step=step, output=output, status=status, attempts=attempt)
        if attempt <= MAX_RETRIES_PER_STEP:
            prompt = (
                f"Az előző futásod kapuja bukott (STATUS: {status}). Eredeti feladat:\n{step.prompt}\n\n"
                f"Előző kimeneted:\n{output}\n\nJavítsd ki a hibát, és fusd le újra a kaput."
            )
    return StepResult(step=step, output=output, status=status, attempts=attempt)


async def run_mission(task: str, agents_dir: Path) -> list[StepResult]:
    agents = build_all_agents(agents_dir)
    maestro = agents.get("maestro")
    if maestro is None:
        raise RuntimeError("Nincs 'maestro' agent az agents/ mappában.")

    plan = await get_dispatch_plan(maestro, task)
    print(f"\n[TERV] {len(plan.steps)} lépés — indoklás: {plan.reasoning}\n")

    results: list[StepResult] = []
    for i, step in enumerate(plan.steps, start=1):
        print(f"[{i}/{len(plan.steps)}] -> {step.agent}")
        r = await execute_step(agents, step)
        print(f"    STATUS: {r.status} ({r.attempts} kísérlet)")
        results.append(r)
        if r.status == "BLOCK":
            print(f"    [MEGÁLLT] {step.agent} nem ért zöld kaput {r.attempts} kísérlet után. Eszkaláció szükséges.")
            break
        if r.status == "NEEDS_INPUT":
            print(f"    [FELHASZNÁLÓI DÖNTÉS KELL] {step.agent} jelentése:\n{r.output}\n")
            break
    return results


def run_mission_sync(task: str, agents_dir: Path) -> list[StepResult]:
    return asyncio.run(run_mission(task, agents_dir))
