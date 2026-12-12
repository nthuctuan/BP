"""Šablony dokumentů (DOCX, PPTX) pro tři návrhy brandingu Legacy Enterprises.

Spouštět po build.py a render.mjs (potřebuje PNG loga):  python3 tools/brand/office.py
Náhledy (PDF → PNG) se vytvoří přes LibreOffice, pokud je k dispozici.
"""
import json, os, shutil, subprocess, tempfile
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Emu
from pptx import Presentation
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Cm as PCm, Pt as PPt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRAND = os.path.join(ROOT, 'brand')

THEME = {
    'a-klenak': {'primary': '0F2A44', 'accent': 'B8893B', 'ground': 'F3EFE6', 'text': '0F2A44', 'muted': '5B6B7A',
                 'display': 'Lora SemiBold', 'body': 'Inter', 'display_bold': False},
    'b-stafeta': {'primary': '0D4D3B', 'accent': 'FF5A1F', 'ground': 'E3EFE9', 'text': '111614', 'muted': '4A5A53',
                  'display': 'Schibsted Grotesk ExtraBold', 'body': 'Schibsted Grotesk', 'display_bold': False},
    'c-letokruhy': {'primary': '6B1D33', 'accent': 'A8743F', 'ground': 'F1E9DC', 'text': '26211F', 'muted': '6A605B',
                    'display': 'Fraunces SemiBold', 'body': 'Inter', 'display_bold': False},
}


def hexrgb(h):
    return RGBColor.from_string(h)


def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_)
    tcPr.append(shd)


def cell_borders(table, color='FFFFFF', size=0):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single' if size else 'nil')
        el.set(qn('w:sz'), str(size))
        el.set(qn('w:color'), color)
        borders.append(el)
    tblPr.append(borders)


def set_font(style, name, size=None, color=None, bold=None):
    style.font.name = name
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(a), name)
    if size:
        style.font.size = Pt(size)
    if color:
        style.font.color.rgb = hexrgb(color)
    if bold is not None:
        style.font.bold = bold


def base_doc(t):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.2)
    sec.top_margin, sec.bottom_margin = Cm(3.6), Cm(2.4)
    sec.header_distance, sec.footer_distance = Cm(1.3), Cm(1.1)
    st = doc.styles
    set_font(st['Normal'], t['body'], 10, t['text'])
    st['Normal'].paragraph_format.space_after = Pt(6)
    st['Normal'].paragraph_format.line_spacing = 1.3
    for name, size, before in (('Title', 30, 0), ('Heading 1', 20, 18), ('Heading 2', 13.5, 12), ('Subtitle', 13, 0)):
        s = st[name]
        set_font(s, t['display'] if name != 'Subtitle' else t['body'], size, t['primary'] if name != 'Subtitle' else t['muted'],
                 t['display_bold'] if name != 'Subtitle' else False)
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(8)
        # odstranit modrou spodní linku a barvy z výchozího stylu Title
        pPr = s.element.find(qn('w:pPr'))
        if pPr is not None:
            for b in pPr.findall(qn('w:pBdr')):
                pPr.remove(b)
    st['Heading 2'].font.color.rgb = hexrgb(t['text'])
    return doc


def header_footer(doc, d, t, first_different=False):
    sec = doc.sections[0]
    hp = sec.header.paragraphs[0]
    hp.add_run().add_picture(os.path.join(BRAND, d, 'logo', 'horizontalni.png'), height=Cm(1.15))
    fp = sec.footer.paragraphs[0]
    r = fp.add_run('Legacy Enterprises s.r.o.  ·  IČO [doplnit]  ·  contact@legacyenterprises.cz  ·  legacyenterprises.cz')
    r.font.size = Pt(7.5)
    r.font.color.rgb = hexrgb(t['muted'])
    # čára nad patičkou v barvě akcentu
    pPr = fp._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    top = OxmlElement('w:top')
    for k, v in (('w:val', 'single'), ('w:sz', '6'), ('w:space', '6'), ('w:color', t['accent'])):
        top.set(qn(k), v)
    bdr.append(top)
    pPr.append(bdr)


def letter(d, t, out):
    doc = base_doc(t)
    header_footer(doc, d, t)
    for line in ('Praha [datum]', '', '[Oslovení – např. Vážený pan]', '[Jméno a příjmení]', '[Firma]', '[Adresa]'):
        p = doc.add_paragraph(line)
        p.paragraph_format.space_after = Pt(0)
    doc.add_paragraph()
    doc.add_paragraph('[Věc – krátce a konkrétně]', style='Heading 2')
    for txt in ('Vážený pane [příjmení],',
                'děkujeme za čas, který jste nám věnoval. Jak jsme se domluvili, posíláme stručné shrnutí a návrh dalšího postupu.',
                '[Text dopisu. Pište krátké odstavce, jednu myšlenku na odstavec. Čísla uvádějte se zdrojem.]',
                'S pozdravem'):
        doc.add_paragraph(txt)
    doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run('Thuc Tuan Nguyen')
    r.bold = True
    r.font.color.rgb = hexrgb(t['primary'])
    p.add_run('\nZakladatel a CEO, Legacy Enterprises')
    doc.save(out)


