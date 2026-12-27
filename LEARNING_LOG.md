# LEARNING_LOG — gpt-agent-toolkit

Ez a napló a `gpt-agent-toolkit` (OpenAI Agents SDK-s port) saját tanítási köreit rögzíti. A kanonikus Claude-eredeti (`claude-agent-toolkit` / `agent-toolkit`) saját `LEARNING_LOG.md`-je a forrás a Claude-specifikus tanulságokra — ide csak az e portra jellemző (OpenAI SDK, modell-tier, watchdog-portolás) tanulságok kerülnek.

Formátum: dátum | érintett agent/fájl | kiváltó eset | mi változott | miért.

## 2026-07-20 | [SELF] port létrehozása
Kiváltó eset: a felhasználó a Claude Code-os `agent-toolkit` (22 agent + maestro) teljes körű portolását kérte OpenAI-modellekre (sol/luna/terra tier-elnevezéssel), önálló GitHub-repóban.
Mi változott: mind a 22 agent-definíció frontmatterje (model: opus/sonnet/haiku → sol/luna/terra; tools: Read/Write/Edit/Bash/Glob/Grep/WebFetch/WebSearch/AskUserQuestion → OpenAI Agents SDK function_tool-nevek) + body-szintű tool-hivatkozások mechanikus cserével; a maestro.md 🔒 folytonossági protokollja kézzel átírva (Claude.ai kvóta-ablak-specifikus cron-logika → generikus, kontextus-kifutás elleni watchdog); új `runtime/` Python csomag (loader/tools/orchestrator/cli) épült az OpenAI Agents SDK-ra.
Miért: a Claude Code Task-tool-alapú subagent-dispatch nincs meg az OpenAI ökoszisztémában natívan — az OpenAI Agents SDK (`Agent`/`Runner`/`function_tool`/`handoffs`) a legközelebbi, ténylegesen futtatható megfelelő, ami megőrzi a maestro "terv készít, a fő folyamat hajtja végre" munkamegosztását.

## ⚠️ Ismert korlát (build-időpontban rögzítve)
A `config/models.yaml` és `.env.example` alapértékei (`gpt-5.6`, `gpt-5.6-mini`, `gpt-5.6-nano`) **nem ellenőrzött placeholderek** — a build időpontjában nem volt megbízható forrás a pontos OpenAI modell-azonosítókra. L. `MODELS.md`.

## 2026-07-21 — 19. kör (port a kanonikus toolkitből): code-scout + review-sentinel

A `Samfly844/Ai-engineering-agent-system` külső agent-rendszer gap-elemzéséből két fedetlen szerep került be, plusz egy sablon és 7 sebészi maestro-edit. Részletes indoklás és az ELUTASÍTOTT elemek listája a kanonikus `agent-toolkit/LEARNING_LOG.md` azonos dátumú bejegyzésében.

- **code-scout** (ÚJ, `model: luna`) — READ-ONLY feladat-szintű felderítés `fájl:sor` bizonyítékkal; írás kizárólag a hívó által megadott jelentés-fájlba.
- **review-sentinel** (ÚJ, `model: sol`, nincs `write_file`/`edit_file`) — független korrektség/regresszió-review + cél-visszafejtéses `PASS`/`PARTIAL`/`FAIL` verdikt; anti-önigazolás szabály: bizonyíték hiánya `PARTIAL`, nem `PASS`.
- **templates/TASK-BRIEF.md** (ÚJ sablon) — 6 szekciós kötelező átadási brief.
- **maestro** `[SELF]` — 7 sebészi edit (zenekar, A/1 minták, A/7 sablon-hivatkozás, A/9 review-gazda, A/13 független dispatch-prompt, A/16 **fájl-diszjunkt** párhuzamosítás, description 21→23). A port-specifikus szövegek (`.gpt-agent-toolkit/` útvonalak, `ask_user`, a runtime-alapú 🔒 folytonossági protokoll) VÁLTOZATLANOK — a portolásnál a kanonikus fájl rámásolása tilos, csak sebészi edit.

## 2026-07-21 — 20. tanítási kör: a szinkron-kapu hamis blokkolásának megszüntetése

Kiváltó eset: a 19. kör mini-retrójában jelzett #1 és #2 tétel. A `sync-check.sh` bármilyen eltérést `exit 1`-gyel zárt, így a projekt-mappában a 8 szándékosan nem telepített domain-specialista és az idegen `grader.md` miatt **soha nem tudott zöldre menni**. A maestro B/4 („jelzett drift mellett a tanítási kör nem zárható le") ezzel együtt garantáltan rutinszerű felülbírálattá vált volna: egy mindig piros lámpát senki nem néz, és onnantól egy VALÓDI drift is átcsúszik ugyanazon a legyintésen.

