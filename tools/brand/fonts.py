"""Statické řezy písem pro brand portfolio (z variabilních fontů Google Fonts, licence OFL).

Spuštění: python3 tools/brand/fonts.py  → brand/fonts/*.ttf
Zdroj: https://github.com/google/fonts (stáhne se do tools/brand/.cache).
"""
import os, urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(ROOT, 'tools', 'brand', '.cache')
OUT = os.path.join(ROOT, 'brand', 'fonts')
SRC = {
    'Lora': 'ofl/lora/Lora%5Bwght%5D.ttf',
    'Inter': 'ofl/inter/Inter%5Bopsz,wght%5D.ttf',
    'Schibsted Grotesk': 'ofl/schibstedgrotesk/SchibstedGrotesk%5Bwght%5D.ttf',
    'Fraunces': 'ofl/fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf',
}
# soubor, rodina, název řezu, osy
INSTANCES = [
    ('Lora-SemiBold', 'Lora', 'SemiBold', {'wght': 600}),
    ('Lora-Medium', 'Lora', 'Medium', {'wght': 500}),
    ('Lora-Regular', 'Lora', 'Regular', {'wght': 400}),
    ('Inter-Regular', 'Inter', 'Regular', {'wght': 400, 'opsz': 14}),
    ('Inter-Medium', 'Inter', 'Medium', {'wght': 500, 'opsz': 14}),
    ('Inter-SemiBold', 'Inter', 'SemiBold', {'wght': 600, 'opsz': 14}),
    ('SchibstedGrotesk-ExtraBold', 'Schibsted Grotesk', 'ExtraBold', {'wght': 800}),
    ('SchibstedGrotesk-Medium', 'Schibsted Grotesk', 'Medium', {'wght': 500}),
    ('SchibstedGrotesk-Regular', 'Schibsted Grotesk', 'Regular', {'wght': 400}),
    ('Fraunces-SemiBold', 'Fraunces', 'SemiBold', {'wght': 600, 'opsz': 144, 'SOFT': 50, 'WONK': 0}),
    ('Fraunces-Regular', 'Fraunces', 'Regular', {'wght': 400, 'opsz': 14, 'SOFT': 0, 'WONK': 0}),
]


def source(family):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, family.replace(' ', '') + '-VF.ttf')
    if not os.path.exists(path):
        urllib.request.urlretrieve('https://raw.githubusercontent.com/google/fonts/main/' + SRC[family], path)
    return path


def set_names(font, family, style):
    """Jednoduché názvy, aby se řez v Office/Keynote objevil jako „Rodina Řez“."""
    name = font['name']
    full = f'{family} {style}'
    ps = f"{family.replace(' ', '')}-{style}"
    ribbi = style in ('Regular', 'Bold', 'Italic', 'Bold Italic')
    for rec in list(name.names):
        if rec.nameID in (1, 2, 4, 6, 16, 17, 25):
            name.removeNames(nameID=rec.nameID)
    name.setName(family if ribbi else full, 1, 3, 1, 0x409)
    name.setName(style if ribbi else 'Regular', 2, 3, 1, 0x409)
    name.setName(full, 4, 3, 1, 0x409)
    name.setName(ps, 6, 3, 1, 0x409)
    if not ribbi:
        name.setName(family, 16, 3, 1, 0x409)
        name.setName(style, 17, 3, 1, 0x409)
    for t in ('STAT', 'fvar', 'avar'):
        if t in font:
            del font[t]


def main():
    os.makedirs(OUT, exist_ok=True)
    for fname, family, style, axes in INSTANCES:
        out = os.path.join(OUT, fname + '.ttf')
        if os.path.exists(out):
            continue
        vf = TTFont(source(family))
        inst = instancer.instantiateVariableFont(vf, axes)
        set_names(inst, family, style)
        inst.save(out)
        print('✓', out)


if __name__ == '__main__':
    main()
