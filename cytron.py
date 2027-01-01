"""Cytron House, 1961. Coordinates on sheet 47: +x north, +y east, z in plates.
Interior/facade positions are raster interpretations. See cytron.md for evidence.
"""
import json
from collections import Counter
from pathlib import Path
from itertools import product
from audit import check, lift_interface

WHITE, CHAR, STONE, SILVER, CREAM, CORK, WOOD, GLASS = 15, 0, 72, 71, 19, 28, 70, 47
GREEN, PINE, OLIVE, LEAF, WATER, BLUE = 2, 288, 330, 378, 3, 1
LEATHER, RED = 308, 320
# LDraw ID, long dimension along x unless square.
PLATES = {(1,1):'3024',(2,1):'3023',(3,1):'3623',(4,1):'3710',(6,1):'3666',
          (8,1):'3460',(10,1):'4477',(12,1):'60479',(2,2):'3022',(3,2):'3021',
          (4,2):'3020',(6,2):'3795',(8,2):'3034',(10,2):'3832',(12,2):'2445',
          (14,2):'91988',(16,2):'4282',(4,4):'3031',(6,4):'3032',(8,4):'3035',
          (10,4):'3030',(12,4):'3029',(6,6):'3958',(8,6):'3036',(10,6):'3033',
          (12,6):'3028',(14,6):'3456',(16,6):'3027',(8,8):'41539',(16,8):'92438'}
BRICKS = {(1,1):'3005',(2,1):'3004',(3,1):'3622',(4,1):'3010',(6,1):'3009',
          (8,1):'3008',(10,1):'6111',(12,1):'6112',(2,2):'3003',(3,2):'3002',
          (4,2):'3001',(6,2):'2456',(8,2):'3007'}
TILES = {(1,1):'3070b',(2,1):'3069b',(3,1):'63864',(4,1):'2431',(6,1):'6636',
         (8,1):'4162',(2,2):'3068b',(4,2):'87079'}
SPECIAL = {'87552':(2,1,6,True),'59349':(6,1,15,True),'4215b':(4,1,9,True),'2454b':(2,1,15,True),
           '3941':(2,2,3,True),'4032a':(2,2,1,True),'14769':(2,2,1,False),
           '4073':(1,1,1,True),'98138':(1,1,1,False)}
CAT = {id:(w,d,h,top) for table,h,top in [(PLATES,1,True),(BRICKS,3,True),(TILES,1,False)]
       for (w,d),id in table.items()} | SPECIAL
FLOOR = 4
WINGS = [(0,0,12,37),(12,19,17,12),(29,19,14,15)]
CARPORT = (29,34,14,17)
def rect(x,y,w,d):
    return set(product(range(x,x+w),range(y,y+d)))
def region(boxes):
    return set().union(*(rect(*r) for r in boxes))
# Bilingual labels, in plan coordinates. Sheet lettering and screen tags use
# separate anchors to leave room for furniture, dimensions and adjacent labels.
ROOM_LABELS = json.loads(Path(__file__).with_name('rooms.json').read_text(encoding='utf-8'))
ROOMS = region(WINGS)
OUTLINE = ROOMS | rect(*CARPORT)
SITE = rect(-6,-8,56,72)
SOUTH = rect(0,-3,14,43)
ROOF = SOUTH | rect(14,16,30,18) | rect(28,34,16,18)
SKY = [(3,15),(3,22),(36,23)]
DECK = 21
LID = {'roof','lights','chimney'}
# Each pair of studs sits on a beam, full-height wall or the hearth.
PADS = [(0,5,1,2),(0,29,1,2),(12,22,2,1),(42,23,1,2),(29,43,1,2),(42,49,1,2)]

def inventory(parts):
    counts=Counter((p['id'],p['color']) for p in parts)
    return 'id,color,count\n'+''.join(f'{i},{c},{counts[i,c]}\n' for i,c in sorted(counts))

