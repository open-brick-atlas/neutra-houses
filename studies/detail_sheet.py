"""Interior folio drawn directly from the parts of a fitted assembly.

Each view uses the installed stud coordinates, rotated onto the principal
front and translated to the local lower corner. One plate equals 0.4 studs.
"""
from collections import Counter
from html import escape
from math import sqrt

if __package__:
    from .sheets import PAPER, INK, RUST, RULE, MUTED, TINT, _faces
    from .validation import TILES
else:
    from sheets import PAPER, INK, RUST, RULE, MUTED, TINT, _faces
    from validation import TILES

COLOURS = {
    15: ('Weiß', 'White'), 28: ('Dunkelbeige', 'Dark tan'),
    70: ('Rotbraun', 'Reddish brown'), 72: ('Dunkelgrau', 'Dark grey'),
    47: ('Transparent', 'Clear'), 3: ('Türkis', 'Turquoise'),
    378: ('Sandgrün', 'Sand green'),
}
DIRECTIONS = {
    'south': ('Südansicht', 'South elevation'), 'west': ('Westansicht', 'West elevation'),
    'north': ('Nordansicht', 'North elevation'), 'east': ('Ostansicht', 'East elevation'),
}


def _local(parts, front):
    """Turn the outward normal of the furniture to face the bottom of the plan."""
    def turn(p):
        x,y,z,w,d,h,c,pid,_ = p
        i,j,a,b = {'south': (x,y,w,d), 'north': (-x-w,-y-d,w,d),
                   'west': (y,-x-w,d,w), 'east': (-y-d,x,d,w)}[front]
        return i,j,z,a,b,h,c,pid

    boxes = list(map(turn, parts))
    lo = [min(p[i] for p in boxes) for i in range(3)]
    sizes = [max(p[i]+p[i+3] for p in boxes)-lo[i] for i in range(3)]
    return [(x-lo[0],y-lo[1],z-lo[2],*rest) for x,y,z,*rest in boxes], sizes


def _back_to_front(boxes):
    """Sort whole blocks, respecting every potentially occluding axis.

    From the positive x, y, z octant, a block wholly behind another on one
    axis can be painted first. Opposite separations imply disjoint images.
    """
    remaining = set(range(len(boxes)))
    before = []
    for p in boxes:
        lower = set()
        for j,q in enumerate(boxes):
            if (any(q[k]+q[k+3] <= p[k] for k in range(3)) and
                    all(p[k]+p[k+3] > q[k] for k in range(3))):
                lower.add(j)
        before.append(lower)
    while remaining:
        ready = [i for i in sorted(remaining) if not before[i] & remaining]
        if not ready:
            raise ValueError('Cyclic occlusion in detail view')
        for i in ready:
            yield boxes[i]
        remaining.difference_update(ready)


def _tone(hex_colour, multiplier):
    return '#' + ''.join(f'{min(255,round(int(hex_colour[i:i+2],16)*multiplier)):02x}'
                         for i in (1,3,5))


def _axon(boxes):
    """A 30° downwards orthographic view with one cap per uncovered stud."""
    c = sqrt(3)/2
    def point(x,y,z):
        return c*x-.5*y, .25*x+.5*c*y-.4*c*z

    corners = [point(x+i,y+j,z+k) for x,y,z,w,d,h,*_ in boxes
               for i in (0,w) for j in (0,d) for k in (0,h)]
    left, top = map(min, zip(*corners))
    right, bottom = map(max, zip(*corners))
    scale = min(685/(right-left), 398/(bottom-top+.22))
    ox,oy = 402-scale*(left+right)/2,390-scale*(top+bottom-.22)/2

    def place(x,y,z):
        u,v = point(x,y,z)
        return ox+scale*u, oy+scale*v

    def coords(*points):
        return ' '.join(f'{a:.2f},{b:.2f}' for a,b in points)

    def xy(x,y,z):
        return coords(place(x,y,z))

    covered = {(i,j,z) for x,y,z,w,d,*_ in boxes
               for i in range(x,x+w) for j in range(y,y+d)}
    out = [f'<g stroke="{INK}" stroke-width="1.15" stroke-linejoin="round">']
    for x,y,z,w,d,h,color,pid in _back_to_front(boxes):
        X,Y,Z = x+w,y+d,z+h
        a,b,e,f = xy(x,y,Z),xy(X,y,Z),xy(X,Y,Z),xy(x,Y,Z)
        u,v,w0 = xy(X,y,z),xy(X,Y,z),xy(x,Y,z)
        cap = TINT[color]
        out.append(f'<g data-part="{pid}">'
                   f'<path fill="{_tone(cap,.71)}" d="M{u} {v} {e} {b}Z"/>'
                   f'<path fill="{_tone(cap,.91)}" d="M{v} {w0} {f} {e}Z"/>'
                   f'<path fill="{cap}" d="M{a} {b} {e} {f}Z"/>')
        if pid not in TILES:
            rx,ry,rise = .3*scale,.15*scale,.22*c*scale
            for i in range(x,X):
                for j in range(y,Y):
                    if (i,j,Z) in covered:
                        continue
                    cx,cy=place(i+.5,j+.5,Z)
                    out.append(f'<path fill="{_tone(cap,.82)}" stroke-width=".85" '
                               f'd="M{cx-rx:.2f} {cy-rise:.2f}v{rise:.2f}'
                               f'a{rx:.2f} {ry:.2f} 0 0 0 {2*rx:.2f} 0v{-rise:.2f}Z"/>'
                               f'<ellipse cx="{cx:.2f}" cy="{cy-rise:.2f}" '
                               f'rx="{rx:.2f}" ry="{ry:.2f}" fill="{cap}" stroke-width=".85"/>')
        out.append('</g>')
    out.append('</g>')
    return ''.join(out)


