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


# ---------------------------------------------------------------- kolo 4: obrazové symboly
# Symbol se kreslí do čtverce 100×100. cols = paleta (0 = hlavní tmavá), mono = jednobarevná verze.
def _mask(c, body, cut, box=(0, 0, 100, 100)):
    _mask_n[0] += 1
    mid = f'm{_mask_n[0]}'
    c.raw(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-20" y="-20" width="140" height="140">'
          f'<rect x="-20" y="-20" width="140" height="140" fill="#fff"/>{cut}</mask><g mask="url(#{mid})">{body}</g>', box)


def s_tree(c, k, mono):
    roots = ''.join(f'<path d="{d}" fill="none" stroke="{k[1]}" stroke-width="6" stroke-linecap="round"/>' for d in (
        'M50 74V95', 'M50 76Q46 88 30 92', 'M50 76Q54 88 70 92', 'M50 75Q38 80 22 80', 'M50 75Q62 80 78 80'))
    body = (f'<circle cx="50" cy="32" r="29" fill="{k[0]}"/><rect x="44.5" y="48" width="11" height="22" fill="{k[0]}"/>'
            f'<rect x="12" y="68" width="76" height="5" rx="2.5" fill="{k[0]}"/>' + roots)
    cut = ('<path d="M50 62V36M50 46L38 32M50 40L62 26" fill="none" stroke="#000" stroke-width="4.5" stroke-linecap="round"/>')
    _mask(c, body, cut)


def s_key(c, k, mono):
    body = (f'<g transform="rotate(-40 50 50)"><circle cx="26" cy="50" r="17" fill="none" stroke="{k[0]}" stroke-width="11"/>'
            f'<rect x="40" y="44.5" width="54" height="11" rx="2" fill="{k[0]}"/>'
            f'<rect x="72" y="52" width="8" height="15" fill="{k[0]}"/><rect x="84" y="52" width="9" height="19" fill="{k[0]}"/>'
            f'<circle cx="26" cy="50" r="6" fill="{k[1]}"/></g>')
    c.raw(body, (2, 6, 98, 94))


def s_torch(c, k, mono):
    outer = 'M50 2C58 16 71 26 71 39C71 47 62 52 50 52C38 52 29 47 29 39C29 30 35 24 40 17C41 25 45 30 48 31C47 21 48 11 50 2Z'
    inner = 'M50 22C55 30 61 35 61 41C61 46 56 49 50 49C44 49 39 46 39 41C39 36 45 30 50 22Z'
    handle = f'<rect x="36" y="55" width="28" height="7" rx="2" fill="{k[0]}"/><path d="M41 64H59L54 97H46Z" fill="{k[0]}"/>'
    if mono:
        _mask(c, f'<path d="{outer}" fill="{k[0]}"/>', f'<path d="{inner}" fill="#000"/>')
        c.raw(handle, (36, 55, 64, 97))
    else:
        c.raw(f'<path d="{outer}" fill="{k[1]}"/><path d="{inner}" fill="{k[2]}"/>' + handle, (29, 2, 71, 97))


def s_peak(c, k, mono):
    back = f'<path d="M50 90L72 52L96 90Z" fill="{k[2] if not mono else k[0]}"/>'
    front = f'<path d="M4 90L42 24L80 90Z" fill="{k[0]}"/>'
    snow = '<path d="M42 24L53 43L47 39L42 46L37 39L31 43Z" fill="#000"/>'
    sep = '<path d="M80 90L42 24" fill="none" stroke="#000" stroke-width="3"/>' if mono else ''
    _mask(c, back + front, snow + sep)
    c.raw(f'<path d="M42 25V5" stroke="{k[0]}" stroke-width="3"/><path d="M43 5L58 10L43 15Z" fill="{k[1]}"/>', (4, 5, 96, 90))


def s_compass(c, k, mono):
    north = 'M50 10L58 42L50 50L42 42Z'
    rest = 'M58 42L90 50L58 58L50 90L42 58L10 50L42 42L50 50Z'
    body = (f'<circle cx="50" cy="50" r="45" fill="none" stroke="{k[0]}" stroke-width="5"/>'
            f'<path d="{rest}" fill="{k[0]}"/><path d="{north}" fill="{k[1]}"/>')
    cut = '<circle cx="50" cy="50" r="3.5" fill="#000"/>' + ('<path d="M42 42L58 42" stroke="#000" stroke-width="2.5"/>' if mono else '')
    _mask(c, body, cut, (2.5, 2.5, 97.5, 97.5))


