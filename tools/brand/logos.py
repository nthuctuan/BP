"""Kola 2+: jednoduché návrhy loga Legacy Enterprises (jen logo, bez identity).

  python3 tools/brand/logos.py   → brand/logo-navrhy/*.svg + index.html

Texty jsou převedené na křivky (HarfBuzz + fontTools, viz build.py). Písma Google Fonts (OFL)
se stahují do tools/brand/.cache a statické řezy do tools/brand/.cache/static.
"""
import html, os, re, urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.boundsPen import ControlBoundsPen
from fontTools.pens.transformPen import TransformPen

import build  # text → křivky
from build import _num

ROOT = build.ROOT
CACHE = os.path.join(ROOT, 'tools', 'brand', '.cache')
STATIC = os.path.join(CACHE, 'static')
OUT = os.path.join(ROOT, 'brand', 'logo-navrhy')

SRC = {
    'Manrope': 'ofl/manrope/Manrope%5Bwght%5D.ttf',
    'CormorantGaramond': 'ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf',
    'CormorantGaramond-Italic': 'ofl/cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf',
    'BodoniModa': 'ofl/bodonimoda/BodoniModa%5Bopsz,wght%5D.ttf',
    'Outfit': 'ofl/outfit/Outfit%5Bwght%5D.ttf',
    'Archivo': 'ofl/archivo/Archivo%5Bwdth,wght%5D.ttf',
    'InstrumentSerif-Regular': 'ofl/instrumentserif/InstrumentSerif-Regular.ttf',
    'InstrumentSerif-Italic': 'ofl/instrumentserif/InstrumentSerif-Italic.ttf',
    'Bitter': 'ofl/bitter/Bitter%5Bwght%5D.ttf',
    'GreatVibes-Regular': 'ofl/greatvibes/GreatVibes-Regular.ttf',
    'Nunito': 'ofl/nunito/Nunito%5Bwght%5D.ttf',
    'SpaceGrotesk': 'ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf',
}
INSTANCES = {
    'Manrope-Regular': ('Manrope', {'wght': 400}), 'Manrope-Medium': ('Manrope', {'wght': 500}),
    'Manrope-SemiBold': ('Manrope', {'wght': 600}), 'Manrope-Bold': ('Manrope', {'wght': 700}),
    'Cormorant-Medium': ('CormorantGaramond', {'wght': 500}), 'Cormorant-SemiBold': ('CormorantGaramond', {'wght': 600}),
    'Cormorant-Bold': ('CormorantGaramond', {'wght': 700}),
    'CormorantItalic-SemiBold': ('CormorantGaramond-Italic', {'wght': 600}),
    'Bodoni-SemiBold': ('BodoniModa', {'wght': 600, 'opsz': 28}),
    'Outfit-Medium': ('Outfit', {'wght': 500}), 'Outfit-SemiBold': ('Outfit', {'wght': 600}),
    'Archivo-ExpBold': ('Archivo', {'wdth': 125, 'wght': 700}), 'Archivo-ExpRegular': ('Archivo', {'wdth': 125, 'wght': 400}),
    'Archivo-CondBold': ('Archivo', {'wdth': 62, 'wght': 700}), 'Archivo-CondLight': ('Archivo', {'wdth': 62, 'wght': 350}),
    'Instrument-Regular': ('InstrumentSerif-Regular', {}), 'Instrument-Italic': ('InstrumentSerif-Italic', {}),
    'Bitter-Bold': ('Bitter', {'wght': 700}), 'Bitter-Medium': ('Bitter', {'wght': 500}),
    'GreatVibes': ('GreatVibes-Regular', {}),
    'Nunito-ExtraBold': ('Nunito', {'wght': 800}), 'Nunito-Regular': ('Nunito', {'wght': 400}),
    'SpaceGrotesk-Bold': ('SpaceGrotesk', {'wght': 700}), 'SpaceGrotesk-Regular': ('SpaceGrotesk', {'wght': 400}),
}


def fonts():
    os.makedirs(STATIC, exist_ok=True)
    for name, (fam, axes) in INSTANCES.items():
        out = os.path.join(STATIC, name + '.ttf')
        if os.path.exists(out):
            continue
        src = os.path.join(CACHE, fam + '-VF.ttf')
        if not os.path.exists(src):
            urllib.request.urlretrieve('https://raw.githubusercontent.com/google/fonts/main/' + SRC[fam], src)
        vf = TTFont(src)
        if 'fvar' in vf:
            full = {a.axisTag: a.defaultValue for a in vf['fvar'].axes} | axes
            instancer.instantiateVariableFont(vf, full, inplace=True)
        vf.save(out)


