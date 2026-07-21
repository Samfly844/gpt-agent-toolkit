# TASK-BRIEF — <feladat neve>

> Ez a kötelező minimális átadási sablon: minden agent ezt a kontextust kapja meg fájlként (útvonallal a dispatch-promptban), nem a promptba másolva. Töltsd ki minden szekciót; az üresen hagyott szekció nem „nem releváns", hanem hiányzó döntés.

## 1. Cél
Egy mondatban a kívánt, a felhasználó számára érzékelhető eredmény. Nem technikai lépés, hanem következmény.

## 2. Hatókör
- **Érintett területek/fájlok:**
- **Kizárt területek (explicit):** — amit szándékosan NEM érintünk, hogy a hatókör-csúszás látható legyen.

## 3. Kész akkor, ha
Gépileg ellenőrizhető kritériumok: **parancs / teszt / assert + a várt kimenet**. Az ellenőrző agent ez ellen mér, nem a végrehajtó önbevallása ellen.

- [ ] `<parancs>` → várt kimenet: `<...>`
- [ ] `<teszt-fájl vagy assert>` → zöld
- [ ] ...

Ami így nem ellenőrizhető, az `[UNVERIFIED]` jelölést kap + ledger-sort — és **NEM kapu**.

## 4. Korlátok és kockázatok
- **Adatvédelem / megőrzés / törlés (GDPR):**
- **Jogosultságok és tenant-izoláció:**
- **Biztonság (input-validáció, titkok, naplózás, rate limit, audit):**
- **Rendelkezésre állás, teljesítmény, visszaállíthatóság (backup/rollback):**

Ha a feladat auth-ot, jogosultságot, pénzmozgást, tenant-adatot vagy PII-t érint: a PRE-CODE threat-model kapu (security-sentinel az építő agent ELŐTT) kötelező.

## 5. Bizonyítékok és döntések
- **Meglévő viselkedés / forrás:** `fájl:sor` hivatkozásokkal
- **Elfogadott feltételezések:** (nevesítve, hogy később cáfolható legyen)
- **Nyitott kérdések:** `[PLACEHOLDER]` jelöléssel

## 6. Vezénylési adatok
- **Javasolt agent(ek) és sorrend:** lépésenként agent + ajánlott modell-tier
- **Párhuzamosítható lépések:** csak **fájl-diszjunkt** lépések futhatnak egyszerre
- **Ledger / resume útvonalak:**

---

**Szabály:** az agent üzleti vagy biztonsági követelményt tényként soha ne egészítsen ki. A nem blokkoló feltételezést nevezze meg; a kockázatos vagy hatókört módosító kérdést eszkalálja.
