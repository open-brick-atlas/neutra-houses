"""Neutra studies. One plan unit = 40 cm. z is measured in 16 cm courses."""
import csv
import json
from pathlib import Path
from functools import lru_cache

if __package__:
    from . import validation, sheets
else:
    import validation, sheets

HERE = Path(__file__).resolve().parent
WHITE, STONE, SLATE, WOOD, GLASS, WATER, GREEN = 15, 28, 72, 70, 47, 3, 378
with (HERE/'catalog.csv').open(encoding='utf8') as stream:
    CATALOG = {(r['id'],int(r['color'])): r for r in csv.DictReader(stream)}


def region(*rectangles):
    """Union of half-open rectangles, (west, north, east, south)."""
    return {(i,j) for x,y,X,Y in rectangles for i in range(x,X) for j in range(y,Y)}


@lru_cache(None)
def options(color, height):
    shapes = []
    for pid,(w,d,h) in validation.DIMENSIONS.items():
        if h != height or (str(pid),color) not in CATALOG:
            continue
        if (pid in (87079,'3068b')) != (color == WATER):
            continue
        for a,b in [(w,d),(d,w)]:
            shapes.append((a*b, a, b, pid))
    return sorted(set(shapes),reverse=True)


class House:
    def __init__(self):
        self.parts = []

    def box(self,x,y,z,w,d,h,color=WHITE,roof=False):
        if min(w,d,h) <= 0:
            raise ValueError((x,y,z,w,d,h))
        while h:
            t = 3 if h>=3 and options(color,3) else 1

            def tile(a,b,u,v):
                if not u or not v:
                    return
                for _,i,j,pid in options(color,t):
                    if i<=u and j<=v:
                        self.parts.append([a,b,z,i,j,t,color,pid,int(roof)])
                        tile(a+i,b,u-i,j)
                        tile(a,b+j,u,v-j)
                        return
                if t==3 and color==STONE:
                    self.box(a,b,z,u,v,1,color)
                    self.box(a,b,z+1,u,v,1,color)
                    self.box(a,b,z+2,u,v,1,color)
                    return
                raise ValueError((a,b,z,u,v,t,color))
            tile(x,y,w,d)
            z += t
            h -= t

    def slab(self,mask,z,color=WHITE,roof=False,course=0):
        """Try opposite sweep directions and plate orientations over the same footprint."""
        below = {(i,j): k for k,(x,y,u,w,d,h,*_) in enumerate(self.parts) if u+h==z
                 for i in range(x,x+w) for j in range(y,y+d)}
        best = None
        for flip in range(8):
            dx,dy = (-1 if flip&1 else 1),(-1 if flip&2 else 1)
            key = (lambda p:(dx*p[0],dy*p[1])) if flip&4 else (lambda p:(dy*p[1],dx*p[0]))
            todo = mask.copy()
            pieces = []
            lost = joins = 0
            choices = sorted(options(color,1),key=lambda p:(-p[0],-p[1+(flip>>2)]))
            for a,b in sorted(mask,key=key):
                if (a,b) not in todo:
                    continue
                for _,w,d,pid in choices:
                    x,y = a if dx>0 else a-w+1,b if dy>0 else b-d+1
                    if (x,y) not in todo or (x+w-1,y+d-1) not in todo:
                        continue
                    cells = region((x,y,x+w,y+d))
                    if cells<=todo:
                        supports = {below[c] for c in cells if c in below}
                        lost += int(z>0 and not supports)
                        joins += max(0,len(supports)-1)
                        pieces.append([x,y,z,w,d,1,color,pid,int(roof)])
                        todo -= cells
                        break
            if todo:
                raise ValueError('Unfilled slab')
            score = (lost,len(pieces)*2-joins, (flip+course)%8)
            if best is None or score<best[0]:
                best = score,pieces
        self.parts.extend(best[1])

    def deck(self,mask,z,roof=False):
        self.slab(mask,z,WHITE,roof)
        self.slab(mask,z+1,WHITE,roof,3)

    def foundation(self,w,d):
        # Continuous three-layer display plinth with staggered grid.
        mask=region((0,0,w,d))
        self.slab(mask,0,SLATE)
        for x in range(-4,w,8):
            for y in range(-4,d,8):
                self.box(max(0,x),max(0,y),1,min(x+8,w)-max(x,0),
                         min(y+8,d)-max(y,0),1,GREEN)
        self.slab(mask,2,STONE)

    def window(self,x,y,z,length,h,vertical=False,sill=0,frame=SLATE,pitch=4):
        """Transparent brick bands. Opaque frame, optional solid sill and header."""
        def run(start,n,base,height,color):
            if height:
                self.box(x if vertical else x+start, y+start if vertical else y,
                         base,1 if vertical else n,n if vertical else 1,height,color)
        run(0,length,z,sill,WHITE)
        glass = (h-sill)//3*3
        run(0,length,z+sill+glass,h-sill-glass,WHITE)
        for i in range(0,length,pitch):
            run(i,1,z+sill,glass,frame)
            n=min(pitch,length-i)-1
            if n:
                run(i+1,n,z+sill,glass,GLASS)

    def finish(self):
        return sorted(self.parts,key=lambda p:p[2])


