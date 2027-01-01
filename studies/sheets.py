"""Orthographic study sheets derived from plate and brick extents.

Plan markers use stud coordinates. Elevation markers use the horizontal
stud coordinate and the height above the bottom of the plinth in plates.
"""
from collections import defaultdict
from html import escape

PAPER, INK, RUST = '#f8f6ef', '#223938', '#a24525'
MUTED, RULE = '#47645f', '#b4c0b9'
# Separate architectural colours from the LDraw export palette.
TINT = {15: '#fffefa', 28: '#d3c4ad', 72: '#354b50', 70: '#996849',
        47: '#9abdc5', 3: '#468c99', 378: '#bed0ba'}
CUT = {'kemper': 48, 'lovell': 61}
# Exclusive plan cut height, corresponding walking plane.
LEVELS = {'kemper': ((14, 3), (32, 20), (None, 35)),
          'lovell': ((16, 3), (38, 27), (58, 47))}
TITLES = {
    'kemper': ('Erdgeschoss|Ground floor', 'Obergeschoss|Upper floor', 'Dachaufsicht|Roof plan'),
    'lovell': ('Badeebene|Pool level', 'Wohnebene|Living level', 'Eingangsebene|Entry level')}
VIEWS = ('Südansicht|South elevation', 'Westansicht|West elevation',
         'Schnitt A–A|Section A–A')
MARKS = {
    'kemper': (
        ((11, 20, 'Schwimmhalle|Indoor pool'), (24, 27, 'Spiegelbecken|Reflecting pool'),
         (51, 12, 'Wirtschaftsräume|Utility rooms'), (52, 24, 'Küche|Kitchen'),
         (37, 24, 'Essplatz|Dining area'), (36, 39, 'Wohnraum|Living room'),
         (56, 38, 'Eingang|Entrance'), (68, 42, 'Carport|Carport')),
        ((24, 18, 'Außentreppe|Outdoor stair'), (33, 18, 'Galerie|Gallery'),
         (43, 26, 'Schlaftrakt|Bedroom wing'), (48, 40, 'Innentreppe|Indoor stair'),
         (66, 42, 'Schlafzimmer|Bedroom'), (78, 42, 'Loggia|Loggia')),
        ((10, 21, 'Hallendach|Pool roof'), (12, 47, 'Pergola|Pergola'), (42, 17, 'Nordflügel|North wing'),
         (36, 35, 'Schornstein|Chimney'), (33, 47, 'Dachbecken|Roof pool'),
         (64, 42, 'Querflügel|Cross wing')),
        ((10, 12, 'Schwimmhalle|Indoor pool'), (36, 35, 'Schornstein|Chimney'),
         (35, 12, 'Wohnraum|Living room'), (65, 29, 'Fensterband|Ribbon window'),
         (68, 12, 'Carport|Carport'), (78, 30, 'Loggia|Loggia')),
        ((15, 11, 'Schwimmhalle|Indoor pool'), (20, 31, 'Galerie|Gallery'),
         (35, 35, 'Schornstein|Chimney'), (40, 12, 'Wohnraum|Living room'),
         (49, 22, 'Dachkante|Roof edge')),
        ((11, 11, 'Wirtschaftsräume|Utility rooms'), (23, 12, 'Küche|Kitchen'),
         (25, 30, 'Schlaftrakt|Bedroom wing'), (41, 12, 'Innentreppe|Indoor stair'),
         (42, 31, 'Obergeschoss|Upper floor'))),
    'lovell': (
        ((17, 26, 'Schwimmbecken|Pool'), (26, 12, 'Veranda|Porch'),
         (39, 12, 'Wäscherei|Laundry'), (49, 23, 'Stützwand|Retaining wall'),
         (75, 12, 'Hangseite|Uphill side'), (55, 33, 'Treppe|Stair')),
        ((24, 11, 'Essveranda|Dining porch'), (44, 13, 'Küche|Kitchen'),
         (68, 9, 'Gästezimmer|Guest rooms'), (36, 26, 'Wohnraum|Living room'),
         (45, 31, 'Kamin|Fireplace'), (59, 29, 'Treppe|Stair'),
         (81, 30, 'Terrasse|Terrace')),
        ((28, 12, 'Schlafräume|Bedrooms'), (39, 24, 'Arbeitsraum|Study'),
         (32, 33, 'Sonnenterrasse|Sun deck'), (56, 20, 'Halle|Hall'),
         (59, 29, 'Treppenauge|Stair opening'), (78, 20, 'Zugang|Approach'),
         (91, 20, 'Straßentreppe|Street steps')),
        ((16, 5, 'Beckenrand|Pool edge'), (28, 35, 'Wohnebene|Living level'),
         (37, 56, 'Sonnenterrasse|Sun deck'), (45, 70, 'Schornstein|Chimney'),
         (55, 45, 'Treppenfenster|Stair window'), (71, 59, 'Pergola|Pergola')),
        ((16, 57, 'Schlafebene|Bedroom level'), (17, 36, 'Wohnebene|Living level'),
         (16, 17, 'Pergola|Pergola'), (26, 8, 'Belle Vue|Belle Vue')),
        ((9, 36, 'Gästezimmer|Guest room'), (18, 53, 'Eingang|Entry'),
         (29, 38, 'Haupttreppe|Main stair'), (35, 52, 'Treppenfenster|Stair window'),
         (26, 15, 'Sockelzone|Lower level'))),
}