| Módszer | Kiváltó eset | Változás | Indok |
|---|---|---|---|
| **scripts/sync-check.sh** | 15 jelzésből 9 szándékos állapotot büntetett | Whitelist-támogatás: célmappánkénti `.syncignore` (`missing <glob>` / `extra <glob>`) + `ALLOW_MISSING`/`ALLOW_EXTRA` env-változók; a whitelistelt tételek `ok (…)` sorként jelennek meg és nem állítanak exit-kódot. **Tartalmi eltérés (DRIFT) SOHA nem whitelistelhető** — az a script valódi tárgya. Új záró sor: hány szándékos eltérés lett elnémítva | A kapu csak akkor jelzés, ha zöldre tud menni; a némítás explicit, verziózott és felülvizsgálható (fájlban áll), nem az operátor fejében |
| **maestro** `[SELF]` B/4 | a szabály nem tett különbséget blokkoló és szándékos eltérés közt | Pontosítás: „**blokkoló drift** — a mindkét helyen meglévő fájl TARTALMI eltérése — mellett a kör nem zárható le"; a szándékos eltérés a `.syncignore`-ba kerül, és **a jelzés figyelmen kívül hagyása tilos** | A whitelist nem kiskapu: új szándékos eltérést rögzíteni kell, nem legyinteni rá |
| **maestro** `[SELF]` Telepítettség-kapu (ÚJ szakasz) | a kanonikus maestro 23 agentet említ, de a célhely lehet részhalmaz; a user-szinten ráadásul 30+ idegen `gsd-*` agent él, átfedő szerepekkel | Új szakasz a zenekar-felsorolás alatt: vezénylési terv ELŐTT ellenőrizni kell a ténylegesen telepített agenteket, a tervben csak létező agent-név szerepelhet, és **csak toolkit-agent-név** — idegen agent kizárólag a felhasználó explicit kérésére | Nem telepített agent nevére dispatch-elni garantált hibakör; a névtér-átfedés rossz agent-választáshoz vezet (19. kör mini-retró #2) |
| **6 valódi drift átvezetve** (projekt-szint) | `copy-sentinel`, `data-virtuoso`, `security-sentinel`, `ui-virtuoso`, `wargame-auditor` kizárólag a `description:` sorban tért el (a kanonikus tömörített változat = tudatos token-optimalizálás, mert a description minden sessionbe betöltődik); `maestro` a description + a domain-specialista sor | Kanonikus → projekt átvezetés. Kivétel megőrizve: a `security-sentinel` projekt-példányában élő „csak read-only auditra a security-reviewer való" pontosítás visszavezetve a KANONIKUSBA, hogy ne csússzon szét újra | A kanonikus a forrás; az értékes helyi kiegészítés nem elveszik, hanem felfelé vándorol |
| **10 valódi drift + 4 hiány átvezetve** (user-szint) | a user-szintű készlet nem testreszabás volt, hanem **elavult**: pl. `backend-virtuoso` 4581 bájt a kanonikus 7844 helyett — hiányzott belőle a `model:` frontmatter, 7 szabály és a kötelező `STATUS:` zárósor is | Teljes kanonikus készlet (24 fájl) telepítve user-szintre (mentés a művelet előtt), + `.syncignore` a `gsd-*`, `security-reviewer`, `grader`, `statusline-setup` idegen agentekre | Egy `STATUS:` sor nélküli agent kimenetét a hívó orchestrátor nem tudja parancsból ellenőrizni — a kapu csendben kiesett |

**Eredmény:** `sync-check.sh` mindkét célmappára `exit 0` (43 szándékos eltérés whitelistelve, 0 blokkoló drift). A GPT-portban ugyanez a script- és szabály-változás átvezetve.

**Marad nyitva (19. kör mini-retró #3):** a „gépileg ellenőrizhető kritérium" szabály négy helyen él (maestro A/2, A/12, `spec-writer.md`, `templates/TASK-BRIEF.md`) — ha a METRICS adatai szétcsúszást mutatnak, egy kanonikus megfogalmazásra kell egységesíteni.

## 2026-07-22 — 21. tanítási kör: a GPT-rendszer maradék hasznos anyaga (titok-higiénia + hatókör-fegyelem)

Kiváltó eset: a 19. körben megnyitott `Ai-engineering-agent-system` integráció második, záró átnézése. A hat szerepkörből és két protokollból az elsőnek átvett három elem (`researcher`→code-scout, `code-reviewer`+`verifier`→review-sentinel, `TASK-BRIEF`) után grep-alapú ellenőrzéssel kerestük, mi maradt tényleg lefedetlen — nem emlékezetből, hanem bizonyítékkal.

**Két valódi rés, mindkettő tool-szinten nem kényszeríthető, csak definícióban él:**

| Módszer | Kiváltó eset | Változás | Indok |
|---|---|---|---|
| **backend-virtuoso** 1. fázis 14. (ÚJ) | `grep -ril "titko\|secret"` a 24 kanonikus agentből csak 4-et talált (dental, medical, release-sentinel, security-sentinel) — az építőkből teljesen hiányzott | Titok- és PII-higiénia, **csatorna-specifikusan**: (a) teljes `req.body`/`req.headers` kilogolása hibaágon, (b) külső szolgáltatás nyers hibaválaszának továbbadása, (c) másik tenant létezését eláruló hibaüzenet. Naplóba ID, ne érték; hard-kódolt titok-fallback tilos | A generikus „ne írj titkot logba" halott betű — az agent úgyis nem *akart*. Csak a konkrét szivárgási csatorna megnevezése változtat viselkedést |
| **data-virtuoso** 5. fázis (ÚJ bullet) | a PII-maszkolás megvolt, de a mentett artefaktum nem: query-script, riport-fájl, `docs/`-definíció | A kimenet mint szivárgási csatorna: connection string/DB-jelszó sosem a mentett scriptbe (env-hivatkozás), teljes prod-tábla exportja fájlba csak explicit jóváhagyás + tárolási hely kimondása után | A riport verziókezelt és megosztott artefaktum — ugyanolyan felület, mint a forráskód |
| **qa-sentinel** 1. fázis 10. (ÚJ) | a teszt-adat higiénia sehol nem szerepelt | Fixture/factory nem tartalmazhat éles kulcsot/tokent vagy prod-ból másolt valós PII-t; a teszt-adat generált és felismerhetően szintetikus | A GPT-forrás három csatornát nevez meg (log, **tesztadat**, dokumentáció) — a második nálunk teljesen hiányzott |
| **backend-virtuoso** 0. fázis 4. / **data-virtuoso** 4. fázis 4. (ÚJ) | `grep -rin "refaktor\|scope creep"` → **nulla találat** az egész készletben | „Legkisebb teljes változtatás": független refaktor nem keverhető bele — de a szabály **jelentési kötelezettséggel** párosítva: a hatókörön kívül észlelt hibát tilos csendben javítani ÉS tilos elhallgatni (backend: zárójelentés külön sora; data: Anomália-szekció) | Tiltás önmagában rosszabb a betegségnél: az agent a talált hibát lenyelné, hogy ne tágítsa a hatókört. A hatókör-tágítás és az elhallgatás egyaránt hiba |
| **qa-sentinel** 2. fázis 4. (ÚJ) | ugyanez a szabály QA-ra fordítva | A tesztelt produkciós kódot nem a qa-sentinel javítja: hibánál BUKÓ reprodukáló teszt + jelentés, fix nélkül; explicit „javítsd is" esetén a teszt-diff és a fix-diff külön | A prod-kód átírása azért, hogy a teszt zöld legyen, elrejti a hibát és összemossa a generátor–validátor szerepet (1.5 fázis) |

**Elutasított elemek (bizonyítékkal, miért NEM):** a 6-szerepkörös lineáris `orchestrator→…→verifier` lánc → maestro A/1-17 (kapukkal, modell-rétegzéssel, korlátos retryval) szigorúbb; „átadás = saját felelősségi kör" → A/16 fájl-diszjunkt; „reviewer ne fogadja el az executor önértékelését" → A/13; „ismeretlen kódbázisnál researcherrel kezdj" → A/1; input-validáció/szerveroldali auth/tenant-hatókör → backend-virtuoso 1. fázis + spec-writer 1.3; rollback destruktív előtt → data-virtuoso 4. fázis + release-sentinel; „legalább egy jogosulatlan teszteset" → backend-virtuoso 4/2, qa-sentinel 0/3 + 1/6, review-sentinel 6. és 4.

**Külön elutasítva mint invariáns-gyengítés:** a GPT lezárási kapuja („nincs nyitott *kritikus vagy magas* súlyosságú finding") **gyengébb**, mint a maestro A/9 („minden findinget javítani kell — a minor is, »majd később« nem elfogadható"). Egy külső forrásból átvett szabály nem írhat felül szigorúbb meglévőt pusztán azért, mert újabban került elénk.

**Kör-limit:** a B/7 szerint egy körben legfeljebb 3 agent-definíció módosítható — ezért a két szabály **együtt**, ugyanabba a 3 fájlba került (backend-virtuoso, data-virtuoso, qa-sentinel), nem szabályonként szétosztva. A `docs-scribe` titok-higiéniája és a spec-writer kompatibilitási hatás-mezője (GPT planner 3.: „adatmodell-, API-, migrációs- és **kompatibilitási** hatások") a következő körbe marad.

**Marad nyitva:** (1) a 20. körben user-szintre telepített kanonikus készlet **2026-07-22 05:53-kor regresszált**: 10 fájl visszaállt az elavult, `model:` frontmatter és `STATUS:` zárósor nélküli verzióra (azonos mtime = külső tömeges írás, nem a mi munkánk). Az újratelepítés előtt a kiváltó okot kell megtalálni, különben harmadszor is elveszik; (2) 19. kör mini-retró #3 (a „gépileg ellenőrizhető kritérium" négy helyen) továbbra is csak METRICS-jelzésre nyitandó.

## 2026-07-22 — 22. tanítási kör: a GPT-integráció lezárása (docs-titok + spec-szintű kompatibilitás)

Kiváltó eset: a 21. kör kör-limitje (B/7, max 3 definíció) miatt kimaradt két tétel. Ezzel az `Ai-engineering-agent-system` integrációja lezárul: a forrás minden eleme vagy átvéve, vagy bizonyítékkal elutasítva.

| Módszer | Kiváltó eset | Változás | Indok |
|---|---|---|---|
| **docs-scribe** 0. fázis 3. (ÚJ) | a GPT biztonsági minimuma három csatornát nevez meg (log, tesztadat, **dokumentáció**); a harmadik a 21. körben nem fért bele | Env-változó NÉVVEL és szereppel dokumentálandó, **soha az értékével**; setup/runbook-oldalra nem kerül valós connection string, kulcs, teszt-fiók jelszó; bemásolt log/hibaüzenet maszkolva; ADR-példa kitalált adat | A `docs/` verziókezelt és gyakran publikus felület — ugyanaz a kockázati osztály, mint a forráskód |
| **docs-scribe** 0. fázis 4. (ÚJ) | a puszta tiltás félrevezető záráshoz vezetne: az agent kitörli a titkot a doc-ból és zölden jelent | **Ha a titok már commitolva volt, a törlés nem javítás** — a git historyban marad. Kötelező `STATUS: BLOCK` + a pontos hely (fájl:sor + commit) + annak kimondása, hogy **rotálni** kell. A rotációt a docs-scribe nem végzi el (Tiltások), de a hiányát nem hallgathatja el | Enélkül a kapu hamis zöldet ad: a doc tiszta, a kulcs kint van. A „javítottam" és a „biztonságos" nem ugyanaz |
| **spec-writer** 2. fázis 6. (ÚJ, + description) | a GPT planner 3. pontja („adatmodell-, API-, migrációs- **és kompatibilitási** hatások") — nálunk csak a migráció-igény szerepelt | Kötelező **Kompatibilitási hatás** mező, akkor is, ha a válasz „nincs": ki fogyasztja ma (mobil kliens, külső integráció, webhook-fogadó, kimenő link/QR, mentett exportformátum), a változás additív vagy törő, törőnél az átállási út, adatmodellnél a meglévő sorok sorsa (default/backfill/NULL-tűrés). Bizonyíték kötelező: grep a fogyasztó kódra | Ez a `backend-virtuoso` 1/8 mobil-kompatibilitási kapujának **spec-szintű párja**: builder-szinten már drága, mert a kód készen áll. A kompatibilitási kérdésnek a spec-fázisban kell először felmerülnie |

**Az integráció zárómérlege** (6 szerepkör + 2 protokoll): átvéve `researcher`→**code-scout** (19. kör), `code-reviewer`+`verifier`→**review-sentinel** (19. kör), `TASK-BRIEF`→**templates/TASK-BRIEF.md** (19. kör), a biztonsági minimum három csatornája → **backend/data-virtuoso, qa-sentinel** (21. kör) + **docs-scribe** (22. kör), a hatókör-fegyelem → **három építő** (21. kör), a planner kompatibilitási pontja → **spec-writer** (22. kör). Elutasítva: a lineáris 6-szerepkörös lánc (maestro A/1-17 szigorúbb), az `orchestrator`/`planner`/`executor` szerepek (lefedettek), és a lezárási kapu critical/high-küszöbe (**invariáns-gyengítés** a maestro A/9-hez képest).

**Módszertani tanulság a körből:** a „mi hiányzik" kérdést háromszor is grep-pel döntöttük el, nem emlékezetből — és mindháromszor mást adott, mint a benyomás (`refaktor` → 0 találat 24 fájlban; `titok|secret` → 4 találat, egyik sem építő agent). A gap-elemzés bizonyíték-kötelessége ugyanaz, mint az agent-jelentéseké.

**Marad nyitva:** (1) a user-szintű készlet 2026-07-22 05:53-as regressziója (10 fájl) — az újratelepítés előtt a kiváltó okot kell megtalálni; (2) 19. kör mini-retró #3 (a „gépileg ellenőrizhető kritérium" négy helyen él) — továbbra is csak METRICS-jelzésre nyitandó.

## 2026-07-22 — repó-szinkron helyreállítás (nem tanítási kör: agent-definíció nem változott)

A `Samfly844/claude-agent-toolkit` (a README-k és a CLAUDE.md szerinti kanonikus forrás) hat napra lemaradt: 2026-07-16-tól minden tanítási kör ebben a drop-in repóban futott le, és a másikba nem került át. A tartalmi ellenőrzés szerint ott **10 agent-definíció** (8 domain-specialista + `code-scout`, `review-sentinel`), 3 sablon, a `sync-check.sh` whitelist-támogatása és a 12–20. kör teljes naplója hiányzott — mind pótolva (ottani commit: `e8368ca`).

**Általános tanulság — a kapu, ami nem tud megbukni, nem kapu:**
1. Ami két helyen él, az szét fog csúszni, hacsak nincs rá **gépi** ellenőrzés. Az agent-fájlok kaptak `sync-check.sh`-t és szinkronban maradtak; a repó-szintű tükrözésre nem volt kapu, és pontosan az csúszott el. A kézi „ne felejtsd el átvezetni" szabály hat nap alatt bukott.
2. A meglévő kapukat **negatív kontrollal kell tesztelni**: szándékosan elrontani valamit, és megnézni, hogy tényleg megbukik-e. A másik repó `repo-lint.sh`-ja szóközös útvonalon 226 hamis hibát dobott (`for f in $(...)` word splitting) — vagyis hónapok óta vagy nem futott, vagy mindig piros volt, ami ugyanaz a hatás: senki nem néz rá. (Az agent-toolkit `sync-check.sh`-ja idézőjelezett globot használ — `for f in "$CANON"/*.md` —, ezért ez a hiba itt nem áll fenn: szóközt tartalmazó célmappával futtatva helyesen működik, ellenőrizve.)
3. A **névleges és a tényleges igazságforrás szétválása** önmagában is finding: ha a dokumentáció X-et nevezi kanonikusnak, de a munka Y-ban folyik, az elhitt szinkron rosszabb, mint a bevallott két-forrásúság.

## 2026-12-26 | ui-virtuoso
- Kiváltó eset: az `adamdev.hu` landing felülvizsgálatánál a főoldal túl sok szöveget és részletet tartalmazott, és a felhasználó kérte a linkelt szolgáltatás-aloldalak beépítését a skillbe minden környezetben.
- Változás: `agents/ui-virtuoso.md` (4. fázis: `Linkelt aloldalak landinghez`).
- Indok: a jövőbeli landingek alapból tiszták, szellősek maradnak, és valódi, ellenőrzött belső aloldal-struktúrát kapnak.

## 2026-12-27 | ui-virtuoso
- Kiváltó eset: az `adamdev.hu` görgetős portré-hero és oldalváltó effektek építése közben azonosított minták (állókép dolly-in pislogó videó helyett, `landing-effects-vault` fekete többfoltos tintafolyás és könyv-/újságlapozó sarokfelhajtás pontos `scrollY` visszatéréssel, portré körüli `+` csomópontok).
- Változás: `agents/ui-virtuoso.md` (3. és 4. fázis) + `evals/agent-evals.md` (`UV-P1`–`UV-P3`).
- Indok: mindkét toolkit és a GitHub-tükör szinkronban maradjon több gépen is.