# ---------------------------------------------------------------- plátno
class Canvas:
    def __init__(self):
        self.items, self.box = [], [1e9, 1e9, -1e9, -1e9]

    def _grow(self, x0, y0, x1, y1):
        b = self.box
        self.box = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]

    def text(self, font, txt, cap, x, base, fill, track=0.0):
        d, w = build.text_path(font, txt, cap, x, base, track)
        tt, _, _, caph = build._load(font)
        s = cap / caph
        gs = tt.getGlyphSet()
        pen = ControlBoundsPen(gs)
        cx = 0
        for i, (g, adv, xo, yo) in enumerate(build._glyphs(font, txt)):
            gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x + cx + xo * s, base - yo * s)))
            cx += adv * s + track
        if pen.bounds:
            self._grow(*pen.bounds)
        self.items.append(f'<path fill="{fill}" d="{d}"/>')
        return w

    def rect(self, x, y, w, h, fill):
        self._grow(x, y, x + w, y + h)
        self.items.append(f'<rect x="{_num(x)}" y="{_num(y)}" width="{_num(w)}" height="{_num(h)}" fill="{fill}"/>')

    def raw(self, svg, box):
        self._grow(*box)
        self.items.append(svg)

    def svg(self, pad=0, label='Legacy Enterprises'):
        x0, y0, x1, y1 = self.box
        x0, y0, w, h = x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_num(x0)} {_num(y0)} {_num(w)} {_num(h)}" '
                f'width="{_num(w)}" height="{_num(h)}" role="img" aria-label="{label}"><title>{label}</title>'
                + ''.join(self.items) + '</svg>\n')


def m(font, txt, cap, track=0.0):
    return build.measure(font, txt, cap, track)


# ---------------------------------------------------------------- návrhy
# Každý návrh: (slug, název, myšlenka, barva, akcent, kreslicí funkce(c, ink, acc) → None, má symbol?)

def n1(c, ink, acc):  # čistý wordmark
    cap = 30
    w = c.text('Manrope-Bold', 'Legacy', cap, 0, cap, ink, -0.5)
    c.text('Manrope-Regular', 'Enterprises', cap, w + cap * 0.28, cap, ink, -0.3)


def n2(c, ink, acc):  # kapitálky s linkou
    cap = 34
    w = m('Cormorant-SemiBold', 'LEGACY', cap, cap * 0.22)
    c.text('Cormorant-SemiBold', 'LEGACY', cap, 0, cap, ink, cap * 0.22)
    c.rect(0, cap + 10, w, 1.4, acc)
    cap2 = 8.5
    w2 = m('Manrope-Medium', 'ENTERPRISES', cap2, cap2 * 0.42)
    c.text('Manrope-Medium', 'ENTERPRISES', cap2, (w - w2) / 2, cap + 10 + 1.4 + 9 + cap2, ink, cap2 * 0.42)


def mono_le(c, ink, x=0, y=0, k=1.0):
    for (rx, ry, rw, rh) in ((0, 0, 12, 64), (0, 52, 56, 12), (26, 0, 12, 64), (26, 0, 30, 12), (26, 26, 24, 11)):
        c.rect(x + rx * k, y + ry * k, rw * k, rh * k, ink)


def n3(c, ink, acc):  # monogram LE
    mono_le(c, ink)
    cap = 19
    c.text('Manrope-Bold', 'Legacy', cap, 76, 32 - 5, ink, -0.2)
    c.text('Manrope-Regular', 'Enterprises', cap, 76, 32 + 5 + cap, ink, -0.1)


def n4(c, ink, acc):  # Legacy.
    cap = 46
    w = c.text('Bodoni-SemiBold', 'Legacy', cap, 0, cap, ink, -0.6)
    r = cap * 0.115
    c.raw(f'<circle cx="{_num(w + r * 1.6)}" cy="{_num(cap - r)}" r="{_num(r)}" fill="{acc}"/>', (w + r * 0.6, cap - 2 * r, w + r * 2.6, cap))
    cap2 = 8.5
    w2 = m('Manrope-SemiBold', 'ENTERPRISES', cap2, cap2 * 0.4)
    c.text('Manrope-SemiBold', 'ENTERPRISES', cap2, (w - w2) / 2, cap + 26 + cap2, ink, cap2 * 0.4)


