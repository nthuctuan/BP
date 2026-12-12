"""Brand portfolio Legacy Enterprises – generátor log, palet a tiskových podkladů.

  python3 tools/brand/fonts.py      # statické řezy písem → brand/fonts
  python3 tools/brand/build.py      # loga (SVG), tokeny, HTML zdroje tiskovin
  node tools/brand/render.mjs       # PNG loga, PDF tiskoviny, náhledy
  python3 tools/brand/office.py     # šablony DOCX a PPTX

Texty log se převádějí na křivky (fontTools + HarfBuzz s kerningem), SVG tedy nepotřebují písma.
"""
import json, os, re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

try:
    import uharfbuzz as hb
except ImportError:  # bez HarfBuzz: bez kerningu
    hb = None

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTS = os.path.join(ROOT, 'brand', 'fonts')
OUT = os.path.join(ROOT, 'brand')
PRINT = os.path.join(ROOT, 'tools', 'brand', '.cache', 'print')
FONT_DIRS = [FONTS, os.path.join(ROOT, 'tools', 'brand', '.cache', 'static')]

# ---------------------------------------------------------------- směry
DIRECTIONS = [
    {
        'id': 'a-klenak', 'letter': 'A', 'name': 'Klenák', 'kind': 'Evoluce',
        'tagline': 'Firma, která drží i bez vás.',
        'idea': 'Klenák je kámen na vrcholu oblouku, který drží celou stavbu. Přesně to děláme s firmou před prodejem: '
                'aby stála i ve chvíli, kdy z ní majitel odejde.',
        'colors': [
            {'id': 'ink', 'name': 'Inkoust', 'hex': '#0F2A44', 'role': 'Hlavní barva – text, plochy, logo', 'share': 55},
            {'id': 'stone', 'name': 'Vápenec', 'hex': '#F3EFE6', 'role': 'Podklad – papír, pozadí', 'share': 30},
            {'id': 'brass', 'name': 'Mosaz', 'hex': '#B8893B', 'role': 'Akcent – klenák, linky, čísla (ne pro drobný text)', 'share': 10},
            {'id': 'slate', 'name': 'Břidlice', 'hex': '#5B6B7A', 'role': 'Doplňková – popisky, grafy', 'share': 5},
        ],
        'fonts': {'display': ('Lora', 'Lora-SemiBold'), 'text': ('Inter', 'Inter-Regular'),
                  'display_css': 'Lora', 'text_css': 'Inter'},
        'assets': ['Tvar klenáku (lichoběžník) – rámeček fotek, odrážky, výřezy', 'Dvojice inkoust + mosaz',
                   'Kapitálky LEGACY s rozpaleným ENTERPRISES', 'Věta „Firma, která drží i bez vás.“'],
        'voice': 'Klidný, věcný, rozvážný. Mluví jako zkušený rodinný poradce: krátké věty, žádná módní slova.',
        'headline': 'Kolik bude vaše firma stát, až v ní nebudete?',
    },
    {
        'id': 'b-stafeta', 'letter': 'B', 'name': 'Štafeta', 'kind': 'Odvážná',
        'tagline': 'Předání v nejlepší formě.',
        'idea': 'Dvě písmena L, která si předávají čtverec: jedno odchází, druhé přebírá. Značka stojí na okamžiku předání – '
                'mezi majitelem a nástupcem, prodávajícím a kupcem.',
        'colors': [
            {'id': 'green', 'name': 'Smrk', 'hex': '#0D4D3B', 'role': 'Hlavní barva – logo, plochy, nadpisy', 'share': 45},
            {'id': 'paper', 'name': 'Bílá', 'hex': '#FFFFFF', 'role': 'Podklad', 'share': 35},
            {'id': 'signal', 'name': 'Signál', 'hex': '#FF5A1F', 'role': 'Akcent – druhé L, výzvy k akci, zvýraznění (ne pro drobný text)', 'share': 10},
            {'id': 'ink', 'name': 'Uhel', 'hex': '#111614', 'role': 'Text', 'share': 5},
            {'id': 'mist', 'name': 'Mlha', 'hex': '#E3EFE9', 'role': 'Doplňková – podklady boxů, tabulky', 'share': 5},
        ],
        'fonts': {'display': ('Schibsted Grotesk', 'SchibstedGrotesk-ExtraBold'), 'text': ('Schibsted Grotesk', 'SchibstedGrotesk-Regular'),
                  'display_css': 'Schibsted Grotesk', 'text_css': 'Schibsted Grotesk'},
        'assets': ['Symbol dvou L – a jeho rohy jako rámeček obsahu', 'Signální oranžová', 'Tučné bezpatkové písmo s malými písmeny',
                   'Věta „Předání v nejlepší formě.“'],
        'voice': 'Přímý, energický, sebevědomý. Krátké výzvy, aktivní slovesa, konkrétní čísla.',
        'headline': 'Je vaše firma připravená na předání?',
    },
    {
        'id': 'c-letokruhy', 'letter': 'C', 'name': 'Letokruhy', 'kind': 'Emotivní',
        'tagline': 'Hodnota, která roste léta.',
        'idea': 'Letokruhy jsou roky práce, které majitel do firmy vložil. Vnější kruh v barvě značky je okamžik, kdy se '
                'ta hodnota ocení. Motiv funguje jako logo, textura i graf (kruh = rok).',
        'colors': [
            {'id': 'bordeaux', 'name': 'Bordó', 'hex': '#6B1D33', 'role': 'Hlavní barva – logo, plochy, nadpisy', 'share': 40},
            {'id': 'linen', 'name': 'Len', 'hex': '#F1E9DC', 'role': 'Podklad', 'share': 35},
            {'id': 'graphite', 'name': 'Grafit', 'hex': '#26211F', 'role': 'Text, letokruhy', 'share': 15},
            {'id': 'oak', 'name': 'Dub', 'hex': '#A8743F', 'role': 'Akcent – grafy, ikony (ne pro drobný text)', 'share': 10},
        ],
        'fonts': {'display': ('Fraunces', 'Fraunces-SemiBold'), 'text': ('Inter', 'Inter-Regular'),
                  'display_css': 'Fraunces', 'text_css': 'Inter'},
        'assets': ['Letokruhy – logo, textura pozadí, infografika let', 'Bordó (v kategorii poradenství neobvyklá)',
                   'Měkké patkové písmo Fraunces', 'Věta „Hodnota, která roste léta.“'],
        'voice': 'Lidský, uznalý, osobní. Oceňuje práci majitele, mluví o letech, rodině a odkazu – bez patosu.',
        'headline': 'Léta jste budovali hodnotu. Nechte si ji ocenit.',
    },
]
C = {d['id']: {c['id']: c['hex'] for c in d['colors']} for d in DIRECTIONS}


