"""West- und Ostansicht aus der Modellgeometrie, A3 bei 1:100.

Die Vorderkante wird auf jedem Strahl entlang der Y-Achse bestimmt. Die
Glasscheibe bildet den Abschluss des Strahls. Gleiche Flächen verschmelzen,
die Teilungen der Glasfelder bleiben sichtbar. Die Pflanzen sind Staffage.
"""
from itertools import groupby
from math import cos, sin, tau

from cytron import FLOOR, GLASS, WOOD, STONE, SILVER

GROUPS = {'walls', 'beams', 'hearth', 'roof', 'chimney', 'lights'}


def sichtflaechen(parts, west):
    """Sichtbare Rechtecke (x0, x1, z0, z1, Material) mit offenen Obergrenzen."""
    front = {}
    for p in parts:
        if p['group'] not in GROUPS:
            continue
        depth = p['y'] if west else -p['y']-p['d']
        # Getrennte Glasfelder zeigen. Die übrigen Fugen entfallen.
        frame = p['x'] if p['color'] == GLASS else None
        face = (depth, p['group'], p['color'], frame)
        for z in range(p['z'], p['z']+p['h']):
            for x in range(p['x'], p['x']+p['w']):
                if (x,z) not in front or depth < front[x,z][0]:
                    front[x,z] = face
    spans = {}
    for z, row in groupby(sorted(front, key=lambda xz: xz[::-1]), lambda xz: xz[1]):
        start = prev = None
        for x,_ in row:
            face = front[x,z]
            if prev is None or x != prev+1 or face != current:
                if prev is not None:
                    spans.setdefault((start,prev+1,current),[]).append(z)
                start, current = x, face
            prev = x
        spans.setdefault((start,prev+1,current),[]).append(z)
    for (a,b,face), rows in spans.items():
        for _, seq in groupby(enumerate(rows), lambda iz: iz[1]-iz[0]):
            heights = [z for _, z in seq]
            yield a,b,heights[0],heights[-1]+1,face


def _cladding(s, left, top, w, h, face, west):
    """Schraffuren kennzeichnen das Material, nicht die Lage einzelner Steine."""
    depth, group, color, _ = face
    back = not west and depth == -34 and group == 'walls'
    c = 'dim' if back else 'ink'
    bottom = top+h
    if color == GLASS:
        s.rect(left,top,w,h,'shade',c,.34)
        if group == 'lights':
            s.line(left,top+h/2,left+w,top+h/2,.14,c)
            return
        s.rect(left+.62,top+.62,w-1.24,h-1.24,'bg',c,.17)
        s.rect(left+.8,top+.8,w-1.6,1.7,'shade','none',0)
        # Reflexstriche laufen von links unten nach rechts oben.
        for dx,k in ((0,.7),(.85,1),(2,.52)):
            x = left+.16*w+dx
            y = top+.64*h
            l = k*min(5,w*.38)
            s.line(x,y+l*.55,x+l,y-l,.14,'dim')
    elif color == WOOD and group == 'walls':
        s.rect(left,top,w,h,'shade',c,.26)
        for i in range(1,round(w/1.6)):
            x = left+i*w/round(w/1.6)
            s.line(x,top,x,bottom,.12,'dim')
        # Die Oberkante jeder Brüstung folgt der sichtbaren Holzfläche.
        room = {19:'Küche',-37:'Atelier',-31:'Wohnraum'}[depth]
        level = f'+{h/10:.2f}'.replace('.',',')
        x,y = left+w/2,top+h/2
        s.rect(x-17.5,y-2.85,35,5.7,'bg','none')
        s.rect(x-2,top+.2,4,h/2-.2,'bg','none')
        s.poly([(x,top),(x-1.6,top+2.25),(x+1.6,top+2.25)],'ink','none')
        s.text(x-15.2,y+1.06,room,3.05)
        s.text(x+15.2,y+1.06,level,3.05,'end',mono=True)
    elif group == 'beams' and color == WOOD:
        s.rect(left,top,w,h,'shade','ink',.35)
        if w <= 4:
            s.line(left+.4,top+.4,left+w-.4,bottom-.4,.16,'soft')
            s.line(left+.4,bottom-.4,left+w-.4,top+.4,.16,'soft')
        else:
            s.line(left,top+h*.70,left+w,top+h*.70,.14,'dim')
    elif group == 'roof':
        s.rect(left,top,w,h,'shade' if color in (STONE,SILVER) else 'bg','ink',.34)
    else:
        s.rect(left,top,w,h,'shade' if color == STONE or back else 'bg',c,.24 if back else .34)


