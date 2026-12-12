# Návrhy značky Legacy Enterprises

> **Aktuálně: jen návrhy loga** → `logo-navrhy/index.html`. Užší výběr: **01 Čistý** (`logo-navrhy/uzsi-vyber/`).
> Kolo 5 (25–32, symboly vystihující podstatu Legacy) čeká na reakci; kola 2–4 nevybrána (kolo 4: 7/10). SVG barevné / bílé / černé.
> Celá identita se zpracuje až po výběru loga. Níže popsané směry A–C (kolo 1) majitel 12. 12. 2026 zamítl;
> soubory zůstávají jen pro záznam.

Tři směry vizuální identity. Přehled se vším na jednom místě: **`brand/index.html`** (otevřít v prohlížeči).

| Směr | Charakter | Symbol | Barvy | Písmo | Věta |
|---|---|---|---|---|---|
| **A · Klenák** | evoluce, bezpečná volba | klenák s písmenem L | Inkoust #0F2A44, Mosaz #B8893B, Vápenec #F3EFE6 | Lora + Inter | Firma, která drží i bez vás. |
| **B · Štafeta** | odvážná | dvě L předávající si čtverec | Smrk #0D4D3B, Signál #FF5A1F, Mlha #E3EFE9 | Schibsted Grotesk | Předání v nejlepší formě. |
| **C · Letokruhy** | emotivní | mimostředné letokruhy | Bordó #6B1D33, Dub #A8743F, Len #F1E9DC | Fraunces + Inter | Hodnota, která roste léta. |

## Co obsahuje každá složka (`a-klenak/`, `b-stafeta/`, `c-letokruhy/`)

- `logo/` – horizontální, na výšku, na tmavém, černé, symbol (barevný, bílý, černý), favicon, motiv; SVG (texty převedené na křivky) + PNG
- `tokens.css` – CSS proměnné barev a písem; `paleta.json` – HEX, RGB, orientační CMYK, podíl a role barev
- `sablony/` – `dopis.docx`, `report.docx`, `prezentace.pptx`, `podpis-emailu.html`
- `tiskoviny/` – `vizitka.pdf` (85 × 55 mm + 3 mm spadávka, 2 strany), `hlavickovy-papir.pdf` (A4)
- `nahledy/` – web, LinkedIn, vizitka, hlavičkový papír, náhledy šablon

## Písma

Všechna písma jsou zdarma (SIL Open Font License) a mají českou diakritiku. Statické řezy jsou v `fonts/`.
Pro šablony DOCX/PPTX je nainstalujte do počítače (dvojklik na soubor .ttf → Instalovat); názvy písem
v šablonách jsou „Lora SemiBold“, „Fraunces SemiBold“, „Schibsted Grotesk ExtraBold“, „Inter“ a „Schibsted Grotesk“.

## Než se značka zavede

1. Test na 5–8 majitelích firem (5 sekund na logo, druhý den: které si pamatují a co jim říká).
2. Rešerše ochranné známky (ÚPV, EUIPO, TMview), ideálně s patentovým zástupcem.
3. Finální doladění symbolu a wordmarku vybraného směru.
4. Zavedení naráz na všech kanálech a pak beze změn alespoň pět let.

CMYK hodnoty jsou orientační převod z RGB – před tiskem nechte ověřit tiskárnou. Telefon, IČO a adresát jsou ukázkové.

## Generování

```
npm run brand:logo   # kola 2–5: tools/brand/logos.py → logo-navrhy/
npm run brand        # kolo 1: fonts.py → build.py → render.mjs → office.py → portfolio.py (tools/brand/)
```

Potřebuje Python 3 (fontTools, uharfbuzz, python-docx, python-pptx, Pillow), Node s Playwrightem
a pro náhledy šablon LibreOffice + pdftoppm. Složka `brand/` se na web nenasazuje.
