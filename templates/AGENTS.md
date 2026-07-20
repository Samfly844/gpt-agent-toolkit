# AGENTS.md-váz (maestro C üzemmód)

<!-- Onboardingkor a felderített TÉNYLEGES konvenciókkal töltendő ki — minden állítás `fájl:sor` bizonyítékkal. Ami nem igazolt, nem kerül bele. -->

## Projekt
1 mondat: mi ez, kinek.

## Parancsok
- Fejlesztői indítás:
- Teszt:
- Lint/típusellenőrzés:
- Build/deploy:

## Architektúra röviden
- Fő mappák és felelősségük:
- Adatfolyam (kérés → válasz) 2-3 sorban:

## Kötelező konvenciók
- (hibaformátum, validáció, auth-minta, commit-stílus — mintahivatkozással)

## Tiltások / csapdák
- (projekt-specifikus, felderítésből: pl. "X táblát csak Y service írhat")

## Agent-vezénylés
A `.gpt-agent-toolkit/agents/` toolkit-agentek élnek (`python -m runtime.cli` futtatja); komplex feladatnál maestro-dispatch, domain-feladatnál a domain-specialista a vezető agent.