def cmyk(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))
    k = 1 - max(r, g, b)
    if k >= 1:
        return [0, 0, 0, 100]
    return [round((1 - x - k) / (1 - k) * 100) for x in (r, g, b)] + [round(k * 100)]


def rgb(hex_):
    return [int(hex_[i:i + 2], 16) for i in (1, 3, 5)]


# ---------------------------------------------------------------- text → křivky
_fonts = {}


def _load(name):
    if name not in _fonts:
        path = next(p for p in (os.path.join(d, name + '.ttf') for d in FONT_DIRS) if os.path.exists(p))
        tt = TTFont(path)
        hbf = hb.Font(hb.Face(hb.Blob.from_file_path(path))) if hb else None
        _fonts[name] = (tt, hbf, tt['head'].unitsPerEm, tt['OS/2'].sCapHeight)
    return _fonts[name]


def _num(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


def _glyphs(name, text):
    tt, hbf, upem, cap = _load(name)
    if hbf:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(hbf, buf, {'kern': True, 'liga': False})
        return [(tt.getGlyphName(i.codepoint), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
    cmap, hmtx = tt.getBestCmap(), tt['hmtx']
    return [(cmap[ord(ch)], hmtx[cmap[ord(ch)]][0], 0, 0) for ch in text]


def measure(name, text, cap, track=0.0):
    tt, _, upem, caph = _load(name)
    s = cap / caph
    g = _glyphs(name, text)
    return sum(a for _, a, _, _ in g) * s + track * (len(g) - 1)


def text_path(name, text, cap, x=0.0, baseline=0.0, track=0.0):
    """Text jako SVG path. cap = výška verzálek v px, track = prostrkání v px. Vrací (d, šířka)."""
    tt, _, upem, caph = _load(name)
    s = cap / caph
    gs = tt.getGlyphSet()
    pen = SVGPathPen(gs, ntos=_num)
    cx = 0.0
    glyphs = _glyphs(name, text)
    for i, (g, adv, xo, yo) in enumerate(glyphs):
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x + cx + xo * s, baseline - yo * s)))
        cx += adv * s + (track if i < len(glyphs) - 1 else 0)
    return pen.getCommands(), cx


def justify(name, text, cap, width):
    """Prostrkání tak, aby text měl danou šířku."""
    n = len(_glyphs(name, text))
    return (width - measure(name, text, cap)) / max(n - 1, 1)