_mask_n = [0]


def n5(c, ink, acc):  # blok
    cap = 30
    tr = cap * 0.1
    padx, pady = cap * 0.42, cap * 0.36
    w = m('Outfit-SemiBold', 'LEGACY', cap, tr)
    W, H = w + 2 * padx, cap + 2 * pady
    _mask_n[0] += 1
    mid = f'blok{_mask_n[0]}'
    d, _ = build.text_path('Outfit-SemiBold', 'LEGACY', cap, padx, pady + cap, tr)
    c.raw(f'<mask id="{mid}"><rect width="{_num(W)}" height="{_num(H)}" fill="#fff"/><path d="{d}" fill="#000"/></mask>'
          f'<rect width="{_num(W)}" height="{_num(H)}" fill="{ink}" mask="url(#{mid})"/>', (0, 0, W, H))
    cap2 = 8
    w2 = m('Outfit-Medium', 'ENTERPRISES', cap2, cap2 * 0.5)
    c.text('Outfit-Medium', 'ENTERPRISES', cap2, (W - w2) / 2, H + 11 + cap2, ink, cap2 * 0.5)


def halves(c, ink, cx=32, cy=32, r=28, sw=4.5):
    import math
    a = math.radians(45)
    x0, y0 = cx + r * math.cos(a), cy - r * math.sin(a)
    x1, y1 = cx - r * math.cos(a), cy + r * math.sin(a)
    c.raw(f'<circle cx="{cx}" cy="{cy}" r="{_num(r - sw / 2)}" fill="none" stroke="{ink}" stroke-width="{sw}"/>'
          f'<path d="M{_num(x0)} {_num(y0)}A{r} {r} 0 0 0 {_num(x1)} {_num(y1)}Z" fill="{ink}"/>', (cx - r, cy - r, cx + r, cy + r))


def n6(c, ink, acc):  # dvě poloviny
    halves(c, ink)
    cap = 19
    c.text('Manrope-Bold', 'Legacy', cap, 82, 32 - 5, ink, -0.2)
    c.text('Manrope-Regular', 'Enterprises', cap, 82, 32 + 5 + cap, ink, -0.1)


def n7(c, ink, acc):  # kurzíva
    cap = 46
    w = c.text('CormorantItalic-SemiBold', 'Legacy', cap, 0, cap, ink, 0)
    cap2 = 12
    w2 = m('Cormorant-Medium', 'ENTERPRISES', cap2, cap2 * 0.24)
    c.text('Cormorant-Medium', 'ENTERPRISES', cap2, w - w2, cap + cap * 0.5 + cap2, ink, cap2 * 0.24)


def seal(c, ink, cx=34, cy=34, r=33):
    c.raw(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ink}" stroke-width="2.4"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{r - 5}" fill="none" stroke="{ink}" stroke-width="0.9"/>', (cx - r - 1.2, cy - r - 1.2, cx + r + 1.2, cy + r + 1.2))
    cap = 30
    w = m('Cormorant-Bold', 'L', cap)
    c.text('Cormorant-Bold', 'L', cap, cx - w / 2 + 1, cy + cap / 2, ink)


def n8(c, ink, acc):  # pečeť
    seal(c, ink)
    cap = 15
    c.text('Cormorant-Bold', 'LEGACY', cap, 88, 34 - 4, ink, cap * 0.16)
    w = m('Cormorant-Bold', 'LEGACY', cap, cap * 0.16)
    cap2 = 7.6
    c.text('Cormorant-SemiBold', 'ENTERPRISES', cap2, 88, 34 + 6 + cap2, ink, build.justify('Cormorant-SemiBold', 'ENTERPRISES', cap2, w))


# ---------------------------------------------------------------- kolo 3
def n9(c, ink, acc):  # malá písmena
    c.text('Outfit-Medium', 'legacy enterprises', 30, 0, 30, ink, -0.3)


def n10(c, ink, acc):  # široké verzálky
    cap = 24
    w = m('Archivo-ExpBold', 'LEGACY', cap, cap * 0.05)
    c.text('Archivo-ExpBold', 'LEGACY', cap, 0, cap, ink, cap * 0.05)
    cap2 = 8
    w2 = m('Archivo-ExpRegular', 'ENTERPRISES', cap2, cap2 * 0.6)
    c.text('Archivo-ExpRegular', 'ENTERPRISES', cap2, (w - w2) / 2, cap + 12 + cap2, ink, cap2 * 0.6)


