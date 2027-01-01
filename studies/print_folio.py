"""Rebuild both bilingual A3 folios with python -m studies.print_folio.

Verification only uses Python's standard library. Regeneration also needs
Playwright with Chromium and pypdf. Set CHROME_HEADLESS_SHELL to use a local
browser executable. No network or third-party assets are loaded.
"""
from base64 import b64encode
from hashlib import sha256
from html import escape
from io import BytesIO
import os
from pathlib import Path
from xml.etree import ElementTree

from . import build, detail_sheet, sheets, terrain_sheet

ROOT = Path(__file__).resolve().parents[1]
HOUSES = {
    'kemper': ('02', 'Haus Kemper', 'Wuppertal-Ronsdorf   /   1961–67',
               ('Unter dem weiten Dach reicht der Garten bis ans Sofa.',
                'Beneath the deep eaves, the garden reaches the sofa.'),
               ('Planvariante und Fotografien von 1967.',
                'Design variant and photographs from 1967.')),
    'lovell': ('03', 'Lovell Health House', 'Los Angeles   /   1927–29',
               ('Vom Eingang führt der Weg durchs Haus hinab zum Wasser.',
                'From the entrance, the house steps down to the water.'),
               ('Nach Zeichnungen von 1928 und HABS CA-1936 von 1969.',
                'Based on the 1928 drawings and the 1969 HABS survey.')),
}
STYLE = """
@page{size:A3 landscape;margin:0}
body{margin:0;background:#f8f6ef;color:#223938;
     print-color-adjust:exact;-webkit-print-color-adjust:exact}
section{width:420mm;height:296.8mm;display:flex;align-items:center;
        justify-content:center;break-after:page}
section:last-child{break-after:auto}
svg{display:block;width:100%;height:auto}
"""


def _cover(name,en):
    code,title,location,verse,note = HOUSES[name]
    sentence = ('Gartenperspektive · KI-Illustration des Modells',
                'Garden view · AI illustration of the model')[en]
    chapters = ('6 Planblätter   /   3 Einbauten   /   Geländerelief',
                '6 drawings   /   3 interiors   /   Site relief')[en]
    label = ('Modell','Model')[en]
    image = b64encode((ROOT/name/'garten.webp').read_bytes()).decode('ascii')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800"
                  viewBox="0 0 1200 800">
<title>{title}</title>
<g fill="#223938" font-family="DejaVu Sans, sans-serif">
  <g fill="#a24525" font-size="16" font-weight="bold">
    <text x="42" y="39">OPEN BRICK ATLAS    /    RICHARD NEUTRA</text>
    <text x="1158" y="39" text-anchor="end">{code}   /   {label.upper()}   1:50</text>
  </g>
  <text x="42" y="105" font-family="DejaVu Serif, serif" font-size="50">{title}</text>
  <text x="1158" y="102" font-size="21" text-anchor="end">{location}</text>
  <image x="42" y="129" width="1116" height="508" href="data:image/webp;base64,{image}"/>
  <text x="42" y="673" font-size="21">{verse[en]}</text>
  <text x="1158" y="673" text-anchor="end" font-size="15" fill="#47645f">{sentence}</text>
  <path d="M42 702H1158" stroke="#b4c0b9"/>
  <text x="42" y="749" font-weight="bold" font-size="17">{chapters}</text>
  <text x="1158" y="749" text-anchor="end" font-size="16" fill="#47645f">{note[en]}</text>
</g></svg>"""


def _document(name,en):
    details, terrain = [], []
    parts = {'kemper': build.kemper, 'lovell': build.lovell}[name](details, terrain=terrain)
    if len(details) != 3:
        raise ValueError(f'Expected three separate fittings for {name}')
    pages = [_cover(name,en)]
    pages.extend(sheets.draw(parts,name,kind,en) for kind in range(6))
    pages.extend(detail_sheet.draw(item,name,i,en) for i,item in enumerate(details,1))
    pages.append(terrain_sheet.draw(name,parts,terrain,en))
    headings = [ElementTree.fromstring(s).find('{*}title').text for s in pages]
    title = HOUSES[name][1]+' · '+('Planmappe','Drawings')[en]
    html = (f'<!doctype html><html lang="{"en" if en else "de"}"><meta charset="utf-8">'
            f'<title>{escape(title)}</title><style>{STYLE}</style><body>'+
            ''.join(f'<section>{s}</section>' for s in pages)+'</body></html>')
    return title, headings, html


def fingerprint(name,en=False):
    """Fingerprint vector sources, cover including original image, layout and labels."""
    return sha256(_document(name,en)[2].encode('utf-8')).hexdigest()


def export(browser,name,en):
    from pypdf import PdfReader, PdfWriter

    title,headings,html = _document(name,en)
    tab = browser.new_page()
    try:
        tab.set_content(html)
        # Chromium prints a compressed JPEG directly. Preserve all pixels and
        # the aspect ratio of the original artwork, avoiding lossless RGB in PDF.
        tab.evaluate("""async () => {
          const image = document.querySelector('svg image')
          const original = new Image()
          original.src = image.getAttribute('href')
          await original.decode()
          const sheet = document.createElement('canvas')
          sheet.width = original.naturalWidth
          sheet.height = original.naturalHeight
          sheet.getContext('2d').drawImage(original, 0, 0)
          image.setAttribute('href', sheet.toDataURL('image/jpeg', 0.79))
          await image.decode()
          await document.fonts.ready
        }""")
        pdf = tab.pdf(print_background=True, prefer_css_page_size=True)
    finally:
        tab.close()
    reader = PdfReader(BytesIO(pdf))
    if len(reader.pages)!=11:
        raise ValueError(f'{name} has {len(reader.pages)} pages instead of eleven')
    writer = PdfWriter()
    for i,(page,label) in enumerate(zip(reader.pages,headings)):
        if abs(page.mediabox.width-1190.55)>1 or abs(page.mediabox.height-841.89)>1:
            raise ValueError(f'Unexpected page size for {label}')
        page_text = ' '.join(page.extract_text().split())
        if HOUSES[name][1] not in page_text:
            raise ValueError(f'Title text missing from {label}')
        if i==10 and 'G–01' not in page_text:
            raise ValueError(f'Terrain sheet missing from {name}')
        writer.add_page(page)
        writer.add_outline_item(label, i)
    digest = sha256(html.encode('utf-8')).hexdigest()
    writer.add_metadata({'/Title':title,'/Author':'Open Brick Atlas','/Subject':digest})
    buffer = BytesIO()
    writer.write(buffer)
    if digest.encode('ascii') not in buffer.getvalue():
        raise ValueError('Embedded digest is not readable as ASCII')
    target = ROOT/name/('plans.pdf' if en else 'plaene.pdf')
    target.write_bytes(buffer.getvalue())
    print(target.relative_to(ROOT),len(buffer.getvalue()),digest)


def main():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get('CHROME_HEADLESS_SHELL'))
        try:
            for name in HOUSES:
                for en in (False,True):
                    export(browser,name,en)
        finally:
            browser.close()


if __name__=='__main__':
    main()