# ---------------------------------------------------------------- symboly (box 100×100)
def symbol(d, mode, ox=0.0, oy=0.0, size=100.0):
    k = size / 100
    t = f'translate({_num(ox)} {_num(oy)}) scale({_num(k)})'
    col = C[d['id']]
    mono = {'black': '#000000', 'white': '#FFFFFF'}.get(mode)
    if d['id'] == 'a-klenak':
        stone = 'M18 10H82L70 90H30Z'
        L = 'M38 24H50V63H64V75H38Z'
        if mono:
            return f'<path transform="{t}" fill="{mono}" fill-rule="evenodd" d="{stone}{L}"/>'
        fill_stone = col['ink'] if mode == 'color' else '#FFFFFF'
        return (f'<g transform="{t}"><path fill="{fill_stone}" d="{stone}"/>'
                f'<path fill="{col["brass"]}" d="{L}"/></g>')
    if d['id'] == 'b-stafeta':
        l1, l2 = 'M10 10H34V66H60V90H10Z', 'M90 90H66V34H40V10H90Z'
        if mono:
            return f'<path transform="{t}" fill="{mono}" d="{l1}{l2}"/>'
        a = col['green'] if mode == 'color' else '#FFFFFF'
        return f'<g transform="{t}"><path fill="{a}" d="{l1}"/><path fill="{col["signal"]}" d="{l2}"/></g>'
    # c-letokruhy
    inner = mono or (col['graphite'] if mode == 'color' else '#FFFFFF')
    outer = mono or (col['bordeaux'] if mode == 'color' else col['oak'])
    parts = []
    radii = [12, 22, 32, 44]
    for i, r in enumerate(radii):
        tt = r / 44
        cx, cy = 42 + 8 * tt, 56 - 6 * tt
        last = i == len(radii) - 1
        parts.append(f'<ellipse cx="{_num(cx)}" cy="{_num(cy)}" rx="{_num(r)}" ry="{_num(r * 0.93)}" fill="none" '
                     f'stroke="{outer if last else inner}" stroke-width="{6.5 if last else 3.4}"/>')
    parts.append(f'<ellipse cx="42" cy="56" rx="3.6" ry="3.3" fill="{inner}"/>')
    return f'<g transform="{t}">' + ''.join(parts) + '</g>'


# ---------------------------------------------------------------- wordmarky
def wordmark(d, mode, x, y, layout):
    """Vrací (svg, šířka, výška). layout: 'h' (vedle symbolu, svisle vystředěno na y..y+100) / 's' (pod symbolem)."""
    col = C[d['id']]
    white = mode == 'white'
    mono = {'black': '#000000', 'white': '#FFFFFF'}.get(mode)
    if d['id'] == 'a-klenak':
        c1 = mono or col['ink']
        c2 = mono or col['ink']
        cap1, cap2, gap = 30, 11.5, 13
        w1 = measure('Lora-SemiBold', 'LEGACY', cap1, track=cap1 * 0.16)
        tr2 = justify('Lora-Medium', 'ENTERPRISES', cap2, w1)
        top = y + (100 - (cap1 + gap + cap2)) / 2 if layout == 'h' else y
        b1, b2 = top + cap1, top + cap1 + gap + cap2
        x0 = x if layout == 'h' else x - w1 / 2
        p1, _ = text_path('Lora-SemiBold', 'LEGACY', cap1, x0, b1, cap1 * 0.16)
        p2, _ = text_path('Lora-Medium', 'ENTERPRISES', cap2, x0, b2, tr2)
        return f'<path fill="{c1}" d="{p1}"/><path fill="{c2}" d="{p2}"/>', w1, cap1 + gap + cap2
    if d['id'] == 'b-stafeta':
        c = mono or col['ink']
        cap = 30
        if layout == 'h':
            w1 = measure('SchibstedGrotesk-ExtraBold', 'Legacy', cap, -0.4)
            sp = cap * 0.34
            w2 = measure('SchibstedGrotesk-Regular', 'Enterprises', cap, -0.2)
            b = y + 50 + cap / 2
            p1, _ = text_path('SchibstedGrotesk-ExtraBold', 'Legacy', cap, x, b, -0.4)
            p2, _ = text_path('SchibstedGrotesk-Regular', 'Enterprises', cap, x + w1 + sp, b, -0.2)
            return f'<path fill="{c}" d="{p1}{p2}"/>', w1 + sp + w2, cap
        w1 = measure('SchibstedGrotesk-ExtraBold', 'Legacy', cap, -0.4)
        w2 = measure('SchibstedGrotesk-Regular', 'Enterprises', cap, -0.2)
        b1, b2 = y + cap, y + cap * 2 + 12
        p1, _ = text_path('SchibstedGrotesk-ExtraBold', 'Legacy', cap, x - w1 / 2, b1, -0.4)
        p2, _ = text_path('SchibstedGrotesk-Regular', 'Enterprises', cap, x - w2 / 2, b2, -0.2)
        return f'<path fill="{c}" d="{p1}{p2}"/>', max(w1, w2), cap * 2 + 12 + 7
    # c-letokruhy
    c1 = mono or col['graphite']
    c2 = mono or col['bordeaux']
    cap1, cap2, gap = 36, 10, 27
    w1 = measure('Fraunces-SemiBold', 'Legacy', cap1, -0.3)
    tr2 = justify('Inter-Medium', 'ENTERPRISES', cap2, w1 - 2)
    top = y + (100 - (cap1 + gap + cap2)) / 2 if layout == 'h' else y
    b1, b2 = top + cap1, top + cap1 + gap + cap2
    x0 = x if layout == 'h' else x - w1 / 2
    p1, _ = text_path('Fraunces-SemiBold', 'Legacy', cap1, x0, b1, -0.3)
    p2, _ = text_path('Inter-Medium', 'ENTERPRISES', cap2, x0 + 1, b2, tr2)
    return f'<path fill="{c1}" d="{p1}"/><path fill="{c2}" d="{p2}"/>', w1, cap1 + gap + cap2


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_num(w)} {_num(h)}" width="{_num(w)}" height="{_num(h)}" '
            f'role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n')


