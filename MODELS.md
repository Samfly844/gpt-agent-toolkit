# Modell-rétegzés — sol / luna / terra

A toolkit (a Claude Code-os `claude-agent-toolkit` mintájára) három erősségi tierben gondolkodik minden agent-diszpécselésnél. Az eredeti Claude-rétegzés `haiku → sonnet → opus` volt; ez a port ugyanazt a hármas struktúrát viszi át OpenAI modellekre, a következő névvel:

| Tier    | Szerep                                   | Claude-megfelelő | Env var       | Alapérték (placeholder) |
|---------|-------------------------------------------|-------------------|---------------|--------------------------|
| `sol`   | legerősebb / legdrágább — komplex tervezés, záró-review, security audit | opus (ill. Fable 5) | `MODEL_SOL`   | `gpt-5.6` |
| `luna`  | közepes — normál építő/implementációs munka | sonnet            | `MODEL_LUNA`  | `gpt-5.6-mini` |
| `terra` | leggyorsabb/legolcsóbb — mechanikus, rövid, jól definiált munka | haiku             | `MODEL_TERRA` | `gpt-5.6-nano` |

## ⚠️ Fontos: az alapértékek nem ellenőrzött placeholderek

A build időpontjában (2026-07-20) nem volt megbízható, ellenőrzött forrásom a "GPT-5.6" pontos OpenAI modell-azonosítóira (nincs API-hozzáférésem ellenőrizni, mi a jelenlegi hivatalos modellnév-készlet). A fenti `gpt-5.6` / `gpt-5.6-mini` / `gpt-5.6-nano` **kitalált helykitöltők a tier-struktúra bemutatására** — **ne indíts velük éles futtatást**.

Mielőtt használod:
1. Nézd meg a ténylegesen elérhető modelleket: https://platform.openai.com/docs/models
2. Válaszd ki, melyik felel meg nálad a sol/luna/terra szerepnek (erősség/ár/sebesség alapján)
3. Írd át a `.env` fájlban (l. `.env.example`) a három env var értékét — a kódban máshol NEM kell módosítani semmit, a `runtime/loader.py` ezekből olvas.

## Hol használódik a tier

Minden `agents/*.md` fájl frontmatterjében a `model:` mező `sol`, `luna` vagy `terra` értéket vesz fel (az eredeti Claude-agent `model:` mezőjének 1:1 megfeleltetése: opus→sol, sonnet→luna, haiku→terra). A `runtime/loader.py` ezt olvassa és `config/models.yaml` (vagy env var) alapján fordítja tényleges OpenAI modell-azonosítóra az `Agent(model=...)` létrehozásakor.
