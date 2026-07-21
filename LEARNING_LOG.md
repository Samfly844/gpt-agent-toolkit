# LEARNING_LOG — gpt-agent-toolkit

Ez a napló a `gpt-agent-toolkit` (OpenAI Agents SDK-s port) saját tanítási köreit rögzíti. A kanonikus Claude-eredeti (`claude-agent-toolkit` / `agent-toolkit`) saját `LEARNING_LOG.md`-je a forrás a Claude-specifikus tanulságokra — ide csak az e portra jellemző (OpenAI SDK, modell-tier, watchdog-portolás) tanulságok kerülnek.

Formátum: dátum | érintett agent/fájl | kiváltó eset | mi változott | miért.

## 2026-07-20 | [SELF] port létrehozása
Kiváltó eset: a felhasználó a Claude Code-os `agent-toolkit` (22 agent + maestro) teljes körű portolását kérte OpenAI-modellekre (sol/luna/terra tier-elnevezéssel), önálló GitHub-repóban.
Mi változott: mind a 22 agent-definíció frontmatterje (model: opus/sonnet/haiku → sol/luna/terra; tools: Read/Write/Edit/Bash/Glob/Grep/WebFetch/WebSearch/AskUserQuestion → OpenAI Agents SDK function_tool-nevek) + body-szintű tool-hivatkozások mechanikus cserével; a maestro.md 🔒 folytonossági protokollja kézzel átírva (Claude.ai kvóta-ablak-specifikus cron-logika → generikus, kontextus-kifutás elleni watchdog); új `runtime/` Python csomag (loader/tools/orchestrator/cli) épült az OpenAI Agents SDK-ra.
Miért: a Claude Code Task-tool-alapú subagent-dispatch nincs meg az OpenAI ökoszisztémában natívan — az OpenAI Agents SDK (`Agent`/`Runner`/`function_tool`/`handoffs`) a legközelebbi, ténylegesen futtatható megfelelő, ami megőrzi a maestro "terv készít, a fő folyamat hajtja végre" munkamegosztását.

## ⚠️ Ismert korlát (build-időpontban rögzítve)
A `config/models.yaml` és `.env.example` alapértékei (`gpt-5.6`, `gpt-5.6-mini`, `gpt-5.6-nano`) **nem ellenőrzött placeholderek** — a build időpontjában nem volt megbízható forrás a pontos OpenAI modell-azonosítókra. L. `MODELS.md`.

## 2026-07-21 — 15. kör (port a kanonikus toolkitből): code-scout + review-sentinel

A `Samfly844/Ai-engineering-agent-system` külső agent-rendszer gap-elemzéséből két fedetlen szerep került be, plusz egy sablon és 7 sebészi maestro-edit. Részletes indoklás és az ELUTASÍTOTT elemek listája a kanonikus `agent-toolkit/LEARNING_LOG.md` azonos dátumú bejegyzésében.

- **code-scout** (ÚJ, `model: luna`) — READ-ONLY feladat-szintű felderítés `fájl:sor` bizonyítékkal; írás kizárólag a hívó által megadott jelentés-fájlba.
- **review-sentinel** (ÚJ, `model: sol`, nincs `write_file`/`edit_file`) — független korrektség/regresszió-review + cél-visszafejtéses `PASS`/`PARTIAL`/`FAIL` verdikt; anti-önigazolás szabály: bizonyíték hiánya `PARTIAL`, nem `PASS`.
- **templates/TASK-BRIEF.md** (ÚJ sablon) — 6 szekciós kötelező átadási brief.
- **maestro** `[SELF]` — 7 sebészi edit (zenekar, A/1 minták, A/7 sablon-hivatkozás, A/9 review-gazda, A/13 független dispatch-prompt, A/16 **fájl-diszjunkt** párhuzamosítás, description 21→23). A port-specifikus szövegek (`.gpt-agent-toolkit/` útvonalak, `ask_user`, a runtime-alapú 🔒 folytonossági protokoll) VÁLTOZATLANOK — a portolásnál a kanonikus fájl rámásolása tilos, csak sebészi edit.