def lockup_h(d, mode, pad=0):
    gap = 26 if d['id'] != 'b-stafeta' else 22
    wm, ww, _ = wordmark(d, mode, pad + 100 + gap, pad, 'h')
    return svg(100 + gap + ww + 2 * pad, 100 + 2 * pad, symbol(d, mode, pad, pad) + wm, 'Legacy Enterprises')


def lockup_s(d, mode, pad=0):
    ww = wordmark(d, mode, 0, 0, 's')[1]
    w = max(100, ww) + 2 * pad
    wm, _, wh = wordmark(d, mode, w / 2, pad + 100 + 26, 's')
    return svg(w, pad + 100 + 26 + wh + 4 + pad, symbol(d, mode, w / 2 - 50, pad) + wm, 'Legacy Enterprises')


def favicon(d):
    col = C[d['id']]
    bg = col.get('ink') if d['id'] == 'a-klenak' else col.get('green') or col.get('bordeaux')
    if d['id'] == 'a-klenak':
        inner = symbol(d, 'onDark', 10, 10, 44)
    elif d['id'] == 'b-stafeta':
        inner = symbol(d, 'onDark', 11, 11, 42)
    else:
        inner = symbol(d, 'onDark', 9, 9, 46)
    return svg(64, 64, f'<rect width="64" height="64" rx="14" fill="{bg}"/>{inner}', 'Legacy Enterprises')


def motif(d):
    """Velký dekorativní motiv pro obálky a pozadí (průhledný)."""
    col = C[d['id']]
    if d['id'] == 'a-klenak':
        body = (f'<path d="M18 10H82L70 90H30Z" fill="none" stroke="{col["brass"]}" stroke-width="0.6"/>'
                f'<path d="M6 10H94" stroke="{col["brass"]}" stroke-width="0.3"/>')
        return svg(100, 100, body, 'motiv')
    if d['id'] == 'b-stafeta':
        return svg(100, 100, symbol(d, 'color'), 'motiv')
    rings = []
    for i in range(14):
        r = 6 + i * 7
        t = r / 97
        rings.append(f'<ellipse cx="{_num(84 + 16 * t)}" cy="{_num(112 - 12 * t)}" rx="{r}" ry="{_num(r * 0.93)}" '
                     f'fill="none" stroke="currentColor" stroke-width="{2 if i % 4 == 3 else 0.9}"/>')
    return svg(200, 200, ''.join(rings), 'motiv')


# ---------------------------------------------------------------- tokeny
def tokens(d):
    lines = [f'/* Legacy Enterprises – návrh {d["letter"]} „{d["name"]}“ – barevné a typografické tokeny */', ':root {']
    for c in d['colors']:
        lines.append(f'  --le-{c["id"]}: {c["hex"]}; /* {c["name"]} – {c["role"]} */')
    lines.append(f'  --le-font-display: "{d["fonts"]["display_css"]}", Georgia, serif;' if d['id'] != 'b-stafeta'
                 else f'  --le-font-display: "{d["fonts"]["display_css"]}", Arial, sans-serif;')
    lines.append(f'  --le-font-text: "{d["fonts"]["text_css"]}", Arial, sans-serif;')
    lines.append('}')
    return '\n'.join(lines) + '\n'


def palette_json(d):
    return [{**c, 'rgb': rgb(c['hex']), 'cmyk_orientacni': cmyk(c['hex'])} for c in d['colors']]


