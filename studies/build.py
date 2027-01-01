"""Generate two independent architectural studies. x east, y south, z up."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WHITE, STONE, SLATE, WOOD, GLASS, WATER, SAND, BLACK = 15, 71, 72, 70, 47, 42, 19, 0
# Width, length -> plate, brick
PARTS = {(1,1):(3024,3005), (1,2):(3023,3004), (1,3):(3623,3622),
         (1,4):(3710,3010), (1,6):(3666,3009), (1,8):(3460,3008),
         (2,2):(3022,3003), (2,3):(3021,3002), (2,4):(3020,3001),
         (2,6):(3795,2456), (2,8):(3034,3007), (4,8):(3035,None),
         (4,6):(3032,None), (4,4):(3031,None), (6,8):(3036,None),
         (6,6):(3958,None), (8,8):(41539,None)}


class House:
    def __init__(self):
        self.parts = []

    def box(self, x, y, z, w, d, h, color, roof=False):
        """Tile the cuboid with standard elements, rotating successive courses."""
        while h:
            t = 3 if h >= 3 else 1
            def tile(a, b, u, v):
                if not u or not v:
                    return
                _, i, j, part = max((i*j, i if z%2 else -i, j, p[t==3])
                    for (m,n),p in PARTS.items() for i,j in [(m,n),(n,m)]
                    if i<=u and j<=v and p[t==3])
                if not z%2:
                    i = -i
                self.parts.append([a,b,z,i,j,t,color,part,int(roof)])
                tile(a+i,b,u-i,j)
                tile(a,b+j,u,v-j)
            tile(x,y,w,d)
            z += t
            h -= t

    def ribbon(self,x,y,z,n,h=15,vertical=False,frame=SLATE):
        for i in range(n):
            for offset,span,color in [(0,1,frame),(1,3,GLASS)]:
                k = 4*i+offset
                if vertical:
                    self.box(x,y+k,z,1,span,h,color)
                else:
                    self.box(x+k,y,z,span,1,h,color)


def kemper():
    model = House()
    b, r = model.box, model.ribbon
    # Forecourt and terrace
    b(40,0,0,20,20,1,STONE)
    b(0,20,0,60,36,1,SAND)
    b(60,0,0,16,36,1,SAND)
    b(26,49,1,22,6,1,WATER)
    # East wing with open carport under bedrooms
    for x in (60,75):
        for y in (0,11):
            b(x,y,1,1,1,18,SLATE)
    b(60,12,1,16,1,18,WOOD)
    b(75,13,1,1,23,18,SLATE)
    b(60,13,1,1,6,18,WOOD)
    b(60,19,1,1,1,18,BLACK)
    r(60,35,1,3,18)
    b(72,35,1,3,1,18,WOOD)
    b(60,0,19,16,36,2,WHITE)
    # Cross wing, courtyard side
    b(32,20,1,8,1,15,SLATE)
    r(40,20,1,4)
    b(56,20,1,4,1,15,WOOD)
    b(32,21,1,1,11,15,STONE)
    b(52,21,1,1,10,15,WOOD)
    b(32,20,16,28,12,2,WHITE)
    for x,y,z,w,d in [(32,20,18,28,12),(60,0,21,16,36)]:
        b(x,y,z,w,d,5,SLATE)
        r(x,y,z+5,w//4,9)
        r(x,y+d-1,z+5,w//4,9)
        b(x,y+1,z+5,1,d-2,9,WOOD)
        b(x+w-1,y+1,z+5,1,d-2,9,SLATE)
        b(x,y,z+14,w,d,2,SLATE)
        b(x,y,z+16,w,d,2,WHITE,True)
    # Garden lounge, projecting beams and shallow roof basin
    r(24,47,1,9,18)
    r(24,35,1,3,18,True)
    b(59,36,1,1,11,18,WOOD)
    b(24,32,1,8,1,18,STONE)
    b(44,32,1,2,9,18,STONE)
    for x in (24,56):
        b(x,51,1,1,1,18,SLATE)
        b(x,48,19,1,4,2,SLATE,True)
    b(22,32,19,38,16,2,WHITE,True)
    b(32,34,21,20,6,1,WATER,True)
    # Historical indoor pool west of the living area
    b(2,20,1,20,1,15,STONE)
    r(2,21,1,5,15,True)
    r(2,41,1,5)
    b(21,21,1,1,11,15,WOOD)
    b(6,23,1,12,16,1,WATER)
    b(0,18,16,22,26,2,WHITE,True)
    return model.parts


def lovell():
    model = House()
    b,r = model.box,model.ribbon
    b(0,0,0,80,32,1,STONE)
    b(1,17,1,32,12,1,WATER)
    # Pool deck and uphill retaining mass
    b(20,0,1,60,1,20,STONE)
    b(20,1,1,1,11,20,WHITE)
    b(21,11,1,59,1,20,STONE)
    b(79,1,1,1,10,20,STONE)
    for x in range(20,80,8):
        for y in (14,30):
            b(x,y,1,1,1,20,SLATE)
    b(20,0,21,60,32,2,WHITE)
    for z in (23,43):
        b(20,0,z,60,1,4,WHITE)
        r(20,0,z+4,15,14)
        for x in (20,79):
            if x==79 and z==43:
                b(x,1,z,1,12,4,WHITE)
                b(x,13,z,1,4,18,BLACK)
                b(x,17,z,1,14,4,WHITE)
                r(x,1,z+4,3,14,True)
                r(x,17,z+4,3,14,True)
                b(x,29,z+4,1,2,14,WHITE)
                continue
            b(x,1,z,1,30,4,WHITE)
            r(x,1,z+4,7,14,True)
            b(x,29,z+4,1,2,14,WHITE)
        b(20,31,z,44,1,4,WHITE)
        r(20,31,z+4,11,14)
        r(64,31,z,4,18)
        b(21,13,z,35,1,18,WHITE)
        b(40,1,z,1,12,18,WHITE)
        if z==43:
            b(44,14,z,1,17,18,WHITE)
            b(60,1,z,1,12,18,WHITE)
    # South living porch and projecting screened sleeping porch.
    # Locations from HABS, extents and suspension schematic.
    for z, width in [(21,12),(41,20)]:
        start = 48-width//2
        b(start,32,z,width,6,2,WHITE)
        b(start,37,z+2,width,1,6,WHITE)
        for x in (start,start+width-1):
            b(x,32,z+2,1,5,6,WHITE)
            b(x,37,z+8,1,1,12,SLATE)
    b(38,32,61,20,6,2,WHITE,True)
    # Open stairwell at SE, upper approach from east
    b(20,0,41,60,16,2,WHITE)
    b(20,16,41,44,16,2,WHITE)
    b(64,31,41,16,1,2,GLASS)
    for i in range(9):
        b(66+i,25,23,1,4,i+1,STONE)
    b(75,20,23,4,9,10,STONE)
    for i in range(10):
        b(74-i,20,23,1,4,11+i,STONE)
    b(64,16,23,2,4,20,STONE)
    b(80,8,41,19,12,2,WHITE)
    for x in (82,96):
        for y in (9,18):
            b(x,y,0,1,1,41,SLATE)
    b(20,0,61,60,32,2,WHITE,True)
    b(59,27,63,4,2,9,WHITE,True)
    return model.parts


def render():
    data = json.dumps([kemper(),lovell()],separators=(',',':'))
    return (HERE/'template.htm').read_text(encoding='utf8').replace('/*DATA*/', data)


if __name__ == '__main__':
    (HERE/'index.html').write_text(render(),encoding='utf8')