def _projection(boxes, plan):
    """Retain the nearest brick in each cell, including seams between like colours."""
    cells = {}
    for idx,(x,y,z,w,d,h,color,_) in enumerate(boxes):
        row,rows,depth = (y,d,z+h) if plan else (-z-h,h,y+d)
        for i in range(x,x+w):
            for j in range(row,row+rows):
                if (i,j) not in cells or cells[i,j][1] < depth:
                    cells[i,j] = (TINT[color], depth, idx)
    return cells


def draw(detail, name, number, en=False):
    """Return one self-contained I–01, I–02 or I–03 sheet as an SVG string."""
    if name not in ('kemper','lovell') or number not in (1,2,3):
        raise ValueError((name,number))
    tr = lambda pair: pair[int(en)]
    label = tr(detail['title'])
    parts = [p for step in detail['steps'] for p in step]
    front = detail.get('front','south')
    boxes,(w,d,h) = _local(parts,front)
    house = 'Haus Kemper' if name=='kemper' else 'Lovell Health House'
    code = ('02' if name=='kemper' else '03')+f' / I–{number:02}'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800" '
           f'viewBox="0 0 1200 800" role="img"><title>{house} · {escape(label)}</title>',
           f'<rect width="1200" height="800" fill="{PAPER}"/>',
           '<g font-family="DejaVu Sans, sans-serif">']
    put=out.append

    def text(x,y,value,size=17,colour=INK,anchor='start',bold=False):
        weight=' font-weight="bold"' if bold else ''
        put(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{colour}"{weight}>{escape(str(value))}</text>')

    def line(path,colour=RULE):
        put(f'<path d="{path}" fill="none" stroke="{colour}"/>')

    text(42,42,'OPEN BRICK ATLAS    /    RICHARD NEUTRA',16,RUST,bold=True)
    text(42,93,house,36,bold=True)
    text(1158,42,code,17,RUST,'end',True)
    text(1158,91,label,min(29,round(960/max(1,len(label)))),anchor='end')
    line('M42 117H1158M42 695H1158M773 142V668M804 397H1158M42 614H740')
    text(42,158,tr(('AXONOMETRIE','AXONOMETRIC VIEW')),16,RUST,bold=True)
    text(740,158,f"{len(parts)} "+tr(('Teile','pieces'))+'   /   '+
         f"{len(detail['steps'])} "+tr(('Bauschritte','steps')),17,MUTED,'end')
    put(_axon(boxes))
    colors = Counter(p[6] for p in boxes)
    cols=min(len(colors),4)
    for i,(color,count) in enumerate(colors.most_common()):
        x=42+(i%cols)*(690//cols)
        y=(640 if len(colors)>4 else 651)+(i//cols)*29
        put(f'<rect x="{x}" y="{y-13}" width="16" height="16" fill="{TINT[color]}" stroke="{MUTED}"/>')
        text(x+24,y,f'{count} × '+tr(COLOURS[color]),14,MUTED)

    # Draw orthographic views at the same scale, with dimensions of the envelope.
    u = min(273/w,145/d,145/(.4*h))
    for plan,cy in [(True,261),(False,544)]:
        n, v = (d,u) if plan else (h,.4*u)
        X,Y = 981-w*u/2,cy-n*v/2
        tag=tr(('Draufsicht','Plan')) if plan else tr(DIRECTIONS[front])
        text(804,158 if plan else 439,tag.upper(),16,RUST,bold=True)
        cells=_projection(boxes,plan)
        views={(i,j if plan else j+h):face for (i,j),face in cells.items()}
        areas,lines=_faces(views,w,n)
        put(f'<g transform="translate({X:.3f} {Y:.3f}) scale({u:.4f} {v:.4f})">')
        for fill,paths in sorted(areas.items()):
            put(f'<path fill="{fill}" d="{"".join(paths)}"/>')
        for inner,weight in [(True,1),(False,1.65)]:
            put(f'<path stroke="{INK}" stroke-width="{weight}" vector-effect="non-scaling-stroke" '
                f'fill="none" d="{"".join(lines[inner])}"/>')
        put('</g>')
        x0,y0,x1,y1=map(round,(X,Y,X+w*u,Y+n*v))
        line(f'M{x0} {y1+5}v17m0 -6H{x1}m0 6v-17',MUTED)
        value=f'{w} × {n} '+tr(('Noppen','studs')) if plan else (
              f'{n} '+tr(('Platten hoch','plates high')))
        if not plan:
            line(f'M{x1+5} {y0}h16m-6 0V{y1}m6 0h-16',MUTED)
        text(981,y1+40,value,16,MUTED,'middle')
    mm=f'{h*3.2:g}' if en else f'{h*3.2:g}'.replace('.',',')
    text(42,733,f'{w*8} × {d*8} × {mm} mm',20,bold=True)
    text(42,765,tr(('Modell 1:50 · B × T × H ohne Noppen',
                    'Model 1:50 · W × D × H excluding studs')),16,MUTED)
    credit=detail['credit']
    text(1158,734,credit,min(17,round(1020/max(1,len(credit)))),anchor='end',bold=True)
    text(1158,765,tr(('Maße und Farben als Modellinterpretation.',
                      'Dimensions and colours interpreted for the model.')),16,MUTED,'end')
    put('</g></svg>')
    return ''.join(out)
