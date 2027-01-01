"""Plan of the stepped site. Heights in plates above the top of the plinth."""
from html import escape
from . import sheets

# Ordered colours correspond to nonzero height bands, independent of brick colour.
BANDS = ('#d4dfcb','#b4c9ae','#8cae95','#68907b','#466e62','#2b514b')


def heights(terrain):
    grid={}
    for x,y,z,w,d,h,*_ in terrain:
        for i in range(x,x+w):
            for j in range(y,y+d):
                grid[i,j]=max(grid.get((i,j),0),z+h-3)
    return grid


def draw(name, parts, terrain, en=False):
    tr=lambda de,eng: eng if en else de
    def metres(n):
        number=f'{n*.16:.2f}'
        return (number if en else number.replace('.',','))+' m'
    title='Haus Kemper' if name=='kemper' else 'Lovell Health House'
    w,d=(max(p[k]+p[k+3] for p in parts) for k in (0,1))
    grid=heights(terrain)
    high=max(grid.values())
    step=(high+len(BANDS)-1)//len(BANDS)
    land={(i,j):(BANDS[(z-1)//step],z) for (i,j),z in grid.items()}
    surfaces,edges=sheets._faces(land,w,d)
    footprint={}
    water={}
    for x,y,z,a,b,h,c,_,roof in parts:
        if not roof and c!=3:
            continue
        if c==3 and roof:
            continue
        target=water if c==3 else footprint
        for i in range(x,x+a):
            for j in range(y,y+b):
                target[i,j]=('mask',0)
    _,outlines=sheets._faces(footprint,w,d)
    fill,_=sheets._faces(water,w,d)
    u=min(818/w,440/d)
    left=451-w*u/2
    top=350-d*u/2 if d>50 else 288-d*u/2
    base=704
    ink,muted,red=sheets.INK,sheets.MUTED,sheets.RUST
    content=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800" viewBox="0 0 1200 800">',
             f'<title>{title} · {tr("Geländerelief","Site relief")}</title>',
             f'<rect width="1200" height="800" fill="{sheets.PAPER}"/>',
             '<g font-family="DejaVu Sans, sans-serif">']
    put=content.append
    def text(x,y,value,size=17,colour=ink,weight=400,anchor='start'):
        put(f'<text x="{x:g}" y="{y:g}" fill="{colour}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')
    text(42,49,'G–01    /    '+tr('GELÄNDERELIEF','SITE RELIEF'),19,red,700)
    text(1158,49,title,23,ink,700,'end')
    put(f'<path d="M42 77H1158M42 732H1158" stroke="{ink}"/>')
    put(f'<g transform="translate({left:.2f} {top:.2f}) scale({u:.5f})">')
    put(f'<rect width="{w}" height="{d}" fill="#f3efe3" stroke="{muted}" stroke-width=".12"/>')
    for colour,paths in surfaces.items():
        put(f'<path d="{"".join(paths)}" fill="{colour}"/>')
    for inside,lines in edges.items():
        put(f'<path d="{"".join(lines)}" fill="none" stroke="#264942" stroke-opacity=".56" stroke-width="{.075 if inside else .14}"/>')
    put(f'<path d="{"".join(fill["mask"])}" fill="#85b9c9" stroke="#286982" stroke-width=".15"/>')
    put(f'<path d="{"".join(outlines[False])}" stroke="{red}" stroke-width=".23" stroke-dasharray=".8 .5" fill="none"/>')
    put('</g>')
    text(908,129,tr('Über dem Sockel','Above the base'),19,ink,700)
    for i,colour in enumerate(BANDS):
        lo,hi=i*step+1,min((i+1)*step,high)
        if lo>hi:
            break
        y=168+i*38
        put(f'<rect x="908" y="{y-15}" width="40" height="19" fill="{colour}"/>')
        text(964,y,metres(lo) if lo==hi else metres(lo)[:-2]+' – '+metres(hi))
    put(f'<path d="M908 410h40" stroke="{red}" stroke-dasharray="6 4" stroke-width="2"/>')
    text(964,416,tr('Dachumriss','Roof outline'))
    put('<rect x="908" y="441" width="40" height="19" fill="#85b9c9"/>')
    text(964,457,tr('Wasser am Boden','Ground-level pools'))
    text(908,509,tr('Maximalhöhe','Maximum rise'),17,muted)
    text(908,541,metres(high),27,ink,700)
    put(f'<path d="M927 639V583l-10 21 10-5 10 5-10-21" fill="{ink}" stroke="{ink}"/>')
    text(927,576,'N',15,ink,700,'middle')
    offset=36 if name=='kemper' else 25
    text(954,596,tr('Modellnord','Model north'),16,ink,700)
    text(954,622,tr(f'≈ {offset}° östl. Gitternord',f'≈ {offset}° E of grid north'),15,muted)
    for i in range(5):
        put(f'<rect x="{908+i*5*u:.3f}" y="676" width="{5*u:.3f}" height="8" fill="{ink if i%2==0 else sheets.PAPER}" stroke="{ink}"/>')
    text(908,707,'0',15)
    text(908+25*u,707,'10 m',15,ink,400,'end')
    # Maxima, not a cut through the building. A vertical plate is 0.4 stud.
    profile=[max((grid.get((x,y),0) for y in range(d))) for x in range(w)]
    path=''.join(f'V{base-z*.4*u:.2f}h{u:.4f}' for z in profile)
    put(f'<path d="M{left:.2f} {base}{path}V{base}Z" fill="#b4c9ae" stroke="{ink}" stroke-width="1.3"/>')
    text(left,base-.4*u*high-20,tr('Höchster Geländepunkt je Noppenspalte · West → Ost',
                                    'Maximum terrain height per stud column · West → East'),16,muted)
    text(42,769,tr('Modellrelief · ohne Höhenüberhöhung','Model terrain · true vertical scale'),17,ink,700)
    text(1158,769,tr('Noppe 0,40 m     /     Platte 0,16 m','Stud 0.40 m     /     Plate 0.16 m'),16,muted,400,'end')
    put('</g></svg>')
    return ''.join(content)