def n11(c, ink, acc):  # úzké
    cap = 40
    w = c.text('Archivo-CondBold', 'LEGACY', cap, 0, cap, ink, 0.4)
    c.text('Archivo-CondLight', 'ENTERPRISES', cap, w + cap * 0.22, cap, ink, 0.4)


def n12(c, ink, acc):  # moderní patkové
    cap = 34
    w = c.text('Instrument-Regular', 'Legacy', cap, 0, cap, ink, -0.2)
    c.text('Instrument-Italic', 'Enterprises', cap, w + cap * 0.24, cap, ink, -0.2)


def n13(c, ink, acc):  # slab
    cap = 38
    w = c.text('Bitter-Bold', 'Legacy', cap, 0, cap, ink, -0.4)
    cap2 = 9
    c.rect(0, cap + 20, 14, 2.6, acc)
    c.text('Bitter-Medium', 'ENTERPRISES', cap2, 22, cap + 20 + 1.3 + cap2 / 2, ink, cap2 * 0.32)


def n14(c, ink, acc):  # podpis
    cap = 40
    w = c.text('GreatVibes', 'Legacy', cap, 0, cap, ink, 0)
    cap2 = 7.6
    w2 = m('Manrope-SemiBold', 'ENTERPRISES', cap2, cap2 * 0.55)
    c.text('Manrope-SemiBold', 'ENTERPRISES', cap2, (w - w2) / 2, cap + 30 + cap2, ink, cap2 * 0.55)


def n15(c, ink, acc):  # zaoblené
    cap = 30
    c.text('Nunito-ExtraBold', 'Legacy', cap, 0, cap, ink, -0.3)
    c.text('Nunito-Regular', 'Enterprises', cap, 0, cap * 2 + 14, ink, -0.2)


def path_l(c, ink, acc, x=0, y=0):
    sw = 9
    d = f'M{x + 10} {y + 6}V{y + 42}Q{x + 10} {y + 56} {x + 24} {y + 56}H{x + 46}'
    c.raw(f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{sw}" stroke-linecap="round"/>'
          f'<circle cx="{x + 61}" cy="{y + 56}" r="5.5" fill="{acc}"/>', (x + 10 - sw / 2, y + 6 - sw / 2, x + 66.5, y + 56 + sw / 2))


def n16(c, ink, acc):  # cesta
    path_l(c, ink, acc)
    cap = 20
    w = c.text('SpaceGrotesk-Bold', 'Legacy', cap, 86, 31 - 4, ink, -0.2)
    c.text('SpaceGrotesk-Regular', 'Enterprises', cap, 86, 31 + 6 + cap, ink, -0.1)


