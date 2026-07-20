# LEARNING_LOG — gpt-agent-toolkit

Ez a napló a `gpt-agent-toolkit` (OpenAI Agents SDK-s port) saját tanítási köreit rögzíti. A kanonikus Claude-eredeti (`claude-agent-toolkit` / `agent-toolkit`) saját `LEARNING_LOG.md`-je a forrás a Claude-specifikus tanulságokra — ide csak az e portra jellemző (OpenAI SDK, modell-tier, watchdog-portolás) tanulságok kerülnek.

Formátum: dátum | érintett agent/fájl | kiváltó eset | mi változott | miért.

## 2026-07-20 | [SELF] port létrehozása
Kiváltó eset: a felhasználó a Claude Code-os `agent-toolkit` (22 agent + maestro) teljes körű portolását kérte OpenAI-modellekre (sol/luna/terra tier-elnevezéssel), önálló GitHub-repóban.
Mi változott: mind a 22 agent-definíció frontmatterje (model: opus/sonnet/haiku → sol/luna/terra; tools: Read/Write/Edit/Bash/Glob/Grep/WebFetch/WebSearch/AskUserQuestion → OpenAI Agents SDK function_tool-nevek) + body-szintű tool-hivatkozások mechanikus cserével; a maestro.md 🔒 folytonossági protokollja kézzel átírva (Claude.ai kvóta-ablak-specifikus cron-logika → generikus, kontextus-kifutás elleni watchdog); új `runtime/` Python csomag (loader/tools/orchestrator/cli) épült az OpenAI Agents SDK-ra.
Miért: a Claude Code Task-tool-alapú subagent-dispatch nincs meg az OpenAI ökoszisztémában natívan — az OpenAI Agents SDK (`Agent`/`Runner`/`function_tool`/`handoffs`) a legközelebbi, ténylegesen futtatható megfelelő, ami megőrzi a maestro "terv készít, a fő folyamat hajtja végre" munkamegosztását.

## ⚠️ Ismert korlát (build-időpontban rögzítve)
A `config/models.yaml` és `.env.example` alapértékei (`gpt-5.6`, `gpt-5.6-mini`, `gpt-5.6-nano`) **nem ellenőrzött placeholderek** — a build időpontjában nem volt megbízható forrás a pontos OpenAI modell-azonosítókra. L. `MODELS.md`.
