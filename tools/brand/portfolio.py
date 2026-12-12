"""Portfolio stránka se všemi návrhy brandingu → brand/index.html (relativní cesty k náhledům).

Spouštět po build.py, render.mjs a office.py:  python3 tools/brand/portfolio.py
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRAND = os.path.join(ROOT, 'brand')
DIRS = json.load(open(os.path.join(BRAND, 'smery.json')))


def lum(hex_):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def svg(d, name, label=None):
    s = open(os.path.join(BRAND, d, 'logo', name + '.svg')).read().strip()
    s = re.sub(r'<title>.*?</title>', '', s)
    s = re.sub(r' width="[\d.]+" height="[\d.]+"', '', s, count=1)
    if label:
        s = s.replace('aria-label="Legacy Enterprises"', f'aria-label="{label}"')
    return s


PRIMARY = {'a-klenak': '#0F2A44', 'b-stafeta': '#0D4D3B', 'c-letokruhy': '#6B1D33'}
GROUND = {'a-klenak': '#F3EFE6', 'b-stafeta': '#FFFFFF', 'c-letokruhy': '#F1E9DC'}
TEXT = {'a-klenak': '#0F2A44', 'b-stafeta': '#111614', 'c-letokruhy': '#26211F'}
ACCENT = {'a-klenak': '#B8893B', 'b-stafeta': '#FF5A1F', 'c-letokruhy': '#A8743F'}
DISPLAY = {'a-klenak': ("'Lora',serif", 600), 'b-stafeta': ("'Schibsted Grotesk',sans-serif", 800), 'c-letokruhy': ("'Fraunces',serif", 600)}
BODY = {'a-klenak': "'Inter',sans-serif", 'b-stafeta': "'Schibsted Grotesk',sans-serif", 'c-letokruhy': "'Inter',sans-serif"}
WHY = {
    'a-klenak': ('Nejbezpečnější volba: navazuje na dnešní tmavě modrou a zlatou, takže přechod je levný a nikoho nepřekvapí. '
                 'Klenák dává starým barvám vlastní tvar, který si lze zapamatovat.',
                 'Modrá se zlatou a patkové písmo používá velká část poradenských a M&A firem. Odlišit se půjde hlavně tvarem klenáku, ne barvou.'),
    'b-stafeta': ('Nejvýraznější a nejsnáz zapamatovatelný: dvě L se dají nakreslit zpaměti za pět sekund a oranžová v kategorii nikdo nemá.',
                  'Pro část majitelů kolem šedesáti může působit příliš „start-upově“. Symbol lze napoprvé číst i jako „L7“ – vyzkoušet na zákaznících.'),
    'c-letokruhy': ('Nejsilnější příběh: letokruhy přirozeně znamenají roky práce a dědictví, a přitom nejsou klišé jako dub, štít nebo podání rukou. '
                    'Bordó je v kategorii vzácná, motiv funguje jako logo, textura i graf.',
                    'Soustředné kruhy používají i jiné značky (terč, signál, vinyl). Odlišení drží mimostředné kruhy a bordó obrys – nezjednodušovat na pravidelný terč.'),
}
SCORES = [  # odborný odhad 1–5
    ('Odlišnost v kategorii', 2, 4, 5),
    ('Zapamatovatelnost (nakreslit zpaměti)', 3, 5, 4),
    ('Důvěra u majitelů 55+', 5, 2, 4),
    ('Přitažlivost pro kupce a investory', 4, 4, 4),
    ('Rozšiřitelnost na divize', 4, 4, 5),
    ('Náklady a riziko zavedení (5 = nejnižší)', 5, 3, 4),
]
DIVISIONS = ['Exit Readiness Program', 'Business Brokerage', 'Venture Studio', 'Legent AI']


def esc(s):
    return html.escape(s, quote=True)


def swatches(d):
    out = []
    for c in d['colors']:
        on_white = contrast(c['hex'], '#FFFFFF')
        fg = '#FFFFFF' if on_white >= 4.5 else '#111111'
        use = 'Text i plochy' if on_white >= 4.5 else ('Velký text, grafika' if on_white >= 3 else 'Podklad')
        out.append(
            f'<li class="sw"><span class="chip" style="background:{c["hex"]};color:{fg}">{c["share"]} %</span>'
            f'<b>{esc(c["name"])}</b><code>{c["hex"]}</code>'
            f'<small>RGB {" ".join(map(str, c["rgb"]))} · CMYK {"/".join(map(str, c["cmyk_orientacni"]))}*</small>'
            f'<small>Kontrast na bílé {on_white:.1f} : 1 · {use}</small>'
            f'<span class="role">{esc(c["role"])}</span></li>')
    bar = ''.join(f'<span style="flex:{c["share"]};background:{c["hex"]}"></span>' for c in d['colors'])
    return f'<div class="ratio" role="img" aria-label="Poměr barev v komunikaci">{bar}</div><ul class="sws">{"".join(out)}</ul>'


def img(src, w, h, alt, cls=''):
    from PIL import Image
    with Image.open(os.path.join(BRAND, src)) as im:
        w, h = im.size
    return f'<img src="{src}" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy"{f" class={cls!r}" if cls else ""}>'


def section(d):
    i, name = d['id'], d['name']
    fam, wt = DISPLAY[i]
    n = f'{i}/nahledy/'
    sab = f'{n}sablony/'
    why_good, risk = WHY[i]
    divs = ''.join(
        f'<li><span class="dsym">{svg(i, "symbol", "symbol")}</span><span style="font-family:{fam};font-weight:{wt}">{esc(x)}</span></li>'
        for x in DIVISIONS)
    return f'''
<section class="dir" id="{i}" style="--p:{PRIMARY[i]};--g:{GROUND[i]};--t:{TEXT[i]};--a:{ACCENT[i]};--df:{fam};--dw:{wt};--bf:{BODY[i]}">
  <header class="band">
    <div class="wrap band-in">
      <p class="kick">Návrh {d['letter']} · {esc(d['kind'])}</p>
      <h2>{esc(name)}</h2>
      <div class="band-logo">{svg(i, 'horizontalni-bila')}</div>
      <p class="tagline">{esc(d['tagline'])}</p>
    </div>
  </header>
  <div class="wrap">
    <div class="idea">
      <p class="lead">{esc(d['idea'])}</p>
      <div class="procon"><p><b>Proč funguje.</b> {esc(why_good)}</p><p><b>Riziko.</b> {esc(risk)}</p></div>
    </div>

    <h3>Logo</h3>
    <div class="logos">
      <figure class="lg on-light wide">{svg(i, 'horizontalni')}<figcaption>Hlavní (horizontální)</figcaption></figure>
      <figure class="lg on-ground">{svg(i, 'nad-sebou')}<figcaption>Na výšku</figcaption></figure>
      <figure class="lg on-dark">{svg(i, 'nad-sebou-bila')}<figcaption>Na tmavém</figcaption></figure>
      <figure class="lg on-light">{svg(i, 'symbol-cerny')}<figcaption>Jednobarevné (razítko, fax, gravura)</figcaption></figure>
      <figure class="lg on-light fav"><span class="favs">{svg(i, 'favicon')}{svg(i, 'favicon')}{svg(i, 'favicon')}</span><figcaption>Ikona 64 / 32 / 16 px</figcaption></figure>
    </div>

    <h3>Barvy</h3>
    {swatches(d)}

    <h3>Písmo</h3>
    <div class="type">
      <div class="spec"><p class="spec-big">Aa Čč Řř Žž</p><p class="spec-name">{esc(d['fonts']['display'])} – nadpisy</p></div>
      <div class="spec sample"><p class="spec-h">{esc(d['headline'])}</p>
      <p class="spec-p">Text: {esc(d['fonts']['text'])}. Připravíme firmu tak, aby fungovala bez vás – a kupci za ni zaplatili, co si zaslouží. Písma jsou zdarma (licence SIL OFL) a mají českou diakritiku.</p></div>
    </div>

    <h3>Rozpoznávací prvky a tón</h3>
    <div class="assets">
      <ul>{''.join(f'<li>{esc(a)}</li>' for a in d['assets'])}</ul>
      <p><b>Tón komunikace.</b> {esc(d['voice'])}</p>
    </div>

    <h3>Značka v praxi</h3>
    <div class="mock">
      <figure class="m-web">{img(n + 'web.png', 1440, 860, f'Úvodní obrazovka webu v návrhu {name}')}<figcaption>Web – úvodní obrazovka</figcaption></figure>
      <figure class="m-li">{img(n + 'linkedin.png', 1200, 627, f'Příspěvek na LinkedIn v návrhu {name}')}<figcaption>Příspěvek na LinkedIn</figcaption></figure>
      <figure class="m-card">{img(n + 'vizitka-predni.png', 322, 208, 'Vizitka – přední strana', 'card')}{img(n + 'vizitka-zadni.png', 322, 208, 'Vizitka – zadní strana', 'card')}<figcaption>Vizitka 85 × 55 mm</figcaption></figure>
      <figure class="m-lh">{img(n + 'hlavickovy-papir.png', 794, 1123, 'Hlavičkový papír s ukázkovým dopisem', 'page')}<figcaption>Hlavičkový papír</figcaption></figure>
    </div>

    <h3>Šablony dokumentů</h3>
    <div class="tpl">
      <figure>{img(sab + 'dopis-1.png', 496, 702, 'Šablona dopisu (Word)', 'page')}<figcaption>Dopis (DOCX)</figcaption></figure>
      <figure>{img(sab + 'report-1.png', 496, 702, 'Šablona reportu – titulní strana', 'page')}<figcaption>Report – titulní strana</figcaption></figure>
      <figure>{img(sab + 'report-2.png', 496, 702, 'Šablona reportu – obsah', 'page')}<figcaption>Report – obsah</figcaption></figure>
      <figure class="slides">{''.join(img(f'{sab}prezentace-{k}.png', 800, 450, f'Prezentace – slide {k}', 'slide') for k in range(1, 6))}<figcaption>Prezentace 16 : 9 (PPTX) – titulní, předěl, obsah, klíčové číslo, závěr</figcaption></figure>
    </div>

    <h3>Architektura značky</h3>
    <p class="note">Divize sdílejí symbol a písmo mateřské značky. Legent AI si může ponechat vlastní logo s dovětkem „součást Legacy Enterprises“.</p>
    <ul class="divs">{divs}</ul>

    <p class="files">Soubory v repozitáři: <code>brand/{i}/</code> – logo (SVG, PNG), <code>tokens.css</code>, <code>paleta.json</code>, šablony DOCX/PPTX, podpis e-mailu, tiskové PDF vizitky (se spadávkou 3 mm) a hlavičkového papíru.</p>
  </div>
</section>'''


def page():
    totals = [sum(r[k] for r in SCORES) for k in (1, 2, 3)]
    rows = ''.join(f'<tr><th scope="row">{esc(r[0])}</th>' + ''.join(
        f'<td><span class="dots" aria-label="{v} z 5">{"●" * v}<i>{"●" * (5 - v)}</i></span></td>' for v in r[1:]) + '</tr>'
        for r in SCORES)
    best = max(range(3), key=lambda k: totals[k])
    tot = ''.join(f'<td{" class=best" if k == best else ""}><b>{t}</b> / 30</td>' for k, t in enumerate(totals))
    squint = ''.join(
        f'<figure><div class="sq-row">{svg(d["id"], "favicon")}{svg(d["id"], "favicon")}{svg(d["id"], "symbol-cerny")}</div>'
        f'<figcaption>{d["letter"]} · {esc(d["name"])}</figcaption></figure>' for d in DIRS)
    nav = ''.join(f'<a href="#{d["id"]}"><span>{d["letter"]}</span> {esc(d["name"])}</a>' for d in DIRS)
    return f'''<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<title>Návrhy značky Legacy</title>
<meta name="description" content="Tři návrhy vizuální identity Legacy Enterprises: logo, barvy, písmo, tiskoviny a šablony dokumentů.">
<meta name="claude:search" content="Legacy Enterprises branding logo barvy písmo vizitka šablony Klenák Štafeta Letokruhy">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600&family=Inter:wght@400;500;600;700&family=Lora:wght@600&family=Schibsted+Grotesk:wght@400;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;
  --bg:light-dark(#FCFCFB,#141413);--fg:light-dark(#1A1A19,#ECEBE8);--mut:light-dark(#5F5E5A,#A9A7A1);
  --line:light-dark(#E4E2DD,#2E2D2A);--card:light-dark(#FFFFFF,#1E1D1B);--soft:light-dark(#F3F2EF,#232220)}}
:root[data-theme="light"]{{color-scheme:light}}:root[data-theme="dark"]{{color-scheme:dark}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth;-webkit-text-size-adjust:100%}}
body{{margin:0;background:var(--bg);color:var(--fg);font:400 16px/1.6 'Inter',system-ui,sans-serif}}
img,svg{{display:block;max-width:100%;height:auto}}
.wrap{{max-width:1180px;margin:0 auto;padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
h1,h2,h3{{line-height:1.1;margin:0;text-wrap:balance}}
p{{margin:0}}
code{{font:500 .86em ui-monospace,Menlo,monospace;background:var(--soft);padding:.1em .35em;border-radius:4px}}
.intro{{padding-top:72px;padding-bottom:40px}}
.intro h1{{font-size:clamp(2.2rem,5.5vw,4rem);font-weight:700;letter-spacing:-.03em;max-width:15ch}}
.intro .sub{{margin-top:20px;font-size:1.15rem;color:var(--mut);max-width:62ch}}
.nav{{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}}
.nav .wrap{{display:flex;gap:6px;overflow-x:auto;padding-top:10px;padding-bottom:10px}}
.nav a{{flex:none;color:var(--fg);text-decoration:none;font-weight:500;font-size:.95rem;padding:7px 12px;border-radius:999px}}
.nav a:hover{{background:var(--soft)}}.nav a span{{color:var(--mut);margin-right:2px}}
.block{{padding:56px 0;border-top:1px solid var(--line)}}
.block h2{{font-size:clamp(1.6rem,3.2vw,2.3rem);letter-spacing:-.02em;margin-bottom:24px}}
.rules{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:28px 32px;list-style:none;margin:0;padding:0;counter-reset:r}}
.rules li{{counter-increment:r}}
.rules li::before{{content:counter(r);display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--fg);color:var(--bg);font-weight:600;font-size:.85rem;margin-bottom:10px}}
.rules b{{display:block;font-size:1.05rem;margin-bottom:4px}}.rules p{{color:var(--mut);font-size:.95rem}}
.rules cite{{display:block;font-style:normal;font-size:.82rem;margin-top:6px;color:var(--mut)}}
.overview{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:8px}}
.ov{{display:block;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--card)}}
.ov .ov-logo{{background:#fff;padding:28px 22px;height:130px;display:grid;place-items:center}}.ov .ov-logo svg{{max-height:74px;width:auto}}
.ov p{{padding:14px 18px 18px;font-size:.92rem;color:var(--mut)}}.ov b{{display:block;color:var(--fg);font-size:1.05rem}}
/* směr */
.dir{{border-top:1px solid var(--line);padding-bottom:64px}}
.band{{background:var(--p);color:#fff;padding:56px 0 48px}}
.band-in{{display:grid;grid-template-columns:1fr auto;gap:8px 32px;align-items:end}}
.kick{{font-weight:500;opacity:.8;grid-column:1/-1}}
.band h2{{font:var(--dw) clamp(2.6rem,7vw,5rem)/1 var(--df);letter-spacing:-.02em}}
.band-logo{{grid-row:2/4;grid-column:2;width:min(340px,40vw)}}
.tagline{{font:var(--dw) 1.3rem/1.3 var(--df);opacity:.92}}
.dir h3{{font-size:1.25rem;letter-spacing:-.01em;margin:52px 0 18px}}
.idea{{display:grid;grid-template-columns:1.3fr 1fr;gap:32px;margin-top:40px}}
.lead{{font-size:1.25rem;line-height:1.5}}
.procon p{{font-size:.95rem;color:var(--mut);margin-bottom:12px}}.procon b{{color:var(--fg)}}
.logos{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}
.lg{{margin:0;border-radius:12px;border:1px solid var(--line);overflow:hidden;display:flex;flex-direction:column}}
.lg>svg,.lg .favs{{flex:1;padding:28px;min-height:170px;max-height:220px;width:100%;margin:auto}}
.lg.wide{{grid-column:1/-1}}.lg.wide>svg{{max-height:200px;padding:44px 8%}}
.on-light>svg,.on-light .favs{{background:#fff}}.on-ground>svg{{background:var(--g)}}.on-dark>svg{{background:var(--p)}}
.lg figcaption{{font-size:.82rem;color:var(--mut);padding:9px 12px;background:var(--card);border-top:1px solid var(--line)}}
.favs{{display:flex!important;align-items:center;justify-content:center;gap:18px}}
.favs svg:nth-child(1){{width:64px}}.favs svg:nth-child(2){{width:32px}}.favs svg:nth-child(3){{width:16px}}
.ratio{{display:flex;height:14px;border-radius:7px;overflow:hidden;margin-bottom:16px;outline:1px solid var(--line)}}
.sws{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}}
.sw{{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;padding-bottom:12px}}
.sw .chip{{height:96px;display:flex;align-items:flex-end;padding:10px 12px;font-size:.8rem;font-weight:600;margin-bottom:10px;border-bottom:1px solid var(--line)}}
.sw b,.sw code,.sw small,.sw .role{{margin:0 12px}}.sw code{{align-self:flex-start;margin-top:2px}}
.sw small{{display:block;color:var(--mut);font-size:.76rem;margin-top:4px}}.sw .role{{font-size:.84rem;margin-top:8px}}
.note{{color:var(--mut);font-size:.88rem;margin-top:10px}}
.type{{display:grid;grid-template-columns:1fr 1.6fr;gap:12px}}
.spec{{border-radius:12px;padding:28px;background:var(--g);color:var(--t);border:1px solid var(--line)}}
.spec-big{{font:var(--dw) clamp(3rem,7vw,5.2rem)/1 var(--df);color:var(--p)}}
.spec-name{{margin-top:14px;font-size:.88rem;opacity:.75}}
.spec-h{{font:var(--dw) clamp(1.6rem,3.4vw,2.4rem)/1.1 var(--df);color:var(--p);letter-spacing:-.01em}}
.spec-p{{margin-top:14px;font:400 1rem/1.6 var(--bf)}}
.assets{{display:grid;grid-template-columns:1fr 1fr;gap:32px}}.assets ul{{margin:0;padding-left:1.1em}}.assets li{{margin-bottom:6px}}
.mock{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}}
.mock figure,.tpl figure{{margin:0}}
.mock img,.tpl img{{border-radius:8px;border:1px solid var(--line);width:100%}}
.mock figcaption,.tpl figcaption{{font-size:.82rem;color:var(--mut);margin-top:6px}}
.m-web{{grid-column:1/5}}.m-lh{{grid-column:5/7;grid-row:1/3}}.m-li{{grid-column:1/3}}.m-card{{grid-column:3/5;display:grid;grid-template-columns:1fr 1fr;gap:8px;align-content:start}}
.m-card figcaption{{grid-column:1/-1;margin-top:0}}
.tpl{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
.tpl .slides{{grid-column:1/-1;display:grid;grid-template-columns:repeat(5,1fr);gap:8px}}.tpl .slides figcaption{{grid-column:1/-1;margin-top:0}}
.divs{{list-style:none;padding:0;margin:14px 0 0;display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}
.divs li{{display:flex;align-items:center;gap:10px;background:#fff;color:var(--t);border:1px solid var(--line);border-radius:10px;padding:14px;font-size:1.02rem;line-height:1.2}}
.dsym{{flex:none;width:30px}}
.files{{margin-top:36px;font-size:.9rem;color:var(--mut)}}
/* srovnání */
.score{{width:100%;border-collapse:collapse;font-size:.95rem}}
.score th,.score td{{padding:12px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
.score thead th{{font-size:.85rem;color:var(--mut);font-weight:600}}
.dots{{letter-spacing:2px;white-space:nowrap}}.dots i{{font-style:normal;opacity:.18}}
.score tfoot td{{font-size:1rem}}.score .best{{color:#1E7A4C}}
.squint{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.squint figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px}}
.sq-row{{display:flex;align-items:center;gap:16px;filter:blur(1.6px)}}.sq-row svg:nth-child(1){{width:56px}}.sq-row svg:nth-child(2){{width:20px}}.sq-row svg:nth-child(3){{width:40px}}
.squint figcaption{{margin-top:12px;font-weight:600}}
.rec{{display:grid;grid-template-columns:1.2fr 1fr;gap:40px;align-items:start}}
.rec .big{{font-size:1.35rem;line-height:1.45}}
.steps{{margin:0;padding-left:1.2em}}.steps li{{margin-bottom:10px}}
.src{{font-size:.88rem;color:var(--mut)}}.src li{{margin-bottom:6px}}
footer{{padding:40px 0 64px;color:var(--mut);font-size:.88rem;border-top:1px solid var(--line)}}
@media (max-width:900px){{
  .overview,.squint{{grid-template-columns:1fr}}.idea,.type,.assets,.rec{{grid-template-columns:1fr}}
  .logos{{grid-template-columns:1fr 1fr}}.divs{{grid-template-columns:1fr 1fr}}
  .mock{{grid-template-columns:1fr 1fr}}.m-web,.m-li{{grid-column:1/-1}}.m-card{{grid-column:1/-1}}.m-lh{{grid-column:1/2;grid-row:auto}}
  .tpl{{grid-template-columns:1fr 1fr}}.tpl .slides{{grid-template-columns:1fr 1fr}}
  .band-in{{grid-template-columns:1fr}}.band-logo{{grid-row:auto;grid-column:1;width:min(300px,80%);margin-top:18px}}
  .ov .ov-logo{{height:110px}}
}}
@media (max-width:520px){{.logos,.divs{{grid-template-columns:1fr}}.score{{font-size:.84rem}}.score th,.score td{{padding:10px 4px}}.dots{{letter-spacing:0}}}}
</style>
</head>
<body>
<div class="wrap intro">
  <h1>Tři směry pro značku Legacy Enterprises</h1>
  <p class="sub">Dnešní tmavě modrá se zlatou a patkovým písmem je bezpečná, ale stejně vypadá velká část poradenských a M&amp;A firem. Majitel, který vidí pět takových webů za sebou, si nezapamatuje žádný. Každý z návrhů proto stojí na jednom vlastním tvaru, jedné barvě, kterou v kategorii nikdo nemá, a jedné větě.</p>
</div>
<nav class="nav" aria-label="Obsah"><div class="wrap"><a href="#principy">Principy</a>{nav}<a href="#srovnani">Srovnání</a><a href="#doporuceni">Doporučení</a></div></nav>

<section class="block" id="principy"><div class="wrap">
  <h2>Z čeho návrhy vycházejí</h2>
  <ol class="rules">
    <li><b>Rozpoznatelnost před originalitou.</b><p>Značka vyhrává, když si ji lidé spojí s firmou na první pohled. Měří se dvě věci: kolik lidí prvek zná a kolik si ho spojí jen s vámi.</p><cite>Jenny Romaniuk, Building Distinctive Brand Assets (2018)</cite></li>
    <li><b>Být snadno vybavitelný v okamžiku rozhodnutí.</b><p>Majitel firmu prodává jednou za život. Až ten den přijde, musí si vzpomenout právě na vás – a to dělá konzistence po léta, ne jedna kampaň.</p><cite>Byron Sharp, How Brands Grow (2010)</cite></li>
    <li><b>Když všichni zig, vy zag.</b><p>V kategorii, kde všichni používají modrou, zlatou a štíty, je odlišnost sama o sobě sdělení.</p><cite>Marty Neumeier, Zag (2006)</cite></li>
    <li><b>Jednoduchost, kterou lze nakreslit zpaměti.</b><p>Logo nemusí vysvětlovat celou firmu. Musí být tak jednoduché, aby přežilo 16 pixelů, razítko i fax. Význam mu časem dá kvalita práce.</p><cite>Paul Rand, Logos, Flags, and Escutcheons (1991)</cite></li>
    <li><b>Dlouhodobé budování značky se vyplácí.</b><p>Firmy, které dávají většinu rozpočtu na dlouhodobé budování značky a menšinu na okamžitý výkon, rostou víc. Proto jeden směr a pak roky beze změn.</p><cite>Les Binet a Peter Field, The Long and the Short of It (IPA, 2013)</cite></li>
  </ol>
  <div class="overview">
    {''.join(f'<a class="ov" href="#{d["id"]}"><div class="ov-logo">{svg(d["id"], "horizontalni")}</div><p><b>{d["letter"]} · {esc(d["name"])}</b>{esc(d["kind"])} – „{esc(d["tagline"])}“</p></a>' for d in DIRS)}
  </div>
</div></section>

{''.join(section(d) for d in DIRS)}

<section class="block" id="srovnani"><div class="wrap">
  <h2>Srovnání</h2>
  <div style="overflow-x:auto">
  <table class="score">
    <thead><tr><th scope="col">Kritérium</th>{''.join(f'<th scope="col">{d["letter"]} · {esc(d["name"])}</th>' for d in DIRS)}</tr></thead>
    <tbody>{rows}</tbody>
    <tfoot><tr><th scope="row">Celkem</th>{tot}</tr></tfoot>
  </table></div>
  <p class="note">Hodnocení je odborný odhad, ne měření. Ověřit ho má test na 5–8 lidech z cílové skupiny (viz Doporučení).</p>
  <h3 style="margin:40px 0 16px;font-size:1.25rem">Test přimhouřených očí</h3>
  <p class="note" style="margin-bottom:16px">Ikony rozostřené, jak je člověk vidí v záložce prohlížeče nebo v rychlém scrollu. Stále by měly být od sebe poznat.</p>
  <div class="squint">{squint}</div>
</div></section>

<section class="block" id="doporuceni"><div class="wrap">
  <h2>Doporučení</h2>
  <div class="rec">
    <div>
      <p class="big">Doporučuji <b>C · Letokruhy</b>. Má nejsilnější vazbu na to, co Legacy dělá – oceňuje roky práce majitele – a v kategorii nemá obdobu. Pokud je priorita co nejlevnější a nejtišší přechod, je záložní volbou <b>A · Klenák</b>.</p>
      <p class="note" style="margin-top:16px">Ze Štafety stojí za to převzít myšlenku předání do textů („předání v nejlepší formě“), i když nevyhraje vizuálně.</p>
    </div>
    <div>
      <ol class="steps">
        <li><b>Test na zákaznících.</b> Ukázat 5–8 majitelům firem každé logo na 5 sekund, druhý den se zeptat, které si pamatují a co jim říká.</li>
        <li><b>Ochranná známka.</b> Před zavedením ověřit rešerší v databázích ÚPV, EUIPO a TMview, ideálně s patentovým zástupcem.</li>
        <li><b>Doladění vybraného směru.</b> Finální kresba symbolu a vlastní úprava písmen ve wordmarku.</li>
        <li><b>Zavedení naráz.</b> Web, LinkedIn, e-mailové podpisy, šablony a vizitky ve stejný den – a pak beze změn alespoň pět let.</li>
      </ol>
    </div>
  </div>
  <h3 style="margin:48px 0 12px;font-size:1.1rem">Zdroje</h3>
  <ul class="src">
    <li>Jenny Romaniuk: Building Distinctive Brand Assets. Oxford University Press, 2018.</li>
    <li>Byron Sharp: How Brands Grow. Oxford University Press, 2010.</li>
    <li>Marty Neumeier: Zag. New Riders, 2006.</li>
    <li>Paul Rand: Logos, Flags, and Escutcheons. AIGA Journal of Graphic Design, 1991.</li>
    <li>Les Binet, Peter Field: The Long and the Short of It. IPA, 2013.</li>
  </ul>
</div></section>

<footer><div class="wrap">
  <p>* CMYK hodnoty jsou orientační převod z RGB. Pro tisk je nechte ověřit tiskárnou na konkrétním papíře. Telefon, IČO a adresát dopisu jsou ukázkové.</p>
  <p style="margin-top:8px">Všechna písma jsou zdarma pod licencí SIL Open Font License. Zdrojové soubory a generátor: složka <code>brand/</code> a <code>tools/brand/</code> v repozitáři.</p>
</div></footer>
</body>
</html>
'''


if __name__ == '__main__':
    with open(os.path.join(BRAND, 'index.html'), 'w') as f:
        f.write(page())
    print('✓ brand/index.html')