def _project(parts, name, kind):
    """Orthographic visibility, retaining only the nearest face at each cell."""
    width, depth, height = (max(p[k]+p[k+3] for p in parts) for k in range(3))
    plan = kind < 3
    if plan:
        limit, level = LEVELS[name][kind]
        limit = limit or height
    start = CUT[name] if kind == 5 else 0
    cells = {}
    for x, y, z, w, d, h, color, *_ in parts:
        top = z+h
        if plan:
            if z >= limit:
                continue
            distance = -min(limit, top)
            a, b, i, j = x, y, w, d
        elif kind == 3:
            distance = -y-d
            a, b, i, j = x, height-top, w, h
        else:
            if x+w <= start:
                continue
            distance = max(x, start)
            a, b, i, j = y, height-top, d, h
        for u in range(a, a+i):
            for v in range(b, b+j):
                if (u, v) not in cells or cells[u, v][0] > distance:
                    cells[u, v] = distance, color
    painted = {}
    for pos, (distance, color) in cells.items():
        fill = TINT[color]
        if plan:
            high = -distance
            if high == limit and limit != height and color != 47:
                fill = INK
            elif high == 3:
                fill = '#ebe5d7'
            elif high < level-2 and limit < height:
                fill = '#d7e3e1' if color in (47, 3) else '#e4e6de'
            elif color == 15 and high > level and limit < height:
                fill = '#ccd2c8'
        elif kind == 5 and distance == start:
            fill = INK
        painted[pos] = fill, distance
    return painted, depth if kind >= 4 else width, depth if plan else height


def _faces(cells, width, height):
    """Run-length fill paths and merged edge strokes in lattice coordinates."""
    areas, edges = defaultdict(list), defaultdict(list)
    active = {}
    for y in range(height+1):
        fresh = {}
        x = 0
        while y < height and x < width:
            face = cells.get((x, y))
            if not face:
                x += 1
                continue
            fill = face[0]
            end = x+1
            while end < width and cells.get((end, y), (None,))[0] == fill:
                end += 1
            key = fill, x, end
            fresh[key] = active.pop(key, y)
            x = end
        for (fill, x, end), start in active.items():
            areas[fill].append(f'M{x} {start}H{end}V{y}H{x}Z')
        active = fresh
    for (x, y), face in cells.items():
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            neighbour = cells.get((x+dx, y+dy))
            if neighbour == face or (neighbour and dx+dy < 0):
                continue
            if dx:
                edges[bool(neighbour), 'V', x+int(dx>0)].append(y)
            else:
                edges[bool(neighbour), 'H', y+int(dy>0)].append(x)
    lines = defaultdict(list)
    for (inside, axis, fixed), spans in sorted(edges.items()):
        spans.sort()
        first = prev = spans[0]
        for s in spans[1:]+[spans[-1]+2]:
            if s > prev+1:
                xy = f'{fixed} {first}' if axis == 'V' else f'{first} {fixed}'
                lines[inside].append(f'M{xy}{axis}{prev+1}')
                first = s
            prev = s
    return areas, lines


