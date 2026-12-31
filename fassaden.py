"""Vergleich normierter Fensterhöhen mit der Modellgeometrie.

python3 fassaden.py schreibt drei SVGs für die Website. Die Beobachtungen
bleiben als Messpunkte ohne Bilddateien in fotopunkte.json erhalten.
"""
from itertools import product
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def fraction(rows):
    top, sill, base = rows
    if not top < sill < base:
        raise ValueError("Reihenfolge der Bildpunkte prüfen")
    return (base - sill) / (base - top)


def sensitivity(photo):
    """Extrema bei unabhängiger Verschiebung aller drei Bildzeilen."""
    d = photo['sensitivity_px']
    rows = photo['top_sill_base']
    values = [fraction([a + b for a, b in zip(rows, delta)])
              for delta in product((-d, d), repeat=3)]
    return min(values), max(values)


def normalize(xs):
    return [(x - xs[0]) / (xs[-1] - xs[0]) for x in xs]


def beam_comparison(photo, parts):
    pixels = [(l+r)/2 for l, r in photo['bright_runs_x']]
    # West view, north on the left. Compare beam ends at the same depth only.
    centres = sorted((p['x'] + p['w']/2 for p in parts
                      if p['group'] == 'beams' and p['y'] == 15 and p['z'] == 19),
                     reverse=True)
    return normalize(pixels), normalize(centres)


def window(parts, y, x0, x1):
    """Window above the sill, excluding door. Derive extent from actual panels."""
    panels = sorted((p for p in parts if p['group'] == 'walls' and p['color'] == 47
                     and p['y'] == y and x0 <= p['x'] < x1), key=lambda p:p['x'])
    bounds = [x0]
    for p in panels:
        if p['x'] != bounds[-1] or p['z'] != panels[0]['z'] or p['h'] != panels[0]['h']:
            raise ValueError("Unterbrechung im Fensterband")
        bounds.append(p['x'] + p['w'])
    if bounds[-1] != x1:
        raise ValueError("Fensterband unvollständig")
    return panels[0]['z'] - 4, panels[0]['h'], [x-x0 for x in bounds]


def diagram(key, data, parts):
    """Schematic of the eastern wall. All three views share a 14 × 15 frame."""
    ink, rust, paper, glass = '#17282d', '#a43b1d', '#f6f3e9', '#c4d6d4'
    photo = data['east']
    ratio = fraction(photo['top_sill_base'])
    low, high = sensitivity(photo)
    if key == 'foto':
        bays = data['east_bays']
        main = bays['main_x']
        narrow = [(x-a)/(b-a) for a,b,x in zip(main, main[1:], bays['secondary_x'])]
        # Normalise each of the three bays separately to suppress perspective.
        edges = [14*i/3 for i in range(4)]
        fine = [14*(i+q)/3 for i,q in enumerate(narrow)]
        wood, clear = 15*ratio, 15*(1-ratio)
        title, note = 'Fotostudie', 'Drei Achsfelder · schmal und breit'
    elif key == 'alt':
        edges, fine = [0,4,8,12], []
        wood, clear = 6, 9
        title, note = 'Erster Entwurf', 'Drei Paneele · Holzstreifen vor der Tür'
    else:
        wood, clear, edges = window(parts, 30, 12, 26)
        fine = []
        title, note = 'Heutiges Modell', 'Sieben Paneele · Fenster bis zur Tür'
    # x in studs and z in plates. Drawing scale 30 : 12.
    X = lambda x: 28 + 30*x
    Y = lambda z: 244 - 12*z
    W = 30*edges[-1]
    result = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 314" role="img">',
              f'<title>Cytron House · Ostfenster · {title}</title>',
              f'<desc>{note}. Brüstung bei {100*wood/15:.0f} Prozent. Gestrichelte Linie und Band zeigen die fotografische Schätzung und den Einfluss der Punktwahl.</desc>',
              '<defs><pattern id="grain" width="7" height="9" patternUnits="userSpaceOnUse">'
              '<rect width="7" height="9" fill="#dec3a4"/><path d="M1 0V9" stroke="#946c50" stroke-width=".75"/></pattern></defs>',
              f'<rect width="640" height="314" fill="{paper}"/>',
              f'<g stroke="{ink}" fill="none" stroke-width="1.8">']
    def label(x,y,t,size=18,color=ink,weight=400):
        result.append(f'<text x="{x}" y="{y}" fill="{color}" stroke="none" font-family="Helvetica,Arial,sans-serif" font-weight="{weight}" font-size="{size}">{t}</text>')
    def line(x1,y1,x2,y2,width=1,other=''):
        result.append(f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" stroke-width="{width}" {other}/>')
    label(26,35,title,23,ink,700)
    label(446,34,'OST  /  WOHNEN',18,ink,600)
    result.append(f'<rect x="28" y="64" width="420" height="180" fill="url(#grain)"/>')
    result.append(f'<rect x="28" y="64" width="{W}" height="{180-12*wood:.2f}" fill="{paper}"/>')
    result.append(f'<rect x="28" y="{Y(wood+clear):.2f}" width="{W}" height="{12*clear:.2f}" fill="{glass}"/>')
    for x in edges:
        line(X(x),Y(wood),X(x),Y(wood+clear),3)
    for x in fine:
        line(X(x),Y(wood),X(x),Y(wood+clear),1.6)
    for left,right in zip(edges,edges[1:]):
        x, y = X(left)+10, Y(wood)-18
        line(x,y,x+12,y-18,1,'stroke="#698b89"')
        line(x+6,y,x+13,y-10,1,'stroke="#698b89"')
    # The door is a positional reference, its width is the model assumption.
    result.append(f'<rect x="448" y="64" width="60" height="180" fill="{glass}"/>')
    line(458,149,458,164,3)
    line(16,244,518,244,3)
    line(16,64,518,64,3)
    for z in range(16):
        line(524,Y(z),536 if z%5==0 else 530,Y(z),1.2)
    result.append(f'<rect x="19" y="{Y(15*high):.2f}" width="420" height="{180*(high-low):.2f}" stroke="none" fill="{rust}" fill-opacity=".21"/>')
    line(19,Y(15*ratio),447,Y(15*ratio),2.6,f'stroke="{rust}" stroke-dasharray="9 5"')
    y = Y(wood)
    line(534,y,534,Y(0),2)
    for v in (y,Y(0)):
        line(529,v+5,539,v-5,2)
    label(545,y+6,('≈ ' if key=='foto' else '')+f'{100*wood/15:.0f} %',20,rust,700)
    if key!='foto':
        label(545,y+30,f'{wood*.16:.2f} m'.replace('.',','),17)
    label(26,285,note,19)
    label(461,285,'Tür',17)
    return '\n'.join(result + ['</g></svg>', ''])


if __name__ == '__main__':
    data, parts = read('fotopunkte.json'), read('cytron.json')['parts']
    for key in ('east','interior','west'):
        f = data[key]
        lower, upper = sensitivity(f)
        print(f"{key:10s} {fraction(f['top_sill_base']):.1%}   [{lower:.1%}, {upper:.1%}]")
    print("Balkenachsen (Foto, Modell)",beam_comparison(data['west'],parts))
    for key in ('foto','alt','neu'):
        (ROOT / f'ost-{key}.svg').write_text(diagram(key,data,parts),encoding='utf-8')
