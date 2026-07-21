# gpt-agent-toolkit

A [`claude-agent-toolkit`](https://github.com/Samfly844/claude-agent-toolkit) (Claude Code-os, `maestro` által vezényelt 24 subagent) portja **OpenAI modellekre**, futtatható Python-kódként az [OpenAI Agents SDK](https://github.com/openai/openai-agents-python)-ra építve.

A cél: az agentek ugyanúgy viselkedjenek, mint az eredeti Claude Code-os rendszerben (ugyanaz a szerepfelosztás, ugyanazok a kapuk és invariánsok, ugyanaz a `maestro` vezénylési/tanítási/onboarding logika) — csak a futtató motor és a modell-réteg cserélődött OpenAI-ra.

## Miben más, mint az eredeti

| | Claude-eredeti (`claude-agent-toolkit`) | Ez a port |
|---|---|---|
| Futtató | Claude Code CLI (beépített Task-tool subagent-dispatch) | Python + [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) (`runtime/`) |
| Modell-tier | haiku / sonnet / opus | **terra / luna / sol** (l. [MODELS.md](MODELS.md)) |
| Agent-eszközök | Read, Write, Edit, Bash, Glob, Grep, WebFetch, WebSearch, AskUserQuestion | `read_file`, `write_file`, `edit_file`, `bash_exec`, `glob_files`, `grep_files`, `web_fetch`, `web_search`, `ask_user` (`runtime/tools.py`) |
| Ütemezett újraindítás | Claude-session + Windows Task Scheduler (`continuity/watchdog.ps1`) | Python-folyamat + OS-ütemező (`continuity/watchdog.py`) |
| Agent-definíciók formátuma | `.claude/agents/*.md` (YAML frontmatter + Markdown) | `agents/*.md` — **ugyanaz a formátum**, csak a `tools:`/`model:` értékek portolva |

A 24 agent Markdown-fájljának **tartalma (szerepük, szabályaik, kapuik, invariánsaik) változatlan** — csak a Claude Code-specifikus eszköz- és modellnevek lettek lecserélve a fenti táblázat szerint.

## ⚠️ Fontos, mielőtt élesben használod

**A `config/models.yaml` és `.env.example` alapértékei (`gpt-5.6`, `gpt-5.6-mini`, `gpt-5.6-nano`) nem ellenőrzött placeholderek.** A build időpontjában nem volt megbízható forrásom a pontos, aktuális OpenAI modell-azonosítókra. Nézd meg a ténylegesen elérhető modelleket itt: https://platform.openai.com/docs/models, és írd át a `.env` fájlban (l. lent). Részletek: [MODELS.md](MODELS.md).

## Telepítés

```bash
git clone https://github.com/Samfly844/gpt-agent-toolkit
cd gpt-agent-toolkit

# Linux/macOS:
scripts/install.sh [--project <projekt-gyökér>] [--dry-run]
# Windows:
powershell -ExecutionPolicy Bypass -File scripts\install.ps1 [-Project <projekt-gyökér>] [-DryRun]

cp .env.example .env
# .env: OPENAI_API_KEY kitöltése, MODEL_SOL/MODEL_LUNA/MODEL_TERRA ellenőrzése (l. MODELS.md)
```

Kézi alternatíva: `pip install -r requirements.txt`, majd `agents/` másolása a projekted gyökerébe (`.gpt-agent-toolkit/agents/`) vagy `~/.gpt-agent-toolkit/agents/`-be.

## Használat

```bash
python -m runtime.cli "vezényeld le: építs egy /api/appointments végpontot" --project /path/to/target/repo --mission
```

Ez lefuttatja a `maestro`-t VEZÉNYLÉS módban, a szöveges tervet strukturált lépéslistává alakítja, majd sorban végrehajtja a megnevezett agenteket (`runtime/orchestrator.py`) — pontosan úgy, ahogy az eredetiben a Claude Code fő session hajtja végre a maestro tervét (a maestro maga nem indít más agentet, l. `agents/maestro.md`).

A `--mission` kapcsoló regisztrálja a missziót a folytonossági protokollhoz (l. lent); ha nem kell auto-resume, elhagyható.

## A zenekar

Lásd az eredeti toolkit felsorolását — a szerepek, triggerek és vezénylési minták változatlanok, csak a fájlok itt `agents/` alatt élnek `terra`/`luna`/`sol` tier-jelöléssel Claude `haiku`/`sonnet`/`opus` helyett:

- **Vezénylés**: `maestro`
- **Folyamat-réteg**: `wargame-planner` / `wargame-auditor` / `wargame-executor`
- **Építők**: `ui-virtuoso`, `backend-virtuoso`, `data-virtuoso`
- **Támogató réteg**: `spec-writer`, `docs-scribe`, `copy-sentinel`, `perf-auditor`
- **Őrök**: `security-sentinel`, `qa-sentinel`, `release-sentinel`
- **Domain-specialisták**: `sales-virtuoso`, `social-virtuoso`, `video-virtuoso`, `medical-virtuoso`, `dental-virtuoso`, `legal-virtuoso`, `accounting-virtuoso`, `voice-virtuoso`

## Folytonossági protokoll (auto-resume)

A `maestro.md` 🔒 FOLYTONOSSÁGI PROTOKOLL szakasza írja le a szabályokat; a gépi oldalt a `runtime/continuity.py` (resume.md + missions.txt kezelés) és a `continuity/watchdog.py` adja. A watchdogot regisztráld egyszer:

```bash
# Windows:
powershell -ExecutionPolicy Bypass -File continuity\install_watchdog.ps1
# Linux/macOS:
continuity/install_watchdog.sh
```

15 percenként ellenőrzi az aktív (`STATUS: ACTIVE`) missziókat, és API-költség nélkül újraindítja a félbeszakadt `python -m runtime.cli --resume` folyamatot, látható konzolablakban.

## Architektúra

```
agents/          — 24 agent-definíció (YAML frontmatter + Markdown instructions)
runtime/
  loader.py      — agents/*.md -> OpenAI Agents SDK Agent objektum
  tools.py       — function_tool implementációk (fájl-IO, bash, web, ask_user) — PROJECT_ROOT-ra sandboxolva
  orchestrator.py— maestro terv -> strukturált lépéslista -> végrehajtás, kapu-fegyelemmel (max 2 retry)
  cli.py         — belépési pont (python -m runtime.cli)
  continuity.py  — resume.md / missions.txt olvasás-írás
continuity/
  watchdog.py    — OS-ütemezőből indított, API-hívás nélküli auto-resume ellenőrző
  install_watchdog.*
config/models.yaml — sol/luna/terra tier -> tényleges OpenAI modell-azonosító
templates/        — AGENTS.md-váz, METRICS.md, project-context.md (maestro C üzemmód kimenete)
evals/            — agent-eval forgatókönyvek (változatlan, nem Claude-specifikus)
```

## Biztonsági alapok

- Fájl-eszközök (`read_file`/`write_file`/`edit_file`/`glob_files`/`grep_files`) `PROJECT_ROOT`-ra sandboxolva — path traversal elutasítva.
- `bash_exec` destruktívnak tűnő parancsoknál (`rm -rf`, `git push --force`, `git reset --hard`, `DROP/TRUNCATE TABLE` stb.) explicit `confirmed=True`-t követel, amit csak felhasználói jóváhagyás után adhat át a hívó agent.
- `ask_user` nem-interaktív (pl. watchdog-indított) futtatásban `[NEEDS_INPUT]` jelzést ad, nem blokkol némán.

Ez a projekt-független kockázatelemzési alapelv követése (GDPR/biztonsági szempontok minden kódolt feature-nél) — nem csak dokumentum-szinten, hanem valós kódbeli kontrollként.