LOGOS = [
    ('01-cisty', 'Čistý', 'Jen název v moderním bezpatkovém písmu. Nic navíc – funguje všude, nestárne.', '#151515', '#151515', n1, None),
    ('02-kapitalky', 'Kapitálky', 'Klasické verzálky s jemnou linkou. Klidné, důvěryhodné, jako advokátní kancelář.', '#1D2B45', '#9C7F4F', n2, None),
    ('03-monogram', 'Monogram LE', 'L a E sdílejí jednu patu – dvě písmena, jeden základ. Monogram funguje i samostatně jako ikona.', '#123F3A', '#123F3A', n3, lambda c, i: mono_le(c, i)),
    ('04-tecka', 'Tečka', '„Legacy.“ – s tečkou na konci jako tečka za dobře uzavřeným obchodem. Jediný barevný bod.', '#141414', '#C2461C', n4, None),
    ('05-blok', 'Blok', 'Název vyražený do pevného bloku jako značka na cihle nebo razítko. Jednoduché, silné, čitelné i z dálky.', '#1A1A1A', '#1A1A1A', n5, None),
    ('06-poloviny', 'Dvě poloviny', 'Kruh ze dvou polovin: ta, kterou majitel vybudoval, a ta, kterou převezme nástupce.', '#12355B', '#12355B', n6, lambda c, i: halves(c, i)),
    ('07-kurziva', 'Kurzíva', 'Elegantní patková kurzíva, osobní jako podpis majitele.', '#2B1D16', '#2B1D16', n7, None),
    ('08-pecet', 'Pečeť', 'Kulatá pečeť s iniciálou: tradice, závazek, podpis pod smlouvou.', '#1E3328', '#1E3328', n8, lambda c, i: seal(c, i)),
    # kolo 3 (12. 12.) – jiné styly, stále jen logo
    ('09-mala-pismena', 'Malá písmena', 'Celý název malými písmeny v geometrickém písmu. Přátelské, nenucené, moderní.', '#1F3A33', '#1F3A33', n9, None),
    ('10-siroke', 'Široké verzálky', 'Rozšířené tučné verzálky. Stabilní a sebevědomé, jako značka stavební nebo průmyslové firmy.', '#111111', '#111111', n10, None),
    ('11-uzke', 'Úzké', 'Úzké vysoké písmo na jednom řádku, tučné a tenké. Úsporné, výrazné na webu i na fasádě.', '#0E2A47', '#0E2A47', n11, None),
    ('12-redakcni', 'Redakční patkové', 'Současné patkové písmo s kurzívou, jak ho používají kvalitní časopisy. Kultivované, ne staromódní.', '#1A1A1A', '#1A1A1A', n12, None),
    ('13-slab', 'Pevné patky', 'Písmo s hranatými patkami – poctivé, řemeslné, „inženýrské“. S krátkou barevnou linkou.', '#2E2A26', '#B5562B', n13, None),
    ('14-podpis', 'Podpis', 'Název napsaný jako vlastnoruční podpis. Osobní – za firmou stojí konkrétní lidé.', '#1B2A41', '#1B2A41', n14, None),
    ('15-zaoblene', 'Zaoblené', 'Měkké zaoblené písmo na dva řádky. Lidské a přístupné, bez korporátního chladu.', '#1F4F52', '#1F4F52', n15, None),
    ('16-cesta', 'Cesta', 'Písmeno L nakreslené jednou linkou, která zahne a dojde k cíli (bod). Cesta k prodeji firmy.', '#141414', '#C2461C', n16, lambda c, i: path_l(c, i, i)),
]
ROUNDS = {'01': 2, '02': 2, '03': 2, '04': 2, '05': 2, '06': 2, '07': 2, '08': 2}
SHORTLIST = ['01']          # užší výběr majitele
CURRENT = 3                 # aktuální kolo (ostatní čísla nad 08 patří sem)


def render(fn, ink, acc, pad=0):
    c = Canvas()
    fn(c, ink, acc)
    return c.svg(pad)


def inline(s):
    s = re.sub(r'<title>.*?</title>', '', s)
    return re.sub(r' width="[\d.]+" height="[\d.]+"', '', s, count=1)