def report(d, t, out, info):
    doc = base_doc(t)
    header_footer(doc, d, t)
    # titulní strana: barevný blok přes tabulku
    tb = doc.add_table(rows=1, cols=1)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_borders(tb)
    c = tb.rows[0].cells[0]
    shade(c, t['primary'])
    c.width = Cm(16.6)
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(70)
    r = p.add_run('ZPRÁVA PRO MAJITELE')
    r.font.size = Pt(9)
    r.font.color.rgb = hexrgb(t['accent'] if d != 'a-klenak' else 'D9B66F')
    r.bold = True
    p2 = c.add_paragraph()
    r = p2.add_run('Připravenost firmy na prodej')
    r.font.name = t['display']
    r.font.size = Pt(30)
    r.font.bold = t['display_bold']
    r.font.color.rgb = hexrgb('FFFFFF')
    p3 = c.add_paragraph()
    r = p3.add_run('[Název firmy] · [měsíc a rok]')
    r.font.size = Pt(12)
    r.font.color.rgb = hexrgb('FFFFFF')
    p3.paragraph_format.space_after = Pt(70)
    doc.add_paragraph()
    q = doc.add_paragraph()
    r = q.add_run(info['tagline'])
    r.font.name = t['display']
    r.font.size = Pt(14)
    r.font.color.rgb = hexrgb(t['primary'])
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    doc.add_paragraph('Shrnutí', style='Heading 1')
    doc.add_paragraph('[Tři až pět vět: kde firma dnes je, co nejvíc ovlivňuje její hodnotu a co doporučujeme udělat jako první.]')
    # zvýrazněný box
    box = doc.add_table(rows=1, cols=1)
    cell_borders(box)
    bc = box.rows[0].cells[0]
    shade(bc, t['ground'])
    bp = bc.paragraphs[0]
    bp.paragraph_format.space_before = Pt(8)
    rr = bp.add_run('Klíčové zjištění  ')
    rr.bold = True
    rr.font.color.rgb = hexrgb(t['primary'])
    bp.add_run('[Jedna věta, kterou si má čtenář zapamatovat.]')
    bc.add_paragraph().paragraph_format.space_after = Pt(2)
    doc.add_paragraph()
    doc.add_paragraph('Hodnotící oblasti', style='Heading 2')
    rows = [('Oblast', 'Stav', 'Priorita'), ('Závislost na majiteli', '[popis]', 'Vysoká'),
            ('Finanční výkazy', '[popis]', 'Střední'), ('Smlouvy a zákazníci', '[popis]', 'Střední'), ('Procesy a tým', '[popis]', 'Nízká')]
    tbl = doc.add_table(rows=len(rows), cols=3)
    cell_borders(tbl, 'D9D4CC', 4)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.rows[i].cells[j]
            cell.text = ''
            run = cell.paragraphs[0].add_run(val)
            run.font.size = Pt(9.5)
            if i == 0:
                shade(cell, t['primary'])
                run.bold = True
                run.font.color.rgb = hexrgb('FFFFFF')
    doc.add_paragraph()
    doc.add_paragraph('Doporučený postup', style='Heading 2')
    for item in ('[Krok 1 – co, kdo, do kdy]', '[Krok 2]', '[Krok 3]'):
        doc.add_paragraph(item, style='List Number')
    doc.add_paragraph('Zdroje a metodika', style='Heading 2')
    doc.add_paragraph('[Odkud jsou čísla. Každé číslo v reportu má mít uvedený zdroj.]')
    doc.save(out)


# ---------------------------------------------------------------- PPTX
def prgb(h):
    return PRGB.from_string(h)