# ---------------------------------------------------------------- tiskoviny (HTML → PDF/PNG v render.mjs)
FONT_FACES = ''.join(
    f'@font-face{{font-family:"{fam}";src:url("file://{FONTS}/{f}.ttf");font-weight:{w};}}'
    for fam, f, w in [('Lora', 'Lora-SemiBold', 600), ('Lora', 'Lora-Medium', 500), ('Lora', 'Lora-Regular', 400),
                      ('Inter', 'Inter-Regular', 400), ('Inter', 'Inter-Medium', 500), ('Inter', 'Inter-SemiBold', 600),
                      ('Schibsted Grotesk', 'SchibstedGrotesk-ExtraBold', 800), ('Schibsted Grotesk', 'SchibstedGrotesk-Medium', 500),
                      ('Schibsted Grotesk', 'SchibstedGrotesk-Regular', 400), ('Fraunces', 'Fraunces-SemiBold', 600),
                      ('Fraunces', 'Fraunces-Regular', 400)])

PERSON = {'name': 'Thuc Tuan Nguyen', 'role': 'Zakladatel a CEO', 'email': 'contact@legacyenterprises.cz',
          'web': 'legacyenterprises.cz', 'phone': '+420 000 000 000'}


def inline(svg_text):
    s = re.sub(r'<title>.*?</title>', '', svg_text)
    s = re.sub(r' width="[\d.]+" height="[\d.]+"', ' width="100%" height="100%"', s, count=1)
    return s.replace('<svg ', '<svg preserveAspectRatio="xMidYMid meet" ')


def page(css, body, w, h):
    return (f'<!doctype html><html lang="cs"><head><meta charset="utf-8"><style>{FONT_FACES}'
            f'@page{{size:{w} {h};margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}'
            f'html,body{{width:{w};height:{h}}}body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}{css}</style></head>'
            f'<body>{body}</body></html>')