def s_bridge(c, k, mono):
    def y_at(x):
        t = (x - 12) / 76
        return (1 - t) ** 2 * 64 + 2 * t * (1 - t) * 0 + t * t * 64
    hangers = ''.join(f'<path d="M{x} {y_at(x):.1f}V62" stroke="{k[0]}" stroke-width="3"/>' for x in (28, 39, 50, 61, 72))
    waves = ''.join(f'<path d="M{x0} {y}q6 -5 12 0t12 0t12 0t12 0" fill="none" stroke="{k[1]}" stroke-width="4" stroke-linecap="round"/>'
                    for x0, y in ((14, 80), (26, 92)))
    c.raw(f'<path d="M12 64Q50 0 88 64" fill="none" stroke="{k[0]}" stroke-width="8" stroke-linecap="round"/>'
          f'<rect x="2" y="60" width="96" height="8" rx="2" fill="{k[0]}"/>' + hangers + waves, (2, 28, 98, 95))


def s_cubes(c, k, mono):
    s, f = 15.5, 0.866
    def P(x, y, z):
        return (50 + (x - y) * s * f - 8, 30 + (x + y) * s * 0.5 - z * s + 40)
    tones = (k[2], k[1], k[0]) if not mono else (k[0], k[0], k[0])
    ops = ('1', '1', '1') if not mono else ('0.35', '0.7', '1')
    out = []
    for (x, y, z) in ((0, 0, 0), (0, 0, 1), (0, 0, 2), (1, 0, 0), (2, 0, 0)):
        faces = (((x, y, z + 1), (x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)),
                 ((x, y + 1, z + 1), (x + 1, y + 1, z + 1), (x + 1, y + 1, z), (x, y + 1, z)),
                 ((x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x + 1, y + 1, z), (x + 1, y, z)))
        for face, tone, op in zip(faces, tones, ops):
            pts = ' '.join(f'{P(*v)[0]:.2f},{P(*v)[1]:.2f}' for v in face)
            out.append(f'<polygon points="{pts}" fill="{tone}" fill-opacity="{op}" stroke="{tone}" stroke-opacity="{op}" stroke-width="0.4" stroke-linejoin="round"/>')
    xs = [P(*v)[0] for v in ((0, 1, 0), (3, 0, 0), (0, 0, 3), (3, 1, 1))]
    ys = [P(*v)[1] for v in ((0, 0, 3), (3, 1, 0), (1, 1, 0))]
    c.raw(''.join(out), (min(xs), min(ys), max(xs), max(ys)))


def s_landscape(c, k, mono):
    _mask_n[0] += 1
    cid = f'cl{_mask_n[0]}'
    hill1 = 'M-2 70Q28 46 58 64T102 56V102H-2Z'
    hill2 = 'M-2 84Q36 64 102 80V102H-2Z'
    if mono:
        body = f'<rect width="100" height="100" rx="22" fill="{k[0]}"/>'
        cut = (f'<circle cx="64" cy="36" r="13" fill="#000"/><path d="M-2 70Q28 46 58 64T102 56" fill="none" stroke="#000" stroke-width="3.5"/>'
               f'<path d="M-2 84Q36 64 102 80" fill="none" stroke="#000" stroke-width="3.5"/>')
        _mask(c, body, cut)
    else:
        c.raw(f'<clipPath id="{cid}"><rect width="100" height="100" rx="22"/></clipPath><g clip-path="url(#{cid})">'
              f'<rect width="100" height="100" fill="{k[0]}"/><circle cx="64" cy="36" r="13" fill="{k[1]}"/>'
              f'<path d="{hill1}" fill="{k[2]}"/><path d="{hill2}" fill="{k[3]}"/></g>', (0, 0, 100, 100))


def wm01(c, x, color, cap=21, cy=50):
    c.text('Manrope-Bold', 'Legacy', cap, x, cy - 6, color, -0.3)
    c.text('Manrope-Regular', 'Enterprises', cap, x, cy + 6 + cap, color, -0.2)