def add_text(slide, x, y, w, h, text, font, size, color, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=None):
    tb = slide.shapes.add_textbox(PCm(x), PCm(y), PCm(w), PCm(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    lines = text if isinstance(text, list) else [text]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.space_after = PPt(spacing)
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = PPt(size)
        r.font.bold = bold
        r.font.color.rgb = prgb(color)
    return tb


def rect(slide, x, y, w, h, color):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, PCm(x), PCm(y), PCm(w), PCm(h))
    s.fill.solid()
    s.fill.fore_color.rgb = prgb(color)
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def presentation(d, t, out, info):
    prs = Presentation()
    prs.slide_width, prs.slide_height = PCm(33.867), PCm(19.05)
    blank = prs.slide_layouts[6]
    logo, logo_w = (os.path.join(BRAND, d, 'logo', f) for f in ('horizontalni.png', 'horizontalni-bila.png'))
    sym_w = os.path.join(BRAND, d, 'logo', 'symbol-bily.png')
    sym = os.path.join(BRAND, d, 'logo', 'symbol.png')
    motif = os.path.join(BRAND, d, 'logo', 'motiv.png')
    db = t['display_bold']

    # 1 titulní
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, 33.867, 19.05, t['primary'])
    s.shapes.add_picture(sym_w if d != 'b-stafeta' else sym_w, PCm(22.5), PCm(4.0), height=PCm(11))
    add_text(s, 2.4, 2.2, 18, 1, info['tagline'], t['body'], 14, 'FFFFFF')
    add_text(s, 2.4, 5.2, 18, 7, '[Název prezentace na dva řádky]', t['display'], 40, 'FFFFFF', db)
    add_text(s, 2.4, 12.6, 18, 1, '[Jméno přednášejícího · datum]', t['body'], 14, 'FFFFFF')
    s.shapes.add_picture(logo_w, PCm(2.4), PCm(15.6), height=PCm(1.6))

    # 2 předěl kapitoly
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, 33.867, 19.05, t['ground'])
    rect(s, 2.4, 7.4, 1.6, 0.18, t['accent'])
    add_text(s, 2.4, 4.6, 10, 2.4, '01', t['display'], 54, t['accent'], db)
    add_text(s, 2.4, 8.2, 24, 4, '[Název kapitoly]', t['display'], 40, t['primary'], db)
    s.shapes.add_picture(logo, PCm(2.4), PCm(16.4), height=PCm(1.1))

    # 3 obsahový
    s = prs.slides.add_slide(blank)
    add_text(s, 2.4, 1.8, 29, 2.4, '[Titulek slidu – jedna myšlenka]', t['display'], 30, t['primary'], db)
    add_text(s, 2.4, 5.4, 17, 10, ['• [Bod 1 – krátce]', '• [Bod 2]', '• [Bod 3]', '• Max. 5 bodů, jeden řádek na bod'], t['body'], 18, t['text'], spacing=10)
    rect(s, 21.4, 5.4, 10, 10.6, t['ground'])
    add_text(s, 22.4, 6.4, 8, 8.6, ['[Místo pro graf,', 'fotku nebo citát]'], t['body'], 14, t['muted'])
    s.shapes.add_picture(sym, PCm(31.2), PCm(17.2), height=PCm(1.0))
    add_text(s, 2.4, 17.4, 20, 0.8, 'Legacy Enterprises', t['body'], 9, t['muted'])

    # 4 klíčové číslo
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, 33.867, 19.05, 'FFFFFF')
    add_text(s, 2.4, 3.4, 29, 6, '[číslo]', t['display'], 110, t['primary'], db)
    rect(s, 2.4, 10.4, 1.6, 0.18, t['accent'])
    add_text(s, 2.4, 11.2, 22, 3, '[Co číslo znamená – jedna věta.]', t['body'], 22, t['text'])
    add_text(s, 2.4, 14.6, 22, 1, 'Zdroj: [uveďte vždy]', t['body'], 11, t['muted'])
    s.shapes.add_picture(sym, PCm(31.2), PCm(17.2), height=PCm(1.0))

    # 5 závěr
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, 33.867, 19.05, t['primary'])
    add_text(s, 2.4, 5.0, 26, 4, 'Děkujeme.', t['display'], 54, 'FFFFFF', db)
    add_text(s, 2.4, 9.6, 26, 3, ['contact@legacyenterprises.cz', 'legacyenterprises.cz'], t['body'], 18, 'FFFFFF', spacing=6)
    s.shapes.add_picture(logo_w, PCm(2.4), PCm(15.6), height=PCm(1.6))
    prs.save(out)


def previews(paths, outdir):
    soffice = shutil.which('soffice')
    if not soffice:
        print('! LibreOffice chybí – náhledy šablon přeskočeny')
        return
    with tempfile.TemporaryDirectory() as tmp:
        for p in paths:
            subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', tmp, p], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            pdf = os.path.join(tmp, os.path.splitext(os.path.basename(p))[0] + '.pdf')
            stem = os.path.join(outdir, os.path.splitext(os.path.basename(p))[0])
            subprocess.run(['pdftoppm', '-png', '-r', '100', pdf, stem], check=True)


def main():
    info = {d['id']: d for d in json.load(open(os.path.join(BRAND, 'smery.json')))}
    for d, t in THEME.items():
        sab = os.path.join(BRAND, d, 'sablony')
        os.makedirs(sab, exist_ok=True)
        files = [os.path.join(sab, f) for f in ('dopis.docx', 'report.docx', 'prezentace.pptx')]
        letter(d, t, files[0])
        report(d, t, files[1], info[d])
        presentation(d, t, files[2], info[d])
        prev = os.path.join(BRAND, d, 'nahledy', 'sablony')
        shutil.rmtree(prev, ignore_errors=True)
        os.makedirs(prev)
        previews(files, prev)
        print('✓ šablony', d)


if __name__ == '__main__':
    main()