def print_pieces(d, logos):
    col = C[d['id']]
    did = d['id']
    disp, text = d['fonts']['display_css'], d['fonts']['text_css']
    p = PERSON
    pieces = {}
    h_color, h_white = inline(logos['horizontalni']), inline(logos['horizontalni-bila'])
    sym_white = inline(svg(100, 100, symbol(d, 'onDark'), 's'))
    motif_svg = inline(motif(d))

    # ---- vizitka 85×55 mm + 3 mm spadávka
    if did == 'a-klenak':
        bg_f, ink, bg_b = col['stone'], col['ink'], col['ink']
        back = (f'<div class="mot">{inline(svg(100, 100, symbol(d, "onDark"), "s"))}</div>'
                f'<p class="tag" style="color:#fff">{d["tagline"]}</p>')
        extra = f'.mot{{position:absolute;right:-6mm;top:4mm;width:48mm;height:48mm;opacity:.95}}.rule{{background:{col["brass"]}}}'
    elif did == 'b-stafeta':
        bg_f, ink, bg_b = '#FFFFFF', col['ink'], col['green']
        back = (f'<div class="mot">{sym_white}</div><p class="tag" style="color:#fff">{d["tagline"]}</p>')
        extra = (f'.mot{{position:absolute;right:8mm;top:9mm;width:26mm;height:26mm}}.rule{{background:{col["signal"]}}}'
                 f'.front::after{{content:"";position:absolute;right:0;bottom:0;width:18mm;height:3mm;background:{col["signal"]}}}')
    else:
        bg_f, ink, bg_b = col['linen'], col['graphite'], col['bordeaux']
        back = (f'<div class="mot" style="color:rgba(241,233,220,.28)">{motif_svg}</div>'
                f'<p class="tag" style="color:{col["linen"]}">{d["tagline"]}</p>')
        extra = f'.mot{{position:absolute;right:-30mm;top:-26mm;width:100mm;height:100mm}}.rule{{background:{col["oak"]}}}'
    card_css = (f'.card{{position:relative;width:91mm;height:61mm;overflow:hidden;page-break-after:always}}'
                f'.front{{background:{bg_f};color:{ink}}}.back{{background:{bg_b}}}'
                f'.logo{{position:absolute;left:9mm;top:9.5mm;height:9.5mm;width:60mm}}.logo svg{{height:100%;width:auto}}'
                f'.who{{position:absolute;left:9mm;bottom:9.5mm}}'
                f'.nm{{font:{"800" if did == "b-stafeta" else "600"} 11.5pt "{disp}";letter-spacing:{"-.01em" if did == "b-stafeta" else "0"}}}'
                f'.rl{{font:400 7pt "{text}";opacity:.8;margin-top:.6mm}}'
                f'.ct{{position:absolute;right:9mm;bottom:9.5mm;text-align:right;font:400 6.2pt/1.55 "{text}"}}'
                f'.rule{{position:absolute;left:9mm;bottom:21mm;width:9mm;height:.5mm}}'
                f'.tag{{position:absolute;left:9mm;bottom:9mm;width:52mm;font:{"800" if did == "b-stafeta" else "600"} 13pt/1.15 "{disp}"}}'
                + extra)
    front = (f'<section class="card front"><div class="logo">{h_color}</div><span class="rule"></span>'
             f'<div class="who"><p class="nm">{p["name"]}</p><p class="rl">{p["role"]}</p></div>'
             f'<p class="ct">{p["phone"]}<br>{p["email"]}<br>{p["web"]}</p></section>')
    pieces['vizitka'] = page(card_css, front + f'<section class="card back">{back}</section>', '91mm', '61mm')

    # ---- hlavičkový papír A4 s ukázkovým dopisem
    deco = ''
    if did == 'a-klenak':
        deco = (f'<div style="position:absolute;left:20mm;right:20mm;top:37mm;height:.35mm;background:{col["brass"]}"></div>'
                f'<div style="position:absolute;right:20mm;bottom:11.6mm;width:4mm;height:4mm">{inline(svg(100, 100, symbol(d, "color"), "s"))}</div>')
    elif did == 'b-stafeta':
        deco = (f'<div style="position:absolute;left:0;top:0;width:12mm;height:60mm;background:{col["green"]}"></div>'
                f'<div style="position:absolute;right:0;bottom:0;width:60mm;height:6mm;background:{col["signal"]}"></div>')
    else:
        deco = f'<div style="position:absolute;right:-60mm;bottom:-70mm;width:170mm;height:170mm;color:rgba(107,29,51,.10)">{motif_svg}</div>'
    letter_css = (f'.pg{{position:relative;width:210mm;height:297mm;overflow:hidden;background:#fff;color:{ink};font:400 10pt/1.6 "{text}"}}'
                  f'.lh{{position:absolute;left:{26 if did == "b-stafeta" else 20}mm;top:16mm;height:15mm;width:90mm}}.lh svg{{height:100%;width:auto}}'
                  f'.adr{{position:absolute;right:20mm;top:17mm;text-align:right;font:400 7.5pt/1.6 "{text}";opacity:.75}}'
                  f'.body{{position:absolute;left:{26 if did == "b-stafeta" else 20}mm;right:24mm;top:58mm}}'
                  f'.body h1{{font:{"800" if did == "b-stafeta" else "600"} 17pt/1.2 "{disp}";color:{list(col.values())[0]};margin:12mm 0 6mm}}'
                  f'.body p{{margin-bottom:3.4mm;max-width:150mm}}.meta{{font-size:9pt;opacity:.75}}'
                  f'.sig{{margin-top:10mm}}.sig b{{font:{"800" if did == "b-stafeta" else "600"} 11pt "{disp}"}}'
                  f'.ft{{position:absolute;left:{26 if did == "b-stafeta" else 20}mm;right:{27 if did == "a-klenak" else 20}mm;bottom:12mm;border-top:.3mm solid {ink}33;padding-top:3mm;'
                  f'display:flex;justify-content:space-between;font:400 7pt/1.5 "{text}";opacity:.8}}')
    letter = (f'<div class="pg">{deco}<div class="lh">{h_color}</div>'
              f'<p class="adr">Legacy Enterprises s.r.o.<br>Praha<br>{p["email"]}<br>{p["web"]}</p>'
              f'<div class="body"><p class="meta">Praha 12. 12. 2026</p><p class="meta">Vážený pan<br>Jan Novák<br>Teplo Servis s.r.o.</p>'
              f'<h1>Shrnutí úvodního rozhovoru</h1>'
              f'<p>Vážený pane Nováku,</p><p>děkujeme za čas, který jste nám věnoval. Jak jsme se domluvili, posíláme stručné shrnutí '
              f'a návrh dalšího postupu.</p><p>V prvních šesti týdnech zmapujeme, co dnes ovlivňuje hodnotu vaší firmy: závislost '
              f'na vaší osobě, kvalitu finančních výkazů, smlouvy se zákazníky a procesy. Výsledkem bude přehled priorit '
              f'a odhad, o kolik se hodnota firmy může během přípravy změnit.</p>'
              f'<p>Navrhujeme další schůzku v lednu, na které projdeme první zjištění.</p>'
              f'<div class="sig"><p>S pozdravem</p><p style="margin-top:8mm"><b>{p["name"]}</b><br>{p["role"]}</p></div></div>'
              f'<div class="ft"><span>Legacy Enterprises s.r.o. · IČO [doplnit] · Praha</span><span>{p["email"]} · {p["web"]}</span></div></div>')
    pieces['hlavickovy-papir'] = page(letter_css, letter, '210mm', '297mm')

    # ---- příspěvek na LinkedIn 1200×627
    if did == 'a-klenak':
        li_bg, li_fg, li_logo = col['ink'], '#FFFFFF', h_white
        li_art = f'<div style="position:absolute;right:70px;top:60px;width:500px;height:500px">{inline(svg(100, 100, symbol(d, "onDark"), "s"))}</div>'
    elif did == 'b-stafeta':
        li_bg, li_fg, li_logo = '#FFFFFF', col['ink'], h_color
        li_art = f'<div style="position:absolute;right:70px;top:84px;width:460px;height:460px">{inline(svg(100, 100, symbol(d, "color"), "s"))}</div>'
    else:
        li_bg, li_fg, li_logo = col['bordeaux'], col['linen'], h_white
        li_art = f'<div style="position:absolute;right:-180px;top:-200px;width:900px;height:900px;color:rgba(241,233,220,.22)">{motif_svg}</div>'
    li_css = (f'.li{{position:relative;width:1200px;height:627px;overflow:hidden;background:{li_bg};color:{li_fg}}}'
              f'.li h1{{position:absolute;left:72px;top:150px;width:{560 if did != "c-letokruhy" else 700}px;font:{"800" if did == "b-stafeta" else "600"} 58px/1.08 "{disp}";letter-spacing:-.01em}}'
              f'.li .lg{{position:absolute;left:72px;bottom:64px;height:52px;width:420px}}.li .lg svg{{height:100%;width:auto}}'
              f'.li .tg{{position:absolute;left:72px;top:90px;font:500 20px "{text}";opacity:.85}}')
    pieces['linkedin'] = page(li_css, f'<div class="li">{li_art}<p class="tg">{d["tagline"]}</p><h1>{d["headline"]}</h1><div class="lg">{li_logo}</div></div>', '1200px', '627px')

    # ---- web – úvodní obrazovka 1440×860
    primary = list(col.values())[0]
    accent = col.get('brass') or col.get('signal') or col.get('oak')
    ground = col.get('stone') or col.get('linen') or '#FFFFFF'
    btn_fg = '#FFFFFF'
    if did == 'a-klenak':
        art = f'<div class="art" style="background:{col["ink"]}"><div style="position:absolute;inset:90px 80px">{inline(svg(100, 100, symbol(d, "onDark"), "s"))}</div></div>'
    elif did == 'b-stafeta':
        art = f'<div class="art" style="background:{col["mist"]}"><div style="position:absolute;inset:110px 100px">{inline(svg(100, 100, symbol(d, "color"), "s"))}</div></div>'
    else:
        art = f'<div class="art" style="background:{col["bordeaux"]};color:rgba(241,233,220,.3)"><div style="position:absolute;inset:-120px -160px -40px 0">{motif_svg}</div></div>'
    web_css = (f'.w{{position:relative;width:1440px;height:860px;overflow:hidden;background:{ground};color:{ink};font:400 18px/1.6 "{text}"}}'
               f'.nav{{position:absolute;left:80px;right:80px;top:34px;height:44px;display:flex;align-items:center;gap:36px;font:500 16px "{text}"}}'
               f'.nav .lg{{height:44px;width:300px;margin-right:auto}}.nav .lg svg{{height:100%;width:auto}}'
               f'.nav .cta{{background:{primary};color:#fff;padding:12px 20px;border-radius:{"999px" if did == "b-stafeta" else "3px"}}}'
               f'.hero{{position:absolute;left:80px;top:200px;width:640px}}'
               f'.hero .ey{{font:600 15px "{text}";color:{accent if did != "a-klenak" else col["slate"]};margin-bottom:22px}}'
               f'.hero h1{{font:{"800" if did == "b-stafeta" else "600"} 68px/1.04 "{disp}";letter-spacing:-.02em;color:{primary if did != "b-stafeta" else col["ink"]}}}'
               f'.hero p{{margin-top:26px;max-width:540px;font-size:20px;opacity:.85}}'
               f'.hero .b{{display:inline-block;margin-top:36px;background:{primary};color:{btn_fg};font:600 18px "{text}";padding:18px 28px;border-radius:{"999px" if did == "b-stafeta" else "3px"}}}'
               f'.hero .b2{{margin-left:22px;font:600 18px "{text}";color:{primary};border-bottom:2px solid {accent}}}'
               f'.art{{position:absolute;right:0;top:120px;width:560px;bottom:0;overflow:hidden}}')
    web = (f'<div class="w"><div class="nav"><div class="lg">{h_color}</div><span>Pro majitele</span><span>Pro kupce</span>'
           f'<span>Legent AI</span><span>O nás</span><span class="cta">Domluvit rozhovor</span></div>{art}'
           f'<div class="hero"><p class="ey">Příprava firmy na prodej · 18–36 měsíců předem</p><h1>{d["headline"]}</h1>'
           f'<p>Připravíme firmu tak, aby fungovala bez vás – a kupci za ni zaplatili, co si zaslouží.</p>'
           f'<span class="b">Zjistit připravenost firmy</span><span class="b2">Jak to funguje</span></div></div>')
    pieces['web'] = page(web_css, web, '1440px', '860px')

    # ---- podpis e-mailu (HTML, tabulky a inline styly kvůli e-mailovým klientům)
    pieces['_podpis'] = (
        f'<!-- Podpis e-mailu – Legacy Enterprises, návrh {d["letter"]} „{d["name"]}“.\n'
        f'     Obrázek loga nahrajte na web (např. https://legacyenterprises.cz/brand/logo-podpis.png) a upravte src. -->\n'
        f'<table cellpadding="0" cellspacing="0" border="0" style="font-family:{text},Arial,sans-serif;color:{ink};font-size:13px;line-height:1.5">'
        f'<tr><td style="padding-right:16px;border-right:2px solid {accent};vertical-align:top">'
        f'<img src="logo-podpis.png" width="140" alt="Legacy Enterprises" style="display:block;border:0"></td>'
        f'<td style="padding-left:16px;vertical-align:top"><strong style="font-size:15px;color:{primary}">{p["name"]}</strong><br>'
        f'{p["role"]}<br><a href="mailto:{p["email"]}" style="color:{primary};text-decoration:none">{p["email"]}</a><br>'
        f'{p["phone"]} · <a href="https://{p["web"]}" style="color:{primary};text-decoration:none">{p["web"]}</a><br>'
        f'<span style="color:{accent if did != "b-stafeta" else col["green"]};font-style:italic">{d["tagline"]}</span></td></tr></table>\n')
    return pieces