def with_wm(sym):
    def fn(c, k, mono, text_color):
        sym(c, k, mono)
        x0, y0, x1, y1 = c.box
        wm01(c, x1 + 20, text_color, cy=(y0 + y1) / 2 - 4)
    return fn


# ---------------------------------------------------------------- kolo 5: podstata Legacy Enterprises
SEP = ['#FFFFFF']   # barva podkladu pro oddělovací mezery (nastavuje main podle varianty)


def s_keyl(c, k, mono):
    body = (f'<circle cx="38" cy="22" r="15" fill="none" stroke="{k[0]}" stroke-width="10"/>'
            f'<rect x="32" y="36" width="12" height="56" fill="{k[0]}"/><rect x="32" y="80" width="50" height="12" fill="{k[0]}"/>'
            f'<rect x="56" y="91" width="9" height="11" fill="{k[0]}"/><rect x="70" y="91" width="12" height="7" fill="{k[0]}"/>'
            f'<circle cx="38" cy="22" r="5" fill="{k[1]}"/>')
    c.raw(body, (18, 2, 82, 102))


def _stadium(a, b, half):
    if half == 'top':
        return f'M{a} 50A16 16 0 0 1 {a + 16} 34H{b - 16}A16 16 0 0 1 {b} 50'
    return f'M{b} 50A16 16 0 0 1 {b - 16} 66H{a + 16}A16 16 0 0 1 {a} 50'


def s_link(c, k, mono):
    sw = 9
    def piece(a, b, half, col, over):
        d = _stadium(a, b, half)
        sep = f'<path d="{d}" fill="none" stroke="{SEP[0]}" stroke-width="{sw + 6}"/>' if over else ''
        return sep + f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"/>'
    l1, l2 = (6, 62), (38, 94)
    body = (piece(*l1, 'top', k[0], False) + piece(*l2, 'top', k[1], True)
            + piece(*l2, 'bottom', k[1], False) + piece(*l1, 'bottom', k[0], True))
    c.raw(f'<g transform="rotate(-32 50 50)">{body}</g>', (4, 14, 96, 86))


def s_growth(c, k, mono):
    bars = ''.join(f'<rect x="{x}" y="{88 - h}" width="15" height="{h}" fill="{k[0]}"/>' for x, h in ((6, 22), (26, 36), (46, 52)))
    arrow = f'<path d="M66 88V30H60L74 10L88 30H82V88Z" fill="{k[1]}"/>'
    c.raw(bars + arrow + f'<rect x="2" y="92" width="90" height="4" fill="{k[0]}"/>', (2, 10, 92, 96))


def s_hourglass(c, k, mono):
    glass = 'M27 14C27 38 46 43 46 50C46 57 27 62 27 86H73C73 62 54 57 54 50C54 43 73 38 73 14Z'
    c.raw(f'<rect x="16" y="6" width="68" height="8" rx="2" fill="{k[0]}"/><rect x="16" y="86" width="68" height="8" rx="2" fill="{k[0]}"/>'
          f'<path d="{glass}" fill="none" stroke="{k[0]}" stroke-width="5" stroke-linejoin="round"/>'
          f'<path d="M35 25H65C63 35 54 41 50 45C46 41 37 35 35 25Z" fill="{k[1]}"/>'
          f'<path d="M50 46V76" stroke="{k[1]}" stroke-width="2.4"/>'
          f'<path d="M33 85C38 75 45 71 50 71C55 71 62 75 67 85Z" fill="{k[1]}"/>', (16, 6, 84, 94))


def s_exit(c, k, mono):
    c.raw(f'<path d="M54 26H10V90H74V46" fill="none" stroke="{k[0]}" stroke-width="10" stroke-linejoin="miter"/>'
          f'<path d="M40 60L80 20" stroke="{k[1]}" stroke-width="10"/><path d="M62 8H92V38Z" fill="{k[1]}"/>', (5, 8, 92, 95))


def s_nib(c, k, mono):
    nib = 'M50 92L29 52C29 36 38 22 50 6C62 22 71 36 71 52Z'
    cut = '<path d="M50 94V58" stroke="#000" stroke-width="3.5"/><circle cx="50" cy="55" r="5.5" fill="#000"/>'
    _mask(c, f'<path d="{nib}" fill="{k[0]}"/>', cut, (29, 6, 71, 92))
    c.raw(f'<path d="M52 95C64 84 76 100 96 86" fill="none" stroke="{k[1]}" stroke-width="5" stroke-linecap="round"/>', (29, 6, 98.5, 97))


