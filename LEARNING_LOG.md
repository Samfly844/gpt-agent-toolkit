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

## 2026-07-21 — 16. tanítási kör: a szinkron-kapu hamis blokkolásának megszüntetése

Kiváltó eset: a 15. kör mini-retrójában jelzett #1 és #2 tétel. A `sync-check.sh` bármilyen eltérést `exit 1`-gyel zárt, így a projekt-mappában a 8 szándékosan nem telepített domain-specialista és az idegen `grader.md` miatt **soha nem tudott zöldre menni**. A maestro B/4 („jelzett drift mellett a tanítási kör nem zárható le") ezzel együtt garantáltan rutinszerű felülbírálattá vált volna: egy mindig piros lámpát senki nem néz, és onnantól egy VALÓDI drift is átcsúszik ugyanazon a legyintésen.

| Módszer | Kiváltó eset | Változás | Indok |
|---|---|---|---|
| **scripts/sync-check.sh** | 15 jelzésből 9 szándékos állapotot büntetett | Whitelist-támogatás: célmappánkénti `.syncignore` (`missing <glob>` / `extra <glob>`) + `ALLOW_MISSING`/`ALLOW_EXTRA` env-változók; a whitelistelt tételek `ok (…)` sorként jelennek meg és nem állítanak exit-kódot. **Tartalmi eltérés (DRIFT) SOHA nem whitelistelhető** — az a script valódi tárgya. Új záró sor: hány szándékos eltérés lett elnémítva | A kapu csak akkor jelzés, ha zöldre tud menni; a némítás explicit, verziózott és felülvizsgálható (fájlban áll), nem az operátor fejében |
| **maestro** `[SELF]` B/4 | a szabály nem tett különbséget blokkoló és szándékos eltérés közt | Pontosítás: „**blokkoló drift** — a mindkét helyen meglévő fájl TARTALMI eltérése — mellett a kör nem zárható le"; a szándékos eltérés a `.syncignore`-ba kerül, és **a jelzés figyelmen kívül hagyása tilos** | A whitelist nem kiskapu: új szándékos eltérést rögzíteni kell, nem legyinteni rá |
| **maestro** `[SELF]` Telepítettség-kapu (ÚJ szakasz) | a kanonikus maestro 23 agentet említ, de a célhely lehet részhalmaz; a user-szinten ráadásul 30+ idegen `gsd-*` agent él, átfedő szerepekkel | Új szakasz a zenekar-felsorolás alatt: vezénylési terv ELŐTT ellenőrizni kell a ténylegesen telepített agenteket, a tervben csak létező agent-név szerepelhet, és **csak toolkit-agent-név** — idegen agent kizárólag a felhasználó explicit kérésére | Nem telepített agent nevére dispatch-elni garantált hibakör; a névtér-átfedés rossz agent-választáshoz vezet (15. kör mini-retró #2) |
| **6 valódi drift átvezetve** (projekt-szint) | `copy-sentinel`, `data-virtuoso`, `security-sentinel`, `ui-virtuoso`, `wargame-auditor` kizárólag a `description:` sorban tért el (a kanonikus tömörített változat = tudatos token-optimalizálás, mert a description minden sessionbe betöltődik); `maestro` a description + a domain-specialista sor | Kanonikus → projekt átvezetés. Kivétel megőrizve: a `security-sentinel` projekt-példányában élő „csak read-only auditra a security-reviewer való" pontosítás visszavezetve a KANONIKUSBA, hogy ne csússzon szét újra | A kanonikus a forrás; az értékes helyi kiegészítés nem elveszik, hanem felfelé vándorol |
| **10 valódi drift + 4 hiány átvezetve** (user-szint) | a user-szintű készlet nem testreszabás volt, hanem **elavult**: pl. `backend-virtuoso` 4581 bájt a kanonikus 7844 helyett — hiányzott belőle a `model:` frontmatter, 7 szabály és a kötelező `STATUS:` zárósor is | Teljes kanonikus készlet (24 fájl) telepítve user-szintre (mentés a művelet előtt), + `.syncignore` a `gsd-*`, `security-reviewer`, `grader`, `statusline-setup` idegen agentekre | Egy `STATUS:` sor nélküli agent kimenetét a hívó orchestrátor nem tudja parancsból ellenőrizni — a kapu csendben kiesett |

**Eredmény:** `sync-check.sh` mindkét célmappára `exit 0` (43 szándékos eltérés whitelistelve, 0 blokkoló drift). A GPT-portban ugyanez a script- és szabály-változás átvezetve.

**Marad nyitva (15. kör mini-retró #3):** a „gépileg ellenőrizhető kritérium" szabály négy helyen él (maestro A/2, A/12, `spec-writer.md`, `templates/TASK-BRIEF.md`) — ha a METRICS adatai szétcsúszást mutatnak, egy kanonikus megfogalmazásra kell egységesíteni.