def _tree(s,x,y,side):
    """Frei gezeichnete, zurückhaltende Staffage neben dem Dachrand."""
    def branch(a,b,c,d,w=.19):
        s.line(x+side*a,y-b,x+side*c,y-d,w,'dim')

    branch(-1.3,0,-.8,14,.32)
    branch(-.8,14,-3,25,.32)
    branch(.6,0,.4,14,.32)
    branch(.4,14,4.7,23,.32)
    for a,b,c,d in ((-3,25,-8,32),(-3,25,-2,36),(-2,36,-5,40),(-.8,14,-6,20),
                     (-6,20,-8,27),(-6,20,-12,24),(4.7,23,9,27),(4.7,23,3,33),
                     (3,33,7,37),(3,33,1,39),(9,27,12,33),(-2,36,0,44)):
        branch(a,b,c,d)
    for n,(a,b,rx,ry) in enumerate([(-9,27,6.6,6),(-6,36,8,7.2),
                                      (6,34,10,9),(0,42,8,6),(9,28,5,4)]):
        pts = []
        for j in range(37):
            t = j*tau/36
            k = 1+.08*sin(t*5+n)+.065*cos(t*13+n)
            pts.append((x+side*(a+rx*k*cos(t)),y-b+ry*k*sin(t)))
        for p,q in zip(pts,pts[1:]):
            s.line(*p,*q,.14,'dim')


def _view(s,parts,west,ground):
    # Blick nach Osten: Nord liegt links. Von Osten blickend liegt Nord rechts.
    def X(x):
        return 235-4*x if west else 59+4*x

    def Y(z):
        return ground-(z-FLOOR)*1.6

    num, title, direction = (('01','WESTANSICHT','GARTEN   /   NORDEN LINKS') if west
                            else ('02','OSTANSICHT','EINGANG   /   NORDEN RECHTS'))
    s.text(22,ground-73,num,3.8,c='soft',mono=True)
    s.text(33,ground-73,title,4,bold=True,space=.55)
    s.text(271,ground-73,direction,2.9,'end','soft',mono=True,space=.18)
    s.line(22,ground-69,271,ground-69,.14,'dim')

    _tree(s,254,ground,1 if west else -1)
    for a,b,lo,hi,face in sichtflaechen(parts,west):
        _cladding(s,min(X(a),X(b)),Y(hi),4*(b-a),1.6*(hi-lo),face,west)
    s.line(X(0),Y(24),X(44),Y(24),.56)
    s.line(X(0),Y(21),X(44),Y(21),.47)
    s.line(22,ground,271,ground,.52)
    for i in range(80):
        x = 22+3.1*i
        s.line(x,ground+2.6,x+2.3,ground+.3,.13,'dim')

    # Höhenkoten, bezogen auf die Oberkante des Fußbodens.
    for z,label in ((24,'+3,20'),(19,'+2,40'),(4,'±0,00')):
        y = Y(z)
        s.line(23,y,58,y,.16,'soft')
        s.poly([(44,y-2.2),(47.6,y-2.2),(45.8,y)],'soft','none',0)
        s.text(24,y-1.3,label,3.1,mono=True)

    leaders = ([(33.5,20,90,'Balkenköpfe'), (13,30,166,'Schornstein'), (4,25,222,'Badoberlichter')]
               if west else [(4,25,75,'Badoberlichter'), (27,19,151,'Eingang'), (37,25,214,'Küchenoberlicht')])
    for x,z,dest,label in leaders:
        s.circle(X(x),Y(z),.58,'ink','none',0)
        s.line(X(x),Y(z),X(x),ground-46,.16,'soft')
        s.line(X(x),ground-46,dest,ground-51,.16,'soft')
        s.text(dest,ground-54,label,3.1,'middle','soft')

    # Maßkette von Außenkante zu Außenkante, ohne die Dachüberstände.
    points = [0,12,30,43] if west else [0,12,29,43]
    for i,j in enumerate(points):
        x = X(j)
        s.line(x,ground+4,x,ground+(27 if i in (0,3) else 15),.14,'dim')
    for offset, ends in [(12,points),(24,[0,43])]:
        y = ground+offset
        s.line(X(0),y,X(43),y,.18,'soft')
        for p in ends:
            x = X(p)
            s.line(x-1.2,y+1.2,x+1.2,y-1.2,.39)
        for a,b in zip(ends,ends[1:]):
            value = f'{(b-a)*.4:.2f}'.replace('.',',')
            s.text((X(a)+X(b))/2,y-1.6,value,3.1,'middle',mono=True)


def ansichten(s,parts):
    """A–03. Maße in Metern, einmal aus Westen, einmal aus Osten."""
    _view(s,parts,True,101)
    _view(s,parts,False,222)