def draw(parts, name, kind, en=False, *, north=False):
    """Return one self-contained SVG. Kinds 0–2 are plans, 3–5 elevations and cut."""
    if name not in MARKS or kind not in range(6):
        raise ValueError((name, kind))
    def tr(s):
        return s.split('|')[int(en)]

    def num(value):
        return f'{value:g}' if en else f'{value:g}'.replace('.', ',')

    title = 'Haus Kemper' if name == 'kemper' else 'Lovell Health House'
    subtitle = tr((TITLES[name]+VIEWS)[kind])
    code = ('02' if name == 'kemper' else '03') + f' / A–{kind+1:02}'
    marks = MARKS[name][kind]
    if north:
        if (name,kind)!=('kemper',3):
            raise ValueError('North study is for Kemper only')
        parts=[[92-x-w,64-y-d,z,w,d,h,*rest] for x,y,z,w,d,h,*rest in parts]
        subtitle=tr('Nordansicht|North elevation')
        code='02 / N'
        marks=((21,11,'Carport|Carport'),(26,31,'Schiefer|Slate'),
               (41,30,'Fensterband|Window band'),(56,12,'Wirtschaftstrakt|Service wing'),
               (82,12,'Schwimmhalle|Pool hall'))
    root = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800" '
            f'viewBox="0 0 1200 800" role="img"><title>{title} · {subtitle}</title>',
            f'<rect width="1200" height="800" fill="{PAPER}"/>',
            '<g font-family="DejaVu Sans, sans-serif">']
    put = root.append

    def text(x, y, value, size=18, color=INK, anchor='start', bold=False, rotate=False):
        rot = f' transform="rotate(-90 {x} {y})"' if rotate else ''
        weight = ' font-weight="bold"' if bold else ''
        put(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{color}"{rot}{weight}>{escape(value)}</text>')

    def line(path, color=RULE, width=1, dashed=False):
        dash = ' stroke-dasharray="6 5"' if dashed else ''
        put(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}"{dash}/>')

    def mark(x, y, index):
        put(f'<circle cx="{x}" cy="{y}" r="12" fill="{RUST}" stroke="{PAPER}" stroke-width="1.5"/>')
        text(x, y+5, str(index), 15, '#ffffff', 'middle', True)

    text(42, 42, 'OPEN BRICK ATLAS    /    RICHARD NEUTRA', 16, RUST, bold=True)
    text(42, 93, title, 36, bold=True)
    text(1158, 42, code, 17, RUST, 'end', True)
    text(1158, 91, subtitle, 29, anchor='end')
    line('M42 117H1158M42 695H1158M878 142V668')
    cells, width, height = _project(parts, name, kind)
    plan = kind < 3
    aspect = 1 if plan else .4
    scale = min(744/width, 452/(height*aspect))
    u, v = scale, scale*aspect
    x0 = round(469-width*u/2)
    y0 = round(389-height*v/2)
    x1, y1 = round(x0+width*u), round(y0+height*v)
    areas, strokes = _faces(cells, width, height)
    put(f'<g transform="translate({x0} {y0}) scale({u:.6f} {v:.6f})">')
    for fill, paths in sorted(areas.items()):
        put(f'<path fill="{fill}" d="{"".join(paths)}"/>')
    for inside in (True, False):
        weight = (.85 if inside else 1.65) / (scale*aspect**.5)
        line(''.join(strokes[inside]), MUTED if inside else INK, round(weight, 4))
    put('</g>')
    if plan:
        section = round(x0+CUT[name]*u)
        line(f'M{section} {y0-13}V{y1+12}', RUST, 1.25, True)
        for y in (y0-11, y1+11):
            line(f'M{section} {y}h19m-6 -4l6 4 -6 4', RUST, 1.7)
            text(section-7, y+5, 'A', 15, RUST, 'end', True)
    # Dimensions include the full model plinth, not an asserted building survey.
    y = y1+30
    x = x0-24
    line(f'M{x0} {y1+6}V{y+6}M{x1} {y1+6}V{y+6}M{x0} {y}H{x1}'
         f'M{x0-6} {y0}H{x-6}M{x0-6} {y1}H{x-6}M{x} {y0}V{y1}', MUTED)
    text(469, y+24, f'{width} '+tr('Noppen|studs')+f'  ·  {num(width*.4)} m', 17, MUTED, 'middle')
    unit = tr('Noppen|studs') if plan else tr('Platten|plates')
    text(x-12, 389, f'{height} {unit}  ·  {num(height*aspect*.4)} m', 17,
         MUTED, 'middle', rotate=True)
    if plan:
        line('M1131 201V153m-7 14 7-14 7 14', INK, 2)
        text(1131, 147, 'N', 16, INK, 'middle', True)
    text(908, 166, tr('LEGENDE|KEY'), 16, RUST, bold=True)
    direction = ('Modellnord oben|Model north up' if plan else
                 'Blick nach Modell-N|Facing model N' if kind == 3 else 'Blick nach Modell-O|Facing model E')
    text(908, 195, tr('Blick nach Modell-S|Facing model S' if north else direction), 17, MUTED)
    for i, (a, b, label) in enumerate(marks):
        mark(round(x0+a*u), round(y0+(b if plan else height-b)*v), i+1)
        mark(921, 238+i*41, i+1)
        text(944, 244+i*41, tr(label), 17)
    line('M908 566H1158')
    text(908, 599, tr('MODELL|MODEL')+'   1:50', 16, RUST, bold=True)
    text(908, 630, tr('Maße mit Sockel|Plinth included'), 17)
    text(908, 656, tr('Meter hochgerechnet|Metres at full scale'), 16, MUTED)
    # Scale bar always spans 10 full-scale metres, including in the elevations.
    for i in range(5):
        tone = INK if i%2 == 0 else PAPER
        put(f'<rect x="{42+i*5*u:.3f}" y="732" width="{5*u:.3f}" height="9" '
            f'fill="{tone}" stroke="{INK}"/>')
    text(42, 766, '0', 16)
    text(round(42+25*u), 766, '10 m', 16, anchor='end')
    a, b = (('Neutra-Gesellschaft  /  UCLA · 1967',
             'Planvariante und Fotos. Schwimmhalle geschätzt.|'
             'Design variant and photographs. Pool hall estimated.')
            if name == 'kemper' else
            ('UCLA · 1928  /  HABS CA-1936 · 1969',
             'Bauaufnahme im Noppenraster. Details vereinfacht.|'
             'Measured survey adapted to the stud grid. Details simplified.'))
    text(1158, 737, a, 17, anchor='end', bold=True)
    text(1158, 765, tr(b), 17, MUTED, 'end')
    put('</g></svg>')
    return ''.join(root)
