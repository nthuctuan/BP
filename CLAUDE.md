# Paměť projektu (pro Claude Code a další přispěvatele)

Repozitář obsahuje dva statické weby a sadu AI agentů:

- `/` – **Legacy Enterprises** (pre-exit příprava a prodej MSP; CZ, `en/`, `vi/`)
- `/legent/` – **Legent AI** (AI agenti a automatizace pro MSP; CZ, `legent/en/`)
- `/legent-agents/` – sada agentů Legent AI (Node.js, Claude API), koncept v `legent-agents/docs/KONCEPT.md`

## Rozhodnutí majitele (závazná)

- **Univerze a Viets jsou zrušené plány (6. 12. 2026).** Na webech, v dokumentech, PDF ani v textech je
  nezmiňovat a nepřidávat zpět. Divize **Venture Studio** zůstává, ale bez konkrétních produktů
  (teze studia + partnerství); zda ji ponechat, je otevřená otázka č. 11 v `docs/OPEN-QUESTIONS.md`.
- **Branding (12. 12. 2026):** návrhy celé identity A Klenák, B Štafeta, C Letokruhy majitel zamítl. Od teď
  navrhovat **jen jednoduchá loga** (`brand/logo-navrhy/`, generátor `tools/brand/logos.py`); celou identitu
  (paleta, šablony, tiskoviny) dělat až po schválení konkrétního loga. Web zatím zůstává v původní modré se zlatou.
  **Užší výběr** (seznam potenciálních verzí): **01 Čistý** – `SHORTLIST` v `tools/brand/logos.py`, soubory
  v `brand/logo-navrhy/uzsi-vyber/`. Kola 2 (02–08, kromě 01) a 3 (09–16, styly písma) nevybrána;
  kolo 4 (17–24, obrazové symboly) hodnoceno 7/10 – graficky dobré, ale příliš obecné vůči podstatě firmy.
  Kolo 5 (25–32, symboly podstaty): líbily se **myšlenky 26 Odkaz** (legacy = odkaz = článek řetězu) a
  **28 Včas** (přesýpací hodiny, příprava 18–36 měsíců předem), ne jejich provedení. Kolo 6 (33–42) čeká na
  reakci: tyto myšlenky v moderním provedení + jejich spojení + nové moderní směry. Logo má vystihovat podstatu Legacy.
- Vietnamská stránka `vi/index.html` zůstává – je o službách Legacy Enterprises pro vietnamské podnikatele
  v ČR (nástupnictví, prodej firmy), ne o platformě Viets.

## Konvence

- Čisté HTML/CSS/JS bez frameworku, fonty self-hosted, žádné cookies, žádné externí skripty.
- Hlavička a patička se needitují ve stránkách: `tools/partials/<web>/*.html` → `npm run build`.
- Firemní údaje v `site.config.json`; chybějící údaje jsou označené `[doplnit]` (viz `docs/OPEN-QUESTIONS.md`).
- Pravidla kontroly faktur (`legent-agents/src/validators`, `src/rules`) se buildem kopírují do
  `legent/assets/js/agents/` – needitovat kopie.
- Před commitem: `npm test` (web) a `cd legent-agents && npm test` (agenti).
- Texty v češtině, ověřitelná čísla se zdrojem, žádné nepodložené sliby.
- Plán a log prací: `docs/ROADMAP.md`; výsledky testů: `docs/QA-REPORT.md`.