# ---------------------------------------------------------------- main
def main():
    os.makedirs(PRINT, exist_ok=True)
    manifest = []
    summary = []
    for d in DIRECTIONS:
        base = os.path.join(OUT, d['id'])
        for sub in ('logo', 'sablony', 'tiskoviny', 'nahledy'):
            os.makedirs(os.path.join(base, sub), exist_ok=True)
        logos = {
            'horizontalni': lockup_h(d, 'color'),
            'horizontalni-bila': lockup_h(d, 'onDark' if d['id'] != 'c-letokruhy' else 'white'),
            'horizontalni-cerna': lockup_h(d, 'black'),
            'nad-sebou': lockup_s(d, 'color'),
            'nad-sebou-bila': lockup_s(d, 'onDark' if d['id'] != 'c-letokruhy' else 'white'),
            'symbol': svg(100, 100, symbol(d, 'color'), 'Legacy Enterprises – symbol'),
            'symbol-bily': svg(100, 100, symbol(d, 'onDark'), 'Legacy Enterprises – symbol'),
            'symbol-cerny': svg(100, 100, symbol(d, 'black'), 'Legacy Enterprises – symbol'),
            'favicon': favicon(d),
            'motiv': motif(d),
        }
        # wordmark na tmavém: bílý text
        if d['id'] != 'c-letokruhy':
            for k in ('horizontalni-bila', 'nad-sebou-bila'):
                logos[k] = re.sub(r'fill="(#0F2A44|#111614)"', 'fill="#FFFFFF"', logos[k])
        for k, v in logos.items():
            with open(os.path.join(base, 'logo', k + '.svg'), 'w') as f:
                f.write(v)
        with open(os.path.join(base, 'tokens.css'), 'w') as f:
            f.write(tokens(d))
        with open(os.path.join(base, 'paleta.json'), 'w') as f:
            json.dump(palette_json(d), f, ensure_ascii=False, indent=2)
        pieces = print_pieces(d, logos)
        with open(os.path.join(base, 'sablony', 'podpis-emailu.html'), 'w') as f:
            f.write(pieces.pop('_podpis'))
        for k, html in pieces.items():
            src = os.path.join(PRINT, f'{d["id"]}-{k}.html')
            with open(src, 'w') as f:
                f.write(html)
            manifest.append({'dir': d['id'], 'piece': k, 'src': src})
        summary.append({k: d[k] for k in ('id', 'letter', 'name', 'kind', 'tagline', 'idea', 'assets', 'voice', 'headline')}
                       | {'colors': palette_json(d), 'fonts': {'display': d['fonts']['display'][0], 'text': d['fonts']['text'][0]}})
        print('✓', d['id'])
    with open(os.path.join(PRINT, 'manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=1)
    with open(os.path.join(OUT, 'smery.json'), 'w') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