def s_echo(c, k, mono):
    L = 'M8 22H32V70H72V94H8Z'
    c.raw(f'<path d="{L}" transform="translate(18 -16)" fill="none" stroke="{k[1]}" stroke-width="5" stroke-linejoin="miter"/>'
          f'<path d="{L}" fill="{k[0]}" stroke="{SEP[0]}" stroke-width="5" paint-order="stroke"/>', (5.5, 3.5, 92.5, 96.5))


def s_lens(c, k, mono):
    bars = ''.join(f'<rect x="{x}" y="{58 - h}" width="8" height="{h}" fill="{k[1]}"/>' for x, h in ((26, 12), (38, 21), (50, 31)))
    c.raw(f'<path d="M62 62L88 88" stroke="{k[0]}" stroke-width="13" stroke-linecap="round"/>'
          f'<circle cx="42" cy="42" r="29" fill="none" stroke="{k[0]}" stroke-width="8"/>' + bars, (9, 9, 94.5, 94.5))


# ---------------------------------------------------------------- kolo 6: Odkaz a Včas jinak, moderně
def _id(prefix):
    _mask_n[0] += 1
    return f'{prefix}{_mask_n[0]}'


def _grad(c1, c2, x1=0, y1=0, x2=100, y2=100):
    gid = _id('g')
    return gid, (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
                 f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')


def _full_stadium(a, b):
    return f'M{a + 16} 34H{b - 16}A16 16 0 0 1 {b - 16} 66H{a + 16}A16 16 0 0 1 {a + 16} 34Z'


def s_link_overlap(c, k, mono):
    d1, d2 = _full_stadium(6, 62), _full_stadium(38, 94)
    mid = _id('m')
    third = k[0] if mono else k[2]
    body = (f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-20" y="-20" width="140" height="140">'
            f'<path d="{d2}" fill="none" stroke="#fff" stroke-width="13"/></mask>'
            f'<path d="{d1}" fill="none" stroke="{k[0]}" stroke-width="13"/>'
            f'<path d="{d2}" fill="none" stroke="{k[1]}" stroke-width="13"/>'
            f'<path d="{d1}" fill="none" stroke="{third}" stroke-width="13" mask="url(#{mid})"/>')
    c.raw(f'<g transform="rotate(-32 50 50)">{body}</g>', (3, 12, 97, 88))


def s_link_badge(c, k, mono):
    l1, l2 = (12, 60), (40, 88)
    cut = (f'<path d="{_stadium(*l1, "top")}" fill="none" stroke="#000" stroke-width="7"/>'
           f'<path d="{_stadium(*l2, "top")}" fill="none" stroke="#fff" stroke-width="16"/>'
           f'<path d="{_stadium(*l2, "top")}" fill="none" stroke="#000" stroke-width="7"/>'
           f'<path d="{_stadium(*l2, "bottom")}" fill="none" stroke="#000" stroke-width="7"/>'
           f'<path d="{_stadium(*l1, "bottom")}" fill="none" stroke="#fff" stroke-width="16"/>'
           f'<path d="{_stadium(*l1, "bottom")}" fill="none" stroke="#000" stroke-width="7"/>')
    _mask(c, f'<circle cx="50" cy="50" r="47" fill="{k[0]}"/><circle cx="50" cy="50" r="47" fill="none" stroke="{k[1]}" stroke-width="0"/>',
          f'<g transform="rotate(-32 50 50)">{cut}</g>', (3, 3, 97, 97))
    if not mono:
        c.raw(f'<circle cx="50" cy="50" r="47" fill="none" stroke="{k[1]}" stroke-width="3"/>', (1.5, 1.5, 98.5, 98.5))


def s_infinity(c, k, mono):
    A = 'M50 50C36 30 8 28 8 50C8 72 36 70 50 50'
    B = 'M50 50C64 30 92 28 92 50C92 72 64 70 50 50'
    if mono:
        col, defs = k[0], ''
    else:
        gid, defs = _grad(k[0], k[1], 8, 50, 92, 50)
        col = f'url(#{gid})'
    c.raw(f'<defs>{defs}</defs><path d="{A}" fill="none" stroke="{col}" stroke-width="13" stroke-linecap="round"/>'
          f'<path d="{B}" fill="none" stroke="{col}" stroke-width="13" stroke-linecap="round"/>'
          f'<path d="M43 59.5L57 40.5" stroke="{SEP[0]}" stroke-width="21"/><path d="M41.5 61.5L58.5 38.5" stroke="{col}" stroke-width="13"/>',
          (1.5, 27, 98.5, 73))


def s_l_link(c, k, mono):
    S = SEP[0]
    R = lambda x, y, w, h, col: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>'
    c.raw(R(14, 10, 20, 66, k[0]) + R(14, 56, 66, 20, k[0])            # L1 (roh vlevo dole)
          + R(62, 53, 4, 26, S) + R(86, 53, 4, 26, S)                   # mezera: L2 nad L1 vpravo dole
          + R(66, 24, 20, 66, k[1]) + R(20, 24, 66, 20, k[1])           # L2 (roh vpravo nahoře)
          + R(10, 21, 4, 26, S) + R(34, 21, 4, 26, S)                   # mezera: L1 nad L2 vlevo nahoře
          + R(14, 21, 20, 26, k[0]), (14, 10, 86, 90))


def s_hg_triangles(c, k, mono):
    c.raw(f'<path d="M22 10H78L50 50Z" fill="none" stroke="{k[0]}" stroke-width="6" stroke-linejoin="round"/>'
          f'<path d="M50 50L78 90H22Z" fill="{k[0]}" stroke="{k[0]}" stroke-width="6" stroke-linejoin="round"/>'
          f'<path d="M41 37H59L50 50Z" fill="{k[1]}"/>', (19, 7, 81, 93))


def s_hg_badge(c, k, mono):
    _mask(c, f'<rect x="4" y="4" width="92" height="92" rx="26" fill="{k[0]}"/>',
          '<path d="M30 22H70L50 50Z" fill="#000"/><path d="M50 50L70 78H30Z" fill="#000"/>', (4, 4, 96, 96))
    c.raw(f'<path d="M37.5 78L50 60.5L62.5 78Z" fill="{k[1]}"/><path d="M38 22H62L50 34Z" fill="{k[1]}"/>', (4, 4, 96, 96))


def s_hg_bowls(c, k, mono):
    if mono:
        col, defs = k[0], ''
    else:
        gid, defs = _grad(k[1], k[2], 50, 54, 50, 92)
        col = f'url(#{gid})'
    c.raw(f'<defs>{defs}</defs><path d="M14 10A36 36 0 0 0 86 10Z" fill="none" stroke="{k[0]}" stroke-width="5" stroke-linejoin="round"/>'
          f'<path d="M14 90A36 36 0 0 1 86 90Z" fill="{col}"/><circle cx="50" cy="50" r="3.6" fill="{k[0]}"/>', (11.5, 7.5, 88.5, 90))


def s_hg_links(c, k, mono):
    mid = _id('m')
    third = k[0] if mono else k[3]
    ring1 = '<circle cx="50" cy="32" r="17" fill="none" stroke="{}" stroke-width="8"{}/>'
    ring2 = '<circle cx="50" cy="68" r="17" fill="none" stroke="{}" stroke-width="8"/>'
    c.raw(f'<rect x="24" y="1" width="52" height="6" rx="2" fill="{k[0]}"/><rect x="24" y="93" width="52" height="6" rx="2" fill="{k[0]}"/>'
          f'<path d="M37.6 76A13 13 0 0 0 62.4 76Z" fill="{k[2] if not mono else k[0]}"/>'
          f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">{ring2.format("#fff")}</mask>'
          + ring1.format(k[0], '') + ring2.format(k[1]) + ring1.format(third, f' mask="url(#{mid})"'), (24, 1, 76, 99))


def s_ribbon(c, k, mono):
    if mono:
        c.raw(f'<path d="M18 8H40V68H88V90H18Z" fill="{k[0]}"/><path d="M18 90L40 68V90Z" fill="{SEP[0]}" fill-opacity=".45"/>', (18, 8, 88, 90))
        return
    gid, defs = _grad(k[0], k[1], 29, 8, 29, 90)
    c.raw(f'<defs>{defs}</defs><rect x="18" y="8" width="22" height="82" fill="url(#{gid})"/>'
          f'<rect x="40" y="68" width="48" height="22" fill="{k[1]}"/><path d="M18 90L40 68V90Z" fill="{k[2]}"/>', (18, 8, 88, 90))


def s_venn(c, k, mono):
    cid = _id('c')
    if mono:
        c.raw(f'<circle cx="36" cy="50" r="30" fill="none" stroke="{k[0]}" stroke-width="5"/>'
              f'<circle cx="64" cy="50" r="30" fill="none" stroke="{k[0]}" stroke-width="5"/>'
              f'<clipPath id="{cid}"><circle cx="36" cy="50" r="30"/></clipPath><circle cx="64" cy="50" r="30" fill="{k[0]}" clip-path="url(#{cid})"/>',
              (3.5, 17.5, 96.5, 82.5))
        return
    c.raw(f'<circle cx="36" cy="50" r="30" fill="{k[0]}"/><circle cx="64" cy="50" r="30" fill="{k[1]}"/>'
          f'<clipPath id="{cid}"><circle cx="36" cy="50" r="30"/></clipPath><circle cx="64" cy="50" r="30" fill="{k[2]}" clip-path="url(#{cid})"/>',
          (6, 20, 94, 80))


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
# kolo 4 (12. 12.) – obrazové, graficky výrazné symboly; název písmem z 01
LOGOS4 = [
    ('17-strom', 'Strom s kořeny', 'Koruna nad zemí, kořeny pod ní: co majitel vybudoval, i to, na čem firma stojí a co přetrvá.', ('#1E4D3A', '#B07A3B'), s_tree),
    ('18-klic', 'Klíč', 'Předání klíčů – nejsrozumitelnější obraz prodeje firmy nebo předání nástupci.', ('#1B2F4B', '#E0A030'), s_key),
    ('19-pochoden', 'Pochodeň', '„Předat pochodeň“: firma pokračuje dál, jen ji nese někdo další.', ('#1C2230', '#E4572E', '#F4B840'), s_torch),
    ('20-vrchol', 'Vrchol', 'Hora s vlajkou na vrcholu: prodej firmy jako vrchol celé podnikatelské cesty.', ('#16324F', '#E4572E', '#8FA9BF'), s_peak),
    ('21-kompas', 'Kompas', 'Směr a orientace v nejdůležitějším rozhodnutí majitele. Sever zvýrazněný barvou.', ('#13293D', '#D9822B'), s_compass),
    ('22-most', 'Most', 'Most mezi majitelem a kupcem nebo nástupcem. Spojuje dva břehy, ani jeden nemusí ustoupit.', ('#0F3B57', '#3FA7C9'), s_bridge),
    ('23-kostky', 'Kostky', 'Písmeno L poskládané z kostek ve 3D – firma postavená kus po kusu, pevná a přehledná.', ('#13293D', '#2F6690', '#9CC3E4'), s_cubes),
    ('24-krajina', 'Krajina', 'Slunce nad krajinou v barevné dlaždici: nový začátek pro majitele i pro firmu.', ('#13324B', '#F2B33D', '#3D7A63', '#6FAE84'), s_landscape),
    # kolo 5 (12. 12.) – každý symbol vystihuje konkrétní část toho, co Legacy Enterprises dělá
    ('25-klic-l', 'Klíč ve tvaru L', 'Předání firmy + jméno značky v jednom: klíč, jehož dřík a zuby tvoří písmeno L. Firma připravená tak, aby se dala předat jako klíče.', ('#14304F', '#E0A030'), s_keyl),
    ('26-odkaz', 'Odkaz', 'Legacy česky znamená odkaz – a odkaz je i článek řetězu. Dva propojené články: majitel a kupec nebo nástupce, jeden řetěz, nic se nepřetrhne.', ('#1B2F4B', '#C9953C'), s_link),
    ('27-rust', 'Růst k prodeji', 'Tři sloupce přípravy a čtvrtý jako šipka vzhůru: během 18–36 měsíců firma získá na hodnotě a pak se prodá za cenu, kterou si zaslouží.', ('#16324F', '#2E9E6A'), s_growth),
    ('28-cas', 'Včas', 'Přesýpací hodiny: příprava na prodej se dělá 18–36 měsíců dopředu. Hodnota se přesypává do firmy, dokud je na to čas.', ('#1C2B3A', '#D9822B'), s_hourglass),
    ('29-exit', 'Exit', 'Čtverec je firma, šipka je majitel, který z ní odchází připravenou cestou. Firma zůstává stát – to je celý smysl přípravy.', ('#111827', '#E4572E'), s_exit),
    ('30-podpis', 'Podpis', 'Hrot pera a tah podpisu: okamžik, kdy se podepisuje smlouva o prodeji – a zároveň „odkaz“, který majitel píše celý život.', ('#1D2A3A', '#B8893B'), s_nib),
    ('31-pokracovani', 'Pokračování', 'Plné L a jeho obrys o krok dál: stejná firma, stejný základ, v dalších rukou. Odkaz, který pokračuje i bez zakladatele.', ('#12355B', '#E0A030'), s_echo),
    ('32-skutecna-hodnota', 'Skutečná hodnota', 'Lupa nad rostoucími sloupci: „Vaše firma stojí víc, než si myslíte. Ukážeme vám, o kolik.“ – první věc, kterou Legacy pro majitele dělá.', ('#13293D', '#2E9E6A'), s_lens),
    # kolo 6 (12. 12.) – myšlenky 26 Odkaz a 28 Včas v jiném, moderním provedení + nové moderní směry
    ('33-odkaz-prekryv', 'Odkaz · překryv', 'Myšlenka 26 moderně: dva články se nepřekrývají „pod a nad“, ale prolínají – v místě spojení vzniká třetí barva. Spojení dvou generací vytváří něco nového.', ('#3730A3', '#14B8A6', '#0F172A'), s_link_overlap),
    ('34-odkaz-odznak', 'Odkaz · odznak', 'Myšlenka 26 jako kulatý odznak: propojené články vyřezané do plné plochy. Funguje skvěle jako ikona a razítko.', ('#0F2E4C', '#E0A030'), s_link_badge),
    ('35-odkaz-nekonecno', 'Odkaz · nekonečno', 'Myšlenka 26 jako jedna nepřerušená stuha s barevným přechodem: odkaz, který nekončí, jen přechází z jedné barvy do druhé – od majitele k nástupci.', ('#4338CA', '#06B6D4'), s_infinity),
    ('36-odkaz-dve-l', 'Odkaz · dvě L', 'Myšlenka 26 z písmen: dvě L do sebe zaklesnutá jako články řetězu. Dvě generace, jedno jméno, nerozpojitelné.', ('#111827', '#F97316'), s_l_link),
    ('37-vcas-trojuhelniky', 'Včas · geometrie', 'Myšlenka 28 zjednodušená na dva trojúhelníky: horní prázdný s posledním zrnkem, dolní plný. Čas přípravy se proměnil v hodnotu.', ('#1E293B', '#F59E0B'), s_hg_triangles),
    ('38-vcas-dlazdice', 'Včas · dlaždice', 'Myšlenka 28 jako moderní dlaždice aplikace: přesýpací hodiny vyřezané do plochy, zbývající a nasypaný čas barevně.', ('#7C2D12', '#FDBA74'), s_hg_badge),
    ('39-vcas-misky', 'Včas · dvě misky', 'Myšlenka 28 abstraktně: dvě misky a padající zrnko. Horní (čas) se vyprazdňuje, dolní (hodnota firmy) se plní.', ('#1E1B4B', '#7C3AED', '#22D3EE'), s_hg_bowls),
    ('40-odkaz-v-case', 'Odkaz v čase', 'Spojení obou myšlenek: přesýpací hodiny, jejichž baňky jsou dva propojené články řetězu. Předání, které se připravuje včas.', ('#0F2E4C', '#0EA5A4', '#E0A030', '#0A1B2C'), s_hg_links),
    ('41-stuha', 'Stuha', 'Nový moderní směr: písmeno L jako přeložená stuha – jeden pruh, který na rohu změní směr. Firma pokračuje, jen jiným směrem.', ('#1D4ED8', '#60A5FA', '#1E3A8A'), s_ribbon),
    ('42-prunik', 'Průnik', 'Nový moderní směr: dva kruhy – majitel a nástupce nebo kupec. Jejich průnik je to, co se předává: firma, hodnota, odkaz.', ('#0F766E', '#F59E0B', '#134E4A'), s_venn),
]
def round_of(num):
    n = int(num)
    return 2 if n <= 8 else 3 if n <= 16 else 4 if n <= 24 else 5 if n <= 32 else 6


ROUND_TITLES = {2: 'Kolo 2 – nevybrané návrhy', 3: 'Kolo 3 – nevybrané návrhy (styly písma)',
                4: 'Kolo 4 – obrazové symboly (hodnocení 7/10: příliš obecné)',
                5: 'Kolo 5 – podstata Legacy (líbily se myšlenky 26 Odkaz a 28 Včas, ne jejich provedení)'}
SHORTLIST = ['01']          # užší výběr majitele
CURRENT = 6                 # aktuální kolo


def render(fn, ink, acc, pad=0):
    c = Canvas()
    fn(c, ink, acc)
    return c.svg(pad)


def render4(fn, pal, mono, text_color, pad=0):
    c = Canvas()
    fn(c, pal, mono, text_color)
    return c.svg(pad)


def card(num, name, idea, ink, color, white, black, icon):
    return f'''<article class="card" id="n{num}">
  <div class="stage">{inline(color)}</div>
  <div class="row"><span class="dark" style="background:{ink}">{inline(white)}</span>{icon}<span class="mini">{inline(black)}</span></div>
  <h2><span>{num}</span> {html.escape(name)}</h2>
  <p>{html.escape(idea)}</p>
</article>'''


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
        cards.append((num, card(num, name, idea, ink, color, white, black, icon)))
    for slug, name, idea, pal, sym in LOGOS4:
        fn = with_wm(sym)
        SEP[0] = '#FFFFFF'
        color = render4(fn, pal, False, '#151515')
        black = render4(fn, ('#000000',) * len(pal), True, '#000000')
        SEP[0] = pal[0]
        white = render4(fn, ('#FFFFFF',) + pal[1:], False, '#FFFFFF')
        c = Canvas()
        sym(c, ('#FFFFFF',) + pal[1:], False)
        ic = c.svg(pad=12, label='ikona')
        SEP[0] = '#FFFFFF'
        csym = Canvas()
        sym(csym, pal, False)
        symbol = csym.svg(label='symbol')
        for suffix, sv in (('', color), ('-bila', white), ('-cerna', black), ('-ikona', ic), ('-symbol', symbol)):
            open(os.path.join(OUT, f'{slug}{suffix}.svg'), 'w').write(sv)
        icon = f'<span class="ico" style="background:{pal[0]}">{inline(ic)}</span>'
        num = slug[:2]
        cards.append((num, card(num, name, idea, pal[0], color, white, black, icon)))
    cards.sort()
    past = ''.join(
        f'<details class="past"><summary>{ROUND_TITLES[r]} ({sum(1 for n, _ in cards if round_of(n) == r and n not in SHORTLIST)})</summary>'
        f'<div class="grid small">{"".join(cd for n, cd in cards if round_of(n) == r and n not in SHORTLIST)}</div></details>'
        for r in sorted(ROUND_TITLES, reverse=True))
    page = f'''<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<title>Návrhy loga Legacy</title>
<meta name="description" content="Jednoduché návrhy loga Legacy Enterprises k výběru: užší výběr a nová kola.">
<meta name="claude:search" content="Legacy Enterprises logo návrhy odkaz řetěz přesýpací hodiny včas moderní">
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
.sec-note{{color:var(--mut);margin:-6px 0 16px;max-width:70ch}}.past{{margin-top:24px}}.past summary{{cursor:pointer;font-weight:600;font-size:1.05rem;color:var(--mut);padding:8px 0}}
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
<h2 class="sec">Kolo {CURRENT} – Odkaz a Včas jinak, moderně <small>{sum(1 for n, _ in cards if round_of(n) == CURRENT)}</small></h2>
<p class="sec-note">Z kola 5 se líbily myšlenky <b>26 Odkaz</b> (legacy = odkaz = článek řetězu) a <b>28 Včas</b> (příprava 18–36 měsíců předem). Tady jsou v jiném, modernějším provedení (33–39), jejich spojení (40) a dva nové moderní směry (41–42). Název je písmem z 01.</p>
<div class="grid">
{''.join(c for n, c in cards if round_of(n) == CURRENT)}
</div>
{past}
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
    print('✓', len(LOGOS) + len(LOGOS4), 'návrhů →', OUT)


if __name__ == '__main__':
    main()