def main():
    fonts()
    os.makedirs(OUT, exist_ok=True)
    cards = []
    for slug, name, idea, ink, acc, fn, sym in LOGOS:
        color = render(fn, ink, acc)
        white = render(fn, '#FFFFFF', '#FFFFFF' if acc == ink else acc)
        black = render(fn, '#000000', '#000000')
        for suffix, s in (('', color), ('-bila', white), ('-cerna', black)):
            open(os.path.join(OUT, f'{slug}{suffix}.svg'), 'w').write(s)
        icon = ''
        if sym:
            c = Canvas()
            sym(c, '#FFFFFF')
            ic = c.svg(pad=14, label='ikona')
            open(os.path.join(OUT, f'{slug}-ikona.svg'), 'w').write(ic)
            icon = f'<span class="ico" style="background:{ink}">{inline(ic)}</span>'
        num = slug[:2]
        cards.append((num, f'''<article class="card" id="n{num}">
  <div class="stage">{inline(color)}</div>
  <div class="row"><span class="dark" style="background:{ink}">{inline(white)}</span>{icon}<span class="mini">{inline(black)}</span></div>
  <h2><span>{num}</span> {html.escape(name)}</h2>
  <p>{html.escape(idea)}</p>
</article>'''))
    page = f'''<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<title>Návrhy loga Legacy</title>
<meta name="description" content="Jednoduché návrhy loga Legacy Enterprises k výběru: užší výběr a nová kola.">
<meta name="claude:search" content="Legacy Enterprises logo návrhy monogram wordmark">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#F6F6F4,#151514);--fg:light-dark(#1A1A19,#ECEBE8);--mut:light-dark(#62615C,#A6A49E);
  --card:light-dark(#FFFFFF,#1F1E1C);--line:light-dark(#E3E1DC,#2F2E2B)}}
:root[data-theme="light"]{{color-scheme:light}}:root[data-theme="dark"]{{color-scheme:dark}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:400 16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
.wrap{{max-width:1160px;margin:0 auto;padding:56px max(5vw,16px,env(safe-area-inset-right,0px)) 72px max(5vw,16px,env(safe-area-inset-left,0px))}}
h1{{font-size:clamp(1.9rem,4.4vw,2.8rem);line-height:1.1;letter-spacing:-.02em;margin:0}}
.sub{{color:var(--mut);margin:14px 0 36px;max-width:60ch}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;padding-bottom:20px}}
.stage{{background:#fff;height:220px;display:grid;place-items:center;padding:36px 40px;border-bottom:1px solid var(--line)}}
.stage svg{{max-width:100%;max-height:100%;width:auto;height:auto;max-height:110px}}
.row{{display:flex;gap:10px;padding:14px 20px 4px;align-items:stretch}}
.row>span{{border-radius:8px;display:grid;place-items:center;height:64px}}
.dark{{flex:1;padding:12px 18px}}.dark svg{{max-height:34px;max-width:100%;width:auto;height:auto}}
.ico{{width:64px;flex:none}}.ico svg{{width:48px;height:48px}}
.mini{{flex:none;width:120px;background:#fff;border:1px solid var(--line);padding:8px}}.mini svg{{max-height:16px;max-width:100%;width:auto;height:auto}}
h2{{font-size:1.15rem;margin:14px 20px 4px}}h2 span{{color:var(--mut);font-weight:500;margin-right:4px}}
.card p{{margin:0 20px;color:var(--mut);font-size:.95rem}}
.sec{{font-size:1.35rem;letter-spacing:-.01em;margin:40px 0 14px}}.sec small{{color:var(--mut);font-weight:500;font-size:.9rem;margin-left:4px}}
.past{{margin-top:40px}}.past summary{{cursor:pointer;font-weight:600;font-size:1.05rem;color:var(--mut);padding:8px 0}}
.small .stage{{height:160px;padding:26px}}.small .stage svg{{max-height:80px}}
.note{{color:var(--mut);font-size:.9rem;margin-top:32px;max-width:70ch}}
@media (max-width:760px){{.grid{{grid-template-columns:1fr}}.stage{{height:180px;padding:28px}}.mini{{width:96px}}}}
</style>
</head>
<body><main class="wrap">
<h1>Návrhy loga Legacy Enterprises</h1>
<p class="sub">Jen logo, bez celé identity. Ke každému návrhu je ukázka na tmavém podkladu, u symbolů ikona, a malá velikost. Stačí napsat čísla, která se líbí (třeba i „jako 09, ale písmo z 12“).</p>
<h2 class="sec">Užší výběr <small>{len(SHORTLIST)}</small></h2>
<div class="grid">
{''.join(c for n, c in cards if n in SHORTLIST)}
</div>
<h2 class="sec">Kolo {CURRENT} – nové směry <small>{sum(1 for n, _ in cards if n not in ROUNDS)}</small></h2>
<div class="grid">
{''.join(c for n, c in cards if n not in ROUNDS)}
</div>
<details class="past"><summary>Kolo 2 – nevybrané návrhy ({sum(1 for n, _ in cards if n in ROUNDS and n not in SHORTLIST)})</summary>
<div class="grid small">
{''.join(c for n, c in cards if n in ROUNDS and n not in SHORTLIST)}
</div></details>
<p class="note">Barvy jsou zatím jen orientační; o paletě se rozhodne až po výběru loga. Před zavedením je potřeba rešerše ochranné známky (ÚPV, EUIPO). Všechna použitá písma jsou z Google Fonts, zdarma pod licencí SIL OFL.</p>
</main></body></html>
'''
    open(os.path.join(OUT, 'index.html'), 'w').write(page)
    import shutil
    short = os.path.join(OUT, 'uzsi-vyber')
    shutil.rmtree(short, ignore_errors=True)
    os.makedirs(short)
    for f in os.listdir(OUT):
        if f[:2] in SHORTLIST and f.endswith('.svg'):
            shutil.copy(os.path.join(OUT, f), short)
    print('✓', len(LOGOS), 'návrhů →', OUT)


if __name__ == '__main__':
    main()