class Build:
    def __init__(self):
        self.parts=[]
        self.g='base'

    def part(self,id,c,x,y,z,vertical=False,flip=False):
        w,d,h,top=CAT[id]
        if vertical: w,d=d,w
        self.parts.append(dict(id=id,color=c,x=x,y=y,z=z,w=w,d=d,h=h,top=top,group=self.g,
                               rotation=int(vertical)+2*int(flip)))

    def fill(self,c,cells,z,table=PLATES,axis=0,reverse=False,limit=16):
        # Greedy exact cover. Sweep from different corners for successive courses.
        todo=cells.copy()
        variants=sorted(((a,b,i) for (w,d),i in table.items() if w<=limit
                         for a,b in ([(w,d),(d,w)] if w!=d else [(w,d)])),
                         key=lambda item:(item[0]*item[1],item[axis]),reverse=True)
        for x,y in sorted(todo,key=lambda p:(p[1-axis],p[axis]),reverse=reverse):
            if (x,y) not in todo: continue
            for w,d,id in variants:
                u,v=(x-w+1,y-d+1) if reverse else (x,y)
                if (u,v) not in todo or (u+w-1,v+d-1) not in todo: continue
                r=rect(u,v,w,d)
                if r<=todo:
                    self.part(id,c,u,v,z,w<d)
                    todo-=r
                    break
        if todo: raise ValueError(f'Uncovered {todo}')

    def box(self,c,x,y,w,d,z,h=1,**kw):
        for k in range(h//3):
            self.fill(c,rect(x,y,w,d),z+k*3,BRICKS,reverse=k%2==1,**kw)
        for k in range(h%3):
            self.fill(c,rect(x,y,w,d),z+h-h%3+k,reverse=bool(k),**kw)

    def smooth(self,c,x,y,w,d,z):
        self.fill(c,rect(x,y,w,d),z,TILES)

    def foundation(self,offset=(2,12)):
        self.g='base'
        # Horizontal bottom grid and a perpendicular, offset bond.
        for z in range(2):
            u,v=(8,16) if z else (16,8)
            for x in range(-6-z*offset[0],50,u):
                for y in range(-8-z*offset[1],64,v):
                    self.fill(CHAR,rect(x,y,u,v)&SITE,z,axis=z)
        self.fill(STONE,SITE,2,axis=0,reverse=True)

    def walls(self):
        self.g='walls'
        def wall(x,y,w,d,c=WHITE,z=4,h=15):
            self.box(c,x,y,w,d,z,h,limit=8)
        def panel(x,y,v=False,back=False):
            self.part('59349',GLASS,x,y,4,v,back)
        def band(x,y,n=1,back=False):
            wall(x,y,4*n,1,WOOD,h=6)
            # The 4215b face is at local +Z, the 59349 face at −Z.
            for i in range(n): self.part('4215b',GLASS,x+4*i,y,10,False,not back)
        # South wing. Glazed end walls, studio, two bathrooms, hall.
        panel(0,0); panel(6,0)
        wall(0,1,1,12)
        for y,n in [(13,7),(21,5)]:
            wall(0,y,1,n,h=12)
            self.fill(GLASS,rect(0,y,1,n),16,BRICKS,limit=2)
        wall(0,20,1,1)
        wall(0,26,1,8)
        self.part('2454b',GLASS,0,34,4,True)
        band(0,36,3,True)
        panel(11,1,True)
        wall(11,7,1,12)
        wall(11,21,1,10)
        self.part('4215b',GLASS,11,31,10,True,True)
        wall(11,31,1,4,WOOD,h=6)
        wall(11,35,1,1)
        # Partitions around two bathrooms. Door openings stay clear.
        for y in (13,20,26): wall(1,y,7,1)
        for y,n in [(14,2),(18,2),(21,2),(25,1)]: wall(7,y,1,n)
        for y in (10,22,25):
            wall(9,y,2,1,WOOD,h=12)
        wall(10,11,1,7,WOOD,h=12)
        # Step from hall to living room. West glass doors and dining windows.
        panel(12,19); panel(18,19); panel(24,19)
        band(30,19,3)
        wall(42,19,1,15)
        # East living room. The high sill continues to the door (photos 6, 11).
        # The 87552 front is at local +Z, facing east here. The seven
        # unit widths do not reproduce the historic mullions.
        wall(12,30,14,1,WOOD,h=8)
        for x in range(12,26,2):
            self.part('87552',GLASS,x,30,12)
        for x,w in [(12,4),(16,6),(22,4)]:
            self.part(PLATES[w,1],WHITE,x,30,18)
        self.part('2454b',GLASS,26,30,4,False,True)
        wall(28,30,1,1)
        # Cabinet, pantry and service door into the carport.
        wall(29,28,1,6)
        wall(30,27,6,1,WOOD)
        wall(32,28,1,5,WOOD)
        wall(36,27,2,1)
        wall(37,28,1,5)
        wall(30,33,8,1)
        self.part('2454b',GLASS,38,33,4,False,True)
        wall(40,33,2,1)
        # Screen toward the path. Open on the driveway and at the north side.
        wall(29,34,1,17)
        wall(42,49,1,1,STONE)
        wall(42,40,1,1,STONE)
        self.fireplace()

    def fireplace(self):
        """South wall of the living area. See kamin.md, Shulman 02 and 03."""
        self.g='hearth'
        # A continuous 2×8 plinth grips the inner half of both projecting tiles.
        self.part('3034',CHAR,12,21,4,True)
        self.part('3460',STONE,12,21,5,True)
        for y in (21,25):
            self.part('87079',STONE,13,y,5,True)

        # Recessed firebox. Stagger the short masonry joints. There is air in
        # front of the backing and below the projecting half of the white hood.
        for z,widths in [(6,(1,2)),(7,(3,)),(8,(2,1)),(9,(3,))]:
            y=21
            for w in widths:
                self.part(PLATES[w,1],STONE,12,y,z,w>1)
                y+=w
        self.part('3005',SILVER,12,24,6)
        self.part('3024',SILVER,12,24,9)
        for y in (25,27):
            self.part('3004',CREAM,12,y,6,True)
        self.part('2431',CORK,12,25,9,True)
        for z in (10,13,16):
            self.part('3001',WHITE,12,21,z,True)

    def bookcase(self):
        """One built-in, viewed from the west. See regal.md and Shulman 02–04."""
        self.g='shelf'
        # Sofa: recessed plinth, lighter seat support, three dark cushions.
        for x,w in [(19,4),(23,3)]:
            self.part(PLATES[w,2],WOOD,x,28,4)
        for x,w in [(19,3),(22,4)]:
            self.part(PLATES[w,2],CREAM,x,27,5)
            self.part(PLATES[w,1],WOOD,x,29,5)
        # Split the middle back. Avoid the rare 3622 in Dark Brown.
        for x,w in [(19,2),(21,2),(23,1),(24,2)]:
            self.part(BRICKS[w,1],LEATHER,x,29,6)
        for x in (19,24):
            self.part(TILES[2,2],LEATHER,x,27,6)
        for y in (27,28):
            self.part(TILES[3,1],LEATHER,21,y,6)

        # Return at the fireplace. The two lower boards meet the 5-stud bay.
        self.part('3023',WOOD,12,29,4)
        self.part('3004',WOOD,12,29,6)
        for z,x,widths in [(5,12,(4,3)),(7,14,(3,2)),(9,12,(8,6))]:
            for w in widths:
                self.part(PLATES[w,1],WOOD,x,29,z)
                x+=w
        # Plate colours stand for groups of books. Only the top row spans
        # the full 14 studs. Two light plates suggest the stacks in photo 03.
        for z,x,books in [
            (4,14,[(3,STONE),(2,PINE)]),
            (6,14,[(1,CREAM),(1,WHITE),(1,STONE),(1,RED),(1,LEAF)]),
            (8,14,[(1,PINE),(2,CREAM),(1,BLUE),(1,STONE)]),
            (10,12,[(1,STONE),(1,RED),(2,PINE),(1,CREAM),(2,STONE),
                    (2,CREAM),(1,LEAF),(1,RED),(1,BLUE),(1,PINE),(1,STONE)])]:
            for w,c in books:
                self.part(PLATES[w,1],c,x,29,z)
                x+=w
        self.part('6636',WOOD,12,29,11)
        self.part('4162',WOOD,18,29,11)

    def cabinet(self):
        """Two-sided dining room divider. See schrank.md and photos 04, 05, 07."""
        self.g='cabinet'
        self.part('3795',CHAR,35,20,4,True)
        # Three doors to the dining room. Three drawer courses to the kitchen.
        for y in (20,22,24):
            self.part('3004',CREAM,35,y,5,True)
        for z in (5,6,7):
            for y in (20,23):
                self.part('3623',CREAM,36,y,z,True)
        # Dark counter. Smooth exposed areas on both sides of the divider.
        self.part('3068b',CHAR,35,20,8)
        self.part('3022',CHAR,35,22,8)
        self.part('3069b',CHAR,35,24,8)
        self.part('3023',CHAR,35,25,8)
        for z in (9,10):
            self.part('3022',CREAM,35,22,z)
            self.part('3023',CREAM,35,25,z)
        # Span y=24. The serving hatch is clear through both rows.
        self.part('3020',CREAM,35,22,11,True)
        for z in (12,15):
            for y in (22,25):
                self.part('3005',CREAM,35,y,z)
            self.part('3004',CREAM,35,23,z,True)
            self.part('3004',WHITE,36,24,z,True)
        # The white slider is parked to the east. Studs represent crockery.
        for z in (12,14,16,17):
            for y in (22,23):
                self.part('4073',WHITE,36,y,z)
        for z in (13,15):
            self.part('3023',CREAM,36,22,z,True)
        self.part('87079',CREAM,35,22,18,True)

    def furnish(self):
        self.cabinet()
        self.bookcase()
        self.g='interior'
        def cabinet(x,y,w,d,c=WOOD,high=2,finish=CREAM):
            self.box(c,x,y,w,d,4,3*high)
            self.smooth(finish,x,y,w,d,4+high*3)
        # Bed runs across the plan, with two bedside tables and a headboard.
        cabinet(1,4,1,6,WOOD,1,WOOD)
        self.box(CORK,2,4,5,6,4,2)
        self.smooth(WHITE,2,4,1,6,6)
        self.smooth(LEAF,3,4,3,6,6)
        self.smooth(CREAM,6,4,1,6,6)
        for y in (2,10): cabinet(1,y,2,2,WOOD,1)
        cabinet(9,7,2,3,WOOD,2)
        for y in (14,21):
            cabinet(1,y,2,4,WHITE,1,GLASS)
            cabinet(4,y,3,2,WHITE,1,WHITE)
            self.part('3941',WHITE,4,y+2,4)
        cabinet(1,27,5,2,WOOD,2)
        cabinet(7,27,4,1,WOOD,3,WOOD)
        cabinet(1,30,2,4,WOOD,1,WOOD)
        cabinet(9,30,2,5,CORK,1,CREAM)
        # Low table. Dining chairs, kitchen and laundry.
        cabinet(20,23,5,2,WOOD,1,CREAM)
        self.box(WOOD,30,22,2,2,4,4); self.box(CORK,29,21,4,4,8)
        self.smooth(CREAM,29,21,4,4,9)
        for x,y in [(27,22),(33,22),(30,25),(30,20)]:
            cabinet(x,y,2,1,STONE,1,WOOD)
        cabinet(37,20,3,2,WOOD,2,WHITE)
        cabinet(40,20,2,7,WOOD,2)
        cabinet(40,27,2,6,WHITE,2,WHITE)
        cabinet(33,28,4,2,CORK,2)

        cabinet(30,28,2,2,WOOD,3)

    def ground(self):
        self.g='floor'
        # Smooth cork / carpet except under walls and furniture.
        studs=set()
        for p in self.parts:
            if p['z']==4: studs |= rect(p['x'],p['y'],p['w'],p['d'])
        # A long plate ties the back of the built-in to the east wall.
        tie=rect(14,29,12,2)
        if not tie<=studs:
            raise ValueError('Bodenanschluss am Ostfenster unterbrochen')
        self.part('2445',WOOD,14,29,3)
        self.fill(CORK,(ROOMS & studs)-tie,3)
        for cells,c in [(rect(0,0,12,13),CREAM),(rect(0,13,8,14),SILVER),(ROOMS,CORK)]:
            area=(ROOMS & cells)-studs
            if c==CORK:
                # The plinth now ends at the case. Leave a tiled floor beneath
                # the projecting edge of the hearth and beneath the seat.
                for x,y,w,d in [(14,21,1,4),(14,25,1,3),(14,28,5,1),(19,27,7,1)]:
                    strip=rect(x,y,w,d)
                    if not strip<=area:
                        raise ValueError('Boden der Kaminecke belegt')
                    self.fill(c,strip,3,TILES,limit=3 if w==5 else 4)
                    area-=strip
            self.fill(c,area,3,TILES,axis=1)
            studs |= area
        self.g='garden'
        path=region([(0,-6,17,6),(12,0,5,19),(17,11,10,8),(-2,33,2,7),
                     (0,37,12,4),(12,31,17,3),(26,34,3,13),(22,43,5,4),
                     (12,43,11,5),(12,56,11,8)])
        drive=rect(29,34,14,30)
        creek={(x,y) for x in range(-6,29) for y in range(48+(0,1,2,2,1,0,0,1,1,0,2,3)[(x+6)//3],56+(0,-1,-1,0,0,0,0,0,0,1,1,0)[(x+6)//3])}
        glints=region([(-5,50,4,1),(3,52,4,1),(9,50,3,1),(22,53,4,1),(6,54,4,1)]) & creek
        self.fill(323,glints,3,TILES)
        self.fill(WATER,creek-glints,3,TILES,axis=1)
        anchors=region([(x,y,2,1) for x in (13,19) for y in (46,57)])
        self.fill(SILVER,anchors,3)
        self.fill(SILVER,path-OUTLINE-creek-anchors,3,TILES,axis=1,reverse=True)
        self.fill(STONE,drive & studs,3)
        self.fill(STONE,drive-studs,3,TILES)
        lawn=SITE-ROOMS-drive-path-creek
        self.fill(LEAF,lawn,3,limit=8)
        self.g='bridge'
        for x in (13,19):
            self.box(WOOD,x,46,2,12,4)
        for y in range(46,58):
            self.smooth(70,13,y,8,1,5)

    def roof(self):
        self.g='beams'
        # Exposed rafters stay on the house. The cross beam ties the two
        # sides of the carport at the level of the posts.
        for x in (18,23,28,33,38):
            if x==38:
                self.box(WOOD,x,15,1,8,19)
                self.box(WOOD,x,23,1,12,19)
            else:
                self.box(WOOD,x,15,1,20 if x<=28 else 19,19)
        for x in (0,5,11):
            self.box(WOOD,x,-3,1,44,19)
        for x in (29,42):
            self.box(WOOD,x,33,1,4,19)
            self.box(WOOD,x,37,1,12,19)
        self.box(WOOD,29,49,14,2,19)
        points=region([(p['x'],p['y'],p['w'],p['d']) for p in self.parts if p['z']+p['h']==19 and p['top']])
        beams=region([(p['x'],p['y'],p['w'],p['d']) for p in self.parts if p['group']=='beams'])
        # Keep the existing five-stud bearing line over the four-stud hood.
        # The last 2×2 bears on one row and projects one stud to the east.
        self.part('3021',WHITE,12,21,19,True)
        self.part('3022',WHITE,12,24,19)
        points |= rect(12,25,2,1)
        self.fill(WHITE,points-beams-rect(12,21,2,5),19,axis=1)
        # Flush tiles at the separation plane, apart from six locating plates.
        pads=region(PADS)
        for x,y,w,d in PADS:
            self.part('3023',WHITE,x,y,20,w<d)
        self.fill(WOOD,beams-pads,20,TILES,axis=1,reverse=True)
        self.fill(WHITE,points-beams-pads,20,TILES)

        self.g='roof'
        lights=region([(x,y,2,2) for x,y in SKY])
        flue=rect(12,21,2,3)
        # Keep at least two bearing cells on every lower plate. Divide
        # the deck around the three openings, along the wings and the rafters.
        fields=[(0,-3,14,18),(0,15,3,2),(0,17,6,5),(0,22,3,2),
                (5,15,1,2),(5,22,1,2),(6,15,8,9),(0,24,14,16),
                (14,16,14,18),(28,16,8,36),(36,16,8,7),(38,23,6,2),
                (36,25,8,1),(36,26,8,6),(36,32,8,4),(36,36,8,16)]
        for field in fields:
            self.fill(WHITE,rect(*field),21,axis=1)
        # A pair of clear plates bridges each aperture, overlapping the
        # solid deck on both sides. No opaque curb in the optical path.
        windows=region([(x,y-1,2,4) for x,y in SKY])
        cross=rect(28,44,16,8)
        self.fill(WHITE,cross,22)
        self.fill(WHITE,ROOF-windows-cross,22,axis=1,reverse=True)
        self.fill(GLASS,windows,22,limit=2)
        self.fill(STONE,SOUTH-lights-flue,23,TILES)
        self.fill(SILVER,ROOF-SOUTH-lights,23,TILES)
        self.g='lights'
        for x,y in SKY:
            self.part('4032a',GLASS,x,y,23)
            self.part('14769',GLASS,x,y,24)
        self.g='chimney'
        self.box(WHITE,12,21,2,3,23,6)
        self.smooth(STONE,12,21,2,3,29)

    def planting(self):
        self.g='plants'
        def crown(x,y,z,c,compact=False):
            self.box(c,x-1,y-1,4,4,z)
            self.box(c,x-1 if compact else x-2,y,4 if compact else 6,2,z+1)
            for i in (-1,1 if compact else 2):
                self.part('4032a',OLIVE if i<0 else LEAF,x+i,y,z+2)
            self.box(GREEN,x,y-1,2,4,z+3)
            self.part('4032a',OLIVE,x,y,z+4)
        def tree(x,y,n,trim=False):
            for i in range(n): self.part('3941',WOOD,x,y,4+3*i)
            z=4+3*n
            self.box(WOOD,x-4,y,10,2,z)
            self.box(WOOD,x,y-4,2,10,z+1)
            for i,(dx,dy,num,c) in enumerate([(-4,0,2,GREEN),(4,0,1,PINE),
                                             (0,-4,1,PINE),(0,4,2,GREEN),(0,0,3,OLIVE)]):
                base=z+1+(i>=2)
                for k in range(num):
                    self.part('3941',WOOD if not k else c,x+dx,y+dy,base+k*3)
                crown(x+dx,y+dy,base+num*3,c,compact=trim and bool(dx))
        tree(20,40,8,trim=True)
        tree(37,2,4)
        for x,y,n in [(-4,7,3),(-4,14,2),(-4,28,3),(5,43,2),(24,38,3),
                      (21,6,2),(28,9,3),(44,12,2),(45,27,3),(45,36,2),
                      (7,57,3),(25,58,2),(2,46,1),(32,13,1),(17,36,1)]:
            for i in range(n): self.part('3941',PINE,x,y,4+i*3)
            self.box(GREEN,x-1,y,4,2,4+n*3)
            self.part('4032a',LEAF,x-1,y,5+n*3)
            self.part('4032a',OLIVE,x+1,y,5+n*3)
            self.part('4073',OLIVE,x,y,6+n*3)
        for x,y in [(-5,17),(-5,21),(44,4),(43,7),(35,11),(26,4),(27,1),(43,45),
                    (0,42),(22,40),(23,36),(1,60),(-4,57),(-5,45),(8,47),(24,48)]:
            self.box(PINE,x,y,4,2,4)
            self.part('3941',GREEN,x,y,5)
            self.part('4032a',LEAF,x+2,y,5)
            self.part('4032a',OLIVE,x,y,8)
        for x,y in [(0,44),(21,35),(10,44),(34,9),(45,22),(21,9),(46,43),
                    (2,57),(14,34),(25,60),(5,60),(30,5),(-3,4),(-3,24)]:
            self.part('4032a',GREEN,x,y,4)
            self.part('4073',OLIVE,x+1,y+1,5)
            self.part('98138',14,x,y,5)

def build():
    b=Build()
    b.foundation()
    b.walls()
    b.furnish()
    b.ground()
    b.roof()
    b.planting()
    return sorted(b.parts,key=lambda p:p['z'])

def ldraw(parts, name='cytron.ldr', steps=False, step_ends=None):
    rotations=['1 0 0 0 1 0 0 0 1','0 0 -1 0 1 0 1 0 0',
               '-1 0 0 0 1 0 0 0 -1','0 0 1 0 1 0 -1 0 0']
    lines=['0 Cytron House 1961 - 1:50 - study 01','0 Name: '+name,'0 Author: Open Brick Atlas']
    last=None
    for p in parts:
        if steps and last is not None and last!=p['z'] and (step_ends is None or last in step_ends):
            lines.append('0 STEP')
        last=p['z']
        x=10*(2*p['x']+p['w'])
        y=-8*(p['z']+p['h'])
        z=10*(2*p['y']+p['d'])
        lines.append(f"1 {p['color']} {x} {y} {z} {rotations[p['rotation']]} {p['id']}.dat")
    return '\n'.join(lines)+'\n'

def multipart(house, roof):
    # The roof submodel is built flat at z=0. LDraw's vertical axis points down.
    identity='1 0 0 0 1 0 0 0 1'
    blocks=['0 FILE cytron.mpd','0 Cytron House 1961 - 1:50','0 Name: cytron.mpd',
            '0 Author: Open Brick Atlas',f'1 16 0 0 0 {identity} haus.ldr','0 STEP',
            f'1 16 0 {-8*DECK} 0 {identity} dach.ldr']
    for name,parts in [('haus.ldr',house),('dach.ldr',roof)]:
        blocks.extend(['0 FILE '+name,ldraw(parts,name,steps=True).rstrip()])
    return '\n'.join(blocks+['0 NOFILE',''])


def modules(parts):
    house=[p for p in parts if p['group'] not in LID]
    roof=[p for p in parts if p['group'] in LID]
    interface=lift_interface(house,roof,DECK,region(PADS))
    flat=[{**p,'z':p['z']-DECK} for p in roof]
    core=[p for p in flat if p['z']<2]
    stats={key:check(items,inventory(items)) for key,items in
           [('house',house),('roof',flat),('core',core)]}
    if any(r['hanging'] for r in stats.values()):
        raise ValueError('Fehlender Unterkontakt innerhalb einer Baugruppe')
    stats['interface']={**interface,'pads':PADS}
    return house,flat,stats


def detail_parts(parts,group):
    """Translate a built-in to its own footprint, preserving build order."""
    items = [p for p in parts if p['group']==group]
    x0,y0 = (min(p[key] for p in items) for key in ('x','y'))
    return [dict(p,x=p['x']-x0,y=p['y']-y0,z=p['z']-FLOOR) for p in items]

def outputs():
    parts=build()
    csv=inventory(parts)
    report=check(parts,csv)
    house,flat,report['modules']=modules(parts)
    details={}
    for group,name in [('shelf','cytron-regal'),('hearth','cytron-kamin'),('cabinet','cytron-schrank')]:
        items=detail_parts(house,group)
        details[name+'.csv']=inventory(items)
        # Group drawer and shelf courses into meaningful assembly steps.
        ends=[0,3,4,6,7,10,13,14] if group=='cabinet' else None
        details[name+'.ldr']=ldraw(items,name+'.ldr',steps=True,step_ends=ends)
        report[group]=check(items,details[name+'.csv'])
        if ends:
            report[group]['step_ends']=[FLOOR+z for z in ends]
    if report['hanging']!=report['modules']['interface']['resting_only']:
        raise ValueError('Unerwartete Teile ohne unteren Noppenkontakt')
    for offset in [(0,0),(2,12)]:
        b=Build()
        b.foundation(offset)
        summary=check(b.parts,inventory(b.parts))
        report['bond' if offset!=(0,0) else 'aligned']=summary
    rooms = [dict(id=key, de=r['de'], en=r['en'], viewer=r['viewer'])
             for key,r in ROOM_LABELS.items()]
    return {'cytron.json': json.dumps(dict(scale=50,parts=parts,report=report,rooms=rooms),separators=(',',':'))+'\n',
            'cytron.csv':csv,'cytron.ldr':ldraw(parts),'cytron.mpd':multipart(house,flat),
            'cytron-haus.csv':inventory(house),'cytron-dach.csv':inventory(flat),
            **details}

if __name__=='__main__':
    files=outputs()
    for name,data in files.items(): Path(name).write_text(data,encoding='utf-8')
    print(json.loads(files['cytron.json'])['report'])