def lovell(details=None):
    """HABS CA-1936, sheets 3–8. NW grid origin is (16,4) on the plinth."""
    model = House()
    model.foundation(104,40)
    def b(x,y,z,*args,**kw):
        model.box(x+16,y+4,z+3,*args,**kw)
    def r(x,y,z,*args,**kw):
        model.window(x+16,y+4,z+3,*args,**kw)
    def deck(mask,z,roof=False):
        model.deck({(x+16,y+4) for x,y in mask},z+3,roof)

    # Belle Vue pool and rails, nursery porch, laundry and retaining walls.
    b(-12,17,0,28,10,1,WATER)
    b(-14,12,0,1,20,2)
    b(-13,31,0,25,1,2)
    for x in range(-13,4,4):
        b(x,12,0,1,1,14,SLATE)
    b(-14,12,14,18,1,1)
    for x in range(4,28,4):
        for y in (16,27 if x<16 else 28):
            b(x,y,0,1,1,22,SLATE)
    r(4,4,0,12,22)
    r(4,5,0,8,22,True)
    b(16,4,0,23,1,22)
    b(16,5,0,1,6,22)
    b(28,5,0,1,8,22)
    r(17,13,0,15,22,sill=10)
    b(32,13,0,1,14,22)
    b(32,30,0,1,1,15)
    b(32,27,15,1,4,7)
    # Pool stairs in the SE enclosure, simplified treads, landing behind glazing.
    for i in range(10):
        b(34+i,28,0,1,3,i+1,WOOD)
        b(43-i,24,0,1,3,11+i,WOOD)
    b(44,24,0,3,7,10,WOOD)
    b(33,24,0,1,3,22,WOOD)
    b(33,23,0,1,1,22,WHITE)
    b(33,13,0,7,1,22)
    b(40,0,0,24,1,22,STONE)
    b(40,1,0,1,13,22,STONE)
    b(63,1,0,1,19,22,STONE)
    b(48,20,0,36,1,22,STONE)
    b(47,20,0,1,12,22)
    b(33,31,0,14,1,22)
    b(27,26,0,4,2,22)
    # Terrace above the unexcavated east slope.
    b(83,21,0,1,10,22,STONE)
    for i in (56,68,76):
        b(i,22,0,1,9,22,STONE)
    # Stepped display terrain masks the supports under the south patio.
    for x in range(48,84,6):
        height=min(22,4+(x-48)//6*5)
        b(x,32,0,6,2,height,STONE)
        b(x,32,height,6,2,1,GREEN)
        b(x,31,0,6,1,22,STONE)
    b(82,20,24,2,4,18,STONE)
    b(82,24,24,1,4,9,STONE)
    b(51,1,0,1,19,22,STONE)
    b(40,15,0,1,5,22,STONE)
    b(13,0,0,1,1,22,SLATE)
    b(20,8,0,1,1,22,SLATE)
    b(36,5,0,1,1,22,SLATE)
    b(32,6,0,1,1,22,SLATE)
    b(62,6,0,1,1,22,STONE)
    b(31,8,0,1,1,22,SLATE)
    living = region((4,0,16,28),(16,4,40,28),(40,0,64,20),
                    (40,20,48,32),(24,28,40,32),(48,20,84,32))
    living -= region((33,24,40,27))
    deck(living,22)
    # Dining porch, kitchen and two guest rooms. Leave passage gaps.
    r(4,0,24,12,18,sill=6)
    r(4,1,24,27,18,True,6)
    r(5,27,24,19,18,sill=6)
    r(15,1,24,3,18,True,6)
    r(16,4,24,24,18,sill=6)
    b(16,5,24,1,6,18)
    b(16,14,24,1,2,18)
    b(20,13,24,16,1,18)
    b(20,14,24,1,2,18)
    b(22,12,24,12,1,5,WOOD)
    b(26,6,24,9,2,5,WOOD)
    r(40,0,24,24,18,sill=6)
    b(40,1,24,1,8,18)
    b(51,1,24,1,8,18)
    b(63,1,24,1,19,18)
    for x,w in [(41,5),(49,5),(57,6)]:
        b(x,9,24,w,1,18)
    b(40,13,24,19,1,18)
    r(48,19,24,12,18,sill=3)
    b(60,19,24,3,1,18)
    # Fireplace, bench and built-in shelving
    b(27,26,24,4,2,18)
    b(31,26,24,5,2,3,WOOD)
    b(21,14,24,15,1,5,WOOD)
    b(9,18,24,6,3,4,WOOD)
    r(24,28,24,3,18,True)
    b(24,31,24,8,1,10)
    r(24,31,34,8,8)
    # Two-storey stair glazing. Ceiling stops short of the void.
    r(32,31,24,16,37)
    r(47,20,24,11,37,True)
    for i in range(10):
        b(40,21+i,24,3,1,i+1,WOOD)
        b(44,30-i,24,3,1,11+i,WOOD)
    b(43,29,24,1,2,10,WOOD)
    b(43,20,24,4,1,20)
    b(39,19,24,1,1,18,SLATE)
    b(31,20,24,1,1,18,SLATE)
    b(12,13,24,1,1,18,SLATE)
    b(8,21,24,1,1,18,SLATE)
    b(38,5,24,1,1,18,SLATE)
    b(24,19,24,1,1,18,SLATE)
    # Approach and its east abutment.
    b(81,13,0,3,7,42,STONE)
    b(69,13,0,1,7,42,STONE)
    b(83,24,24,1,8,18)
    entry = region((0,0,42,16),(0,16,32,28),(12,28,32,32),(32,16,48,20),
                   (42,0,61,13),(42,13,84,20))
    deck(entry,42)
    # Sleeping porches and study. South sunbath projects four studs.
    r(0,0,44,42,17,sill=5)
    r(0,1,44,26,17,True,5)
    r(1,27,44,11,17,sill=5)
    r(12,28,44,3,17,True,5)
    r(12,31,44,20,17,sill=8)
    b(27,26,44,4,2,17)
    for x,y,d in [(8,2,11),(16,5,7),(23,1,11),(10,16,7),(19,16,7),(31,20,10)]:
        b(x,y,44,1,d,17)
    for x,y,w in [(8,15,6),(17,15,12),(12,23,4),(24,27,3),(32,12,9)]:
        b(x,y,44,w,1,17)
    r(41,1,44,12,17,True,5)
    b(42,12,44,6,1,17)
    b(47,13,44,1,3,17,WOOD)
    b(47,19,44,1,1,17,SLATE)
    b(32,19,44,12,1,5)
    b(61,13,44,23,1,4)
    b(48,19,44,36,1,5)
    b(60,0,44,1,13,4)
    for i in range(7):
        b(70+i,14,44,1,5,i+1,STONE)
    b(77,14,44,7,5,8,STONE)
    for x in (51,55,59):
        b(x,20,24,1,1,37,SLATE)
        b(x,31,24,1,1,37,SLATE)
    deck(region((0,0,48,32)),61,True)
    for y in (19,30):
        b(48,y,61,12,2,1,WHITE,True)
        b(48,19 if y==19 else 31,62,12,1,1,WHITE,True)
    for x in (51,55,59):
        b(x,20,62,1,8,1,WHITE,True)
        b(x,28,62,1,3,1,WHITE,True)
        b(x,20,63,1,4,1,WHITE,True)
        b(x,24,63,1,6,1,WHITE,True)
    for x,y,w,d in [(0,0,48,1),(0,31,48,1),(0,1,1,30),(47,1,1,30)]:
        b(x,y,63,w,d,4,WHITE,True)
    b(27,26,63,4,2,9,WHITE,True)
    b(13,8,63,12,2,3,WHITE,True)
    b(12,21,63,4,3,4,WHITE,True)
    if __package__:
        from .lovell_interior import furnish
    else:
        from lovell_interior import furnish
    assemblies = furnish(model)
    if details is not None:
        details.extend(assemblies)
    return model.finish()


def kemper(details=None):
    """Interpretation of Speicher fig. 2 and photographs, not a measured survey."""
    model = House()
    model.foundation(92,64)
    b,r = model.box,model.window
    # Forecourt garden and the sunken-looking water surfaces (tile height).
    for x,y,w,d in [(0,56,92,8),(86,0,6,56),(0,0,2,56),(2,0,48,4),
                    (2,36,14,20),(70,52,16,4),(18,4,10,6)]:
        model.slab(region((x,y,x+w,y+d)),3,GREEN)
    b(18,21,3,12,12,1,WATER)
    b(6,10,3,10,20,1,WATER)
    # West addition, originally the swimming hall.
    b(3,6,3,15,1,16,WOOD)
    r(3,7,3,26,16,True)
    r(4,33,3,14,16)
    r(17,7,3,26,16,True)
    b(4,8,3,12,1,3,WOOD)
    for x in (4,16):
        for y in (7,31):
            b(x,y,3,1,1,16,SLATE)
    model.deck(region((2,5,18,35)),19,True)
    # Kitchen, utility rooms and dining area, west side of forecourt.
    b(30,6,3,26,1,16,WOOD)
    r(30,7,3,18,16,True)
    b(30,25,3,1,9,16)
    r(55,7,3,20,16,True,4)
    b(55,27,3,1,7,16,SLATE)
    b(31,15,3,8,1,16)
    b(42,15,3,13,1,16)
    b(42,7,3,1,8,16)
    b(43,16,3,1,7,16)
    b(43,26,3,1,5,16)
    b(48,17,3,6,2,5,WOOD)
    b(48,21,3,2,6,5,WOOD)
    b(35,21,3,4,7,4,WOOD)
    # Exterior stair, ending on the narrow upper walkway.
    # 12 model steps and variable rises are an approximation.
    for i in range(12):
        b(18+i,16,3,1,4,((i+1)*3)//2,WOOD)
    for x in (27,29,33):
        b(x,10,3,1,1,16,SLATE)
    b(33,32,21,1,1,16,SLATE)
    b(35,30,3,1,1,16,SLATE)
    model.deck(region((30,6,56,34),(27,10,30,16)),19)
    # Upper window bands facing the court and the west gallery.
    r(36,10,21,20,16,sill=4)
    r(36,11,21,22,16,True,1)
    r(55,11,21,22,16,True,4)
    b(37,20,21,7,1,16)
    b(47,20,21,8,1,16)
    b(46,11,21,1,6,16)
    b(36,33,21,10,1,16,WOOD)
    b(55,33,21,1,1,16)
    b(31,22,21,1,10,4,WOOD)
    b(31,10,21,1,5,4,WOOD)
    b(56,29,3,3,5,36)
    model.deck(region((32,8,56,34)),37,True)
    # Living pavilion. Recess at SW corner and glazed return.
    r(18,34,3,12,17)
    r(18,35,3,8,17,True)
    r(18,43,3,8,17)
    r(26,43,3,6,17,True)
    r(26,49,3,20,17)
    b(30,34,3,2,8,17,STONE)
    b(32,34,3,6,1,17,WOOD)
    b(31,42,3,7,1,3,WOOD)
    b(40,40,3,2,6,3,WOOD)
    b(33,45,3,5,2,2,WOOD)
    b(45,34,3,1,6,17,WOOD)
    b(45,43,3,1,6,17,WOOD)
    b(22,51,3,1,1,17,SLATE)
    b(42,51,3,1,1,17,SLATE)
    model.deck(region((18,35,46,52),(19,34,46,35)),20,True)
    b(30,34,22,2,5,19,SLATE,True)
    b(30,34,41,2,5,1,WHITE,True)
    b(24,44,22,18,6,1,WATER,True)
    b(18,51,22,28,1,2,WOOD,True)
    b(18,35,22,1,16,2,WOOD,True)
    # Hall, screen and open carport under the upper transverse wing.
    b(46,34,3,6,1,18,SLATE)
    b(55,34,3,7,1,18,WOOD)
    b(61,35,3,1,5,18,WOOD)
    b(61,40,3,1,4,18,GLASS)
    b(61,44,3,1,6,18,WOOD)
    r(46,49,3,15,18)
    b(52,36,3,1,7,18)
    b(53,42,3,6,1,18)
    for i in range(9):
        b(47,36+i,3,2,1,2*(i+1),WOOD)
    for x in (62,73,83):
        for y in (34,49):
            b(x,y,3,1,1,18,SLATE)
    b(84,34,3,1,16,14,WOOD)
    b(84,50,3,2,1,14,WOOD)
    b(85,34,3,1,15,1,GREEN)
    # Leave an opening above the internal stair.
    b(46,37,3,1,1,18,SLATE)
    b(48,45,3,1,1,18,SLATE)
    floor = region((46,34,84,50))-region((47,36,49,45))
    model.deck(floor,21)
    b(46,34,23,38,1,16,SLATE)
    b(46,35,23,1,9,16)
    b(46,46,23,1,3,16)
    r(46,49,23,28,16,sill=4,frame=WOOD)
    r(73,35,23,14,16,True,1,WOOD)
    b(60,37,23,1,12,16,WOOD)
    b(52,37,23,1,4,16)
    b(52,44,23,1,5,16)
    b(54,41,23,5,1,16)
    b(74,49,23,10,1,3,WOOD)
    b(83,35,23,1,14,3,WOOD)
    b(83,35,26,1,5,13,WOOD)
    b(82,48,23,1,1,16,SLATE)
    b(75,48,23,7,1,2,GREEN)
    model.deck(region((46,34,84,52)),39,True)
    if __package__:
        from .kemper_interior import furnish
    else:
        from kemper_interior import furnish
    assemblies = furnish(model)
    if details is not None:
        details.extend(assemblies)
    return model.finish()


def render():
    models = [kemper(), lovell()]
    pages = [[[sheets.draw(parts, name, kind, en) for kind in range(6)]
              for parts,name in zip(models, ('kemper','lovell'))] for en in (False,True)]
    plans = (HERE/'plans.js').read_text(encoding='utf8')
    page = (HERE/'template.htm').read_text(encoding='utf8')
    return (page.replace('/*DATA*/',json.dumps(models,separators=(',',':')))
            .replace('/*RENDERER*/',(HERE/'renderer.js').read_text(encoding='utf8'))
            .replace('/*PLANS*/',plans.replace('/*SHEETS*/',json.dumps(pages,ensure_ascii=False))))


if __name__ == '__main__':
    (HERE/'index.html').write_bytes(render().encode())
