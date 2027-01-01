"""Eigenzeichnungen zum Cytron House. Blattmaße in Millimetern, Ursprung oben links.

python3 plaene.py         schreibt sieben A3-Blätter sowie regal.svg, kamin.svg und schrank.svg (Standardbibliothek)
python3 plaene.py --pdf   zusätzlich die druckbare Mappe (ReportLab 4.4.10)
"""
from math import sin, cos, pi
from pathlib import Path
from html import escape
from hashlib import sha256
import json
import sys
from ansichten import ansichten
from cytron import FLOOR, GLASS, WOOD, LEATHER, ROOM_LABELS
from regalblatt import innenansicht, modellansicht
import kaminblatt
import schrankblatt

ROOT=Path(__file__).parent
BLUE={'ink':'#fcfbeb','soft':'#cce2ed','dim':'#88aec8','bg':'#113e64','shade':'#2a587b','none':'none'}
DOSSIER='https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page='
INSTITUTE='https://neutra.org/project/mr-and-mrs-leo-cytron-house/'
GETTY='https://www.getty.edu/research/collections/component/10TYB6'
TITLES=['Grundriss','Dach und Garten','West und Ost','Schnitte A und B','Innenansicht · Bücherregal','Kamin und Schränke','Schrankwand']
NAMES=[f'cytron-a0{i}.svg' for i in range(1,len(TITLES)+1)]
PDF='Cytron-House-Plaene-A3.pdf'


def num(x):
    return f'{x:.3f}'.rstrip('0').rstrip('.')


class Sheet:
    def __init__(self,index,scale):
        self.index,self.scale,self.items,self.links=index,scale,[],[]
        self.title=TITLES[index-1]
        self.rooms={}  # text item index -> (catalogue key, uppercase)
        self.rect(0,0,420,297,'bg','none')
    def line(self,x1,y1,x2,y2,w=.22,c='ink',dash=None):
        self.items.append(('line',(x1,y1,x2,y2),'none',c,w,dash))
    def rect(self,x,y,w,h,fill='none',stroke='ink',sw=.22):
        self.items.append(('rect',(x,y,w,h),fill,stroke,sw,None))
    def poly(self,points,fill='none',stroke='ink',sw=.22):
        self.items.append(('polygon',tuple(k for p in points for k in p),fill,stroke,sw,None))
    def circle(self,x,y,r,fill='none',stroke='ink',sw=.22):
        self.items.append(('circle',(x,y,r),fill,stroke,sw,None))
    def text(self,x,y,string,size=3,anchor='start',c='ink',bold=False,mono=False,rotate=0,space=0):
        self.items.append(('text',(x,y),c,str(string),size,(anchor,bold,mono,rotate,space)))
    def room(self,x,y,key,size,anchor='start',*,caps=False,**options):
        self.rooms[len(self.items)]=(key,caps)
        label=ROOM_LABELS[key]['de']
        self.text(x,y,label.upper() if caps else label,size,anchor,**options)
    def link(self,x,y,string,url):
        self.links.append((len(self.items),x,y,string,url))
        self.text(x,y,string,3.05,c='soft')
    def svg(self,view=None,description=None):
        title=f'Cytron House · A–0{self.index} · {self.title}'
        size=f'viewBox="{view}"' if view else 'width="420mm" height="297mm" viewBox="0 0 420 297"'
        desc=description or 'Open Brick Atlas · Eigenzeichnung nach dem gerasterten Modell. Blattmaß A3 bei 100 %.'
        a=[f'<svg xmlns="http://www.w3.org/2000/svg" {size} role="img"><title>{title}</title>',
           f'<desc>{escape(desc)}</desc>']
        links={i:url for i,x,y,string,url in self.links}
        for i,(tag,p,fill,stroke,w,opt) in enumerate(self.items):
            if tag=='text':
                anchor,bold,mono,angle,space=opt
                family='Courier New,monospace' if mono else 'Arial,Helvetica,sans-serif'
                attrs=f'font-family="{family}" font-size="{num(w)}" fill="{BLUE[fill]}" text-anchor="{anchor}"'
                if i in self.rooms:attrs+=f' data-room="{self.rooms[i][0]}"'
                if space:attrs+=f' letter-spacing="{num(space)}"'
                if bold:attrs+=' font-weight="bold"'
                attrs+=f' transform="translate({num(p[0])} {num(p[1])}) rotate({num(angle)})"'
                item=f'<text {attrs}>{escape(stroke)}</text>'
                a.append(f'<a href="{escape(links[i])}">{item}</a>' if i in links else item)
                continue
            if tag=='polygon':
                attrs='points="'+' '.join(map(num,p))+'"'
            else:
                keys={'rect':'x y width height','circle':'cx cy r','line':'x1 y1 x2 y2'}[tag].split()
                attrs=' '.join(f'{k}="{num(v)}"' for k,v in zip(keys,p))
            if opt:attrs+=f' stroke-dasharray="{opt}"'
            a.append(f'<{tag} {attrs} fill="{BLUE[fill]}" stroke="{BLUE[stroke]}" stroke-width="{num(w)}"/>')
        return '\n'.join(a+['</svg>',''])


def frame(s,notes,sources):
    n=s.index
    s.rect(10,10,400,277,sw=.42)
    s.line(286,10,286,287,.55)
    for x in (10,286,410):
        for y in (10,287):
            s.line(x-2.6,y,x+2.6,y,.22)
            s.line(x,y-2.6,x,y+2.6,.22)
    s.text(17,18,'OPEN BRICK ATLAS     /     ARCHITEKTUR     +     KALIFORNIEN',2.8,mono=True,space=.26)
    s.text(279,18,'CH   /   01',2.8,'end',mono=True,space=.26)
    for y in (58,187,223,256):
        s.line(286,y,410,y,.3)
    s.text(294,21,'LOS ANGELES     /     1961',3.3,mono=True,space=.28)
    s.text(293.5,36,'Cytron House',10.8,bold=True,space=-.24)
    s.text(294,45,'Richard J. Neutra',4.4)
    s.text(294,52,'2249 North Benedict Canyon Drive',3.4,c='soft')
    s.text(294,69,'ZEICHNUNG    /    0'+str(n),3.1,mono=True,space=.21)
    s.text(294,81,TITLES[n-1],7.7,bold=True)
    for y,head,body in notes:
        s.text(294,y,head,3.25,bold=True,space=.15)
        for j,t in enumerate(body):
            s.text(294,y+6.6+j*5.45,t,3.42,c='soft')
    s.text(294,196,'QUELLEN    /    DIREKTLINKS',3.15,mono=True,space=.25)
    for j,(label,url) in enumerate(sources):
        s.link(294,201.5+j*5.7 if len(sources)>3 else 203.5+j*6.25,label,url)
    s.text(294,232,'EIGENZEICHNUNG    /    2026',3.15,mono=True,space=.25)
    s.text(294,240,'Rekonstruktion nach dem 1:50-Modell.',3.4)
    s.text(294,246,'Maße in Metern aus dem Modellraster.',3.4)
    s.text(294,252,'Für den Modellbau. Kein Bestandsaufmaß.',3.4)
    s.line(359,256,359,287,.26)
    s.text(294,266,'A3    /    DRUCK 100 %',3.0,mono=True)
    s.text(294,280,f'1 : {s.scale}',8.5,bold=True)
    s.text(402,279,f'A–0{n}',13,'end',bold=True)
    # The complete bar must measure exactly 100 mm on every sheet.
    for i in range(10):
        s.rect(18+i*10,277,10,2.1,'ink' if i%2==0 else 'bg','ink',.2)
    baseline=283.1 if n==1 else 275.1  # Clear the bridge on A–01.
    for i in (0,2,4,6,8,10):
        s.text(18+10*i,baseline,num(i*s.scale/100).replace('.',',')+(' m' if i==10 else ''),2.65,'middle',mono=True)
    s.text(279,279.5,'KONTROLLSTRECKE   100 mm     /     A3  QUER',2.75,'end',mono=True,space=.2)


def north(s,x,y):
    s.circle(x,y,6,'none','soft',.28)
    s.line(x-10,y,x+12,y,.22)
    s.poly([(x-5,y-2.25),(x+11,y),(x-5,y+2.25),(x-2,y)],'bg','ink')
    s.poly([(x-5,y-2.25),(x+11,y),(x-2,y)],'ink','ink')
    s.text(x+14,y+1.5,'N',4,bold=True)


def dim(s,a,b,v,t,vert=False):
    def xy(x,y):return (y,x) if vert else (x,y)
    s.line(*xy(a-1,v),*xy(b+1,v),.18,'soft')
    for end in (a,b):
        s.line(*xy(end,v-1.6),*xy(end,v+1.6),.2,'soft')
        s.line(*xy(end-1,v+1),*xy(end+1,v-1),.47)
    s.text(*xy((a+b)/2,v-1.65),t,3.05,'middle',mono=True,rotate=-90 if vert else 0)


def plan(s,parts):
    x,y=59,43
    X=lambda u:x+4*u
    Y=lambda v:y+4*v
    def box(a,b,w,h,*args):s.rect(X(a),Y(b),4*w,4*h,*args)
    def line(a,b,c,d,*args):s.line(X(a),Y(b),X(c),Y(d),*args)
    # The actual projected roof and the open driveway.
    for a,b,w,d in [(12,13,14,6),(12,31,17,3),(26,34,3,11),(29,34,14,17)]:
        box(a,b,w,d,'shade','none')
    for i in range(13,27,2):line(i,13,i,19,.13,'dim')
    for i in range(14,19,2):line(12,i,26,i,.13,'dim')
    for i in range(35,45,2):line(26,i,29,i,.16,'dim')
    for i in range(14,29,2):line(i,31,i,34,.13,'dim')
    roof=[(0,-3),(14,-3),(14,16),(44,16),(44,52),(28,52),(28,34),(14,34),(14,40),(0,40),(0,-3)]
    for p,q in zip(roof,roof[1:]):line(*p,*q,.26,'soft','2 1.4')
    # Durchlaufende Kaminplatte und beide Schrankfelder unter der Schnittebene.
    for p in parts:
        if p['group']!='hearth' or p['z'] not in (FLOOR+1,FLOOR+2):continue
        box(p['x'],p['y'],p['w'],p['d'],'shade' if p['z']==FLOOR+2 else 'bg','soft',.26)
    s.text(X(15.96),Y(25),'KAMIN   /   A–06',2.45,'middle',mono=True,space=.26,rotate=-90)
    cut=FLOOR+7 # 1.12 m
    for p in parts:
        a,b,w,d=(p[k] for k in ('x','y','w','d'))
        if p['group']=='interior' and p['z']==FLOOR:
            box(a+.07,b+.07,w-.14,d-.14,'shade','dim',.21)
        if p['group'] not in ('walls','hearth') or not p['z']<=cut<p['z']+p['h']:continue
        if p['color']==47:
            box(a,b,w,d,'none','soft',.2)
            if w>d:
                for h in (.4,.6):line(a,b+h,a+w,b+h,.22)
                for u in (a,a+w):line(u,b,u,b+1,.5)
            else:
                for h in (.4,.6):line(a+h,b,a+h,b+d,.22)
                for v in (b,b+d):line(a,v,a+1,v,.5)
        else:
            box(a,b,w,d,'ink','ink',.07)
    # Die Arbeitsplatte reicht bis ans Fenster. Der obere Schrank
    # beginnt erst zwei Noppen weiter östlich und ist im Schnitt sichtbar.
    for p in parts:
        if p['group']!='cabinet':continue
        if p['z']==FLOOR+4:
            box(p['x'],p['y'],p['w'],p['d'],'shade','dim',.23)
        elif p['z']<=cut<p['z']+p['h']:
            box(p['x'],p['y'],p['w'],p['d'],'ink','ink',.07)
    s.text(X(36.23),Y(24),'A–07',2.52,'middle','bg',mono=True,rotate=-90,space=.15)
    # Show the east window band and bathroom clerestories above the cut.
    for p in parts:
        if p['group']!='walls' or p['color']!=GLASS or p['z']<=cut:continue
        a,b,w,d=(p[k] for k in ('x','y','w','d'))
        if w>d:line(a+.2,b+.5,a+w-.2,b+.5,.4,'bg','2.6 1.2')
        else:line(a+.5,b+.2,a+.5,b+d-.2,.4,'bg','2.6 1.2')
    # Furniture outlines and fittings are schematic. Blank door openings match the raster.
    box(2,4,5,6,'shade','soft',.3)
    for v in (4.4,7.3):box(2.35,v,1.3,2.3,'none','soft',.22)
    line(4,4,4,10,.21,'soft')
    box(29,21,4,4,'shade','ink',.29)
    for u,v in [(27,22),(33,22),(30,25),(30,20)]:box(u,v,2,1,'none','soft',.25)
    for v in (14,21):
        box(1.3,v+.3,1.4,3.4,'none','soft')
        s.circle(X(5.5),Y(v+1),1.85,'none','soft')
        s.circle(X(5),Y(v+3),2.55,'none','soft')
    box(12,29,14,1,'shade','soft',.25)
    s.text(X(16.75),Y(29.76),'REGAL   /   A–05',2.48,'middle',mono=True,space=.26)
    for u,w in [(19,2),(21,3),(24,2)]:box(u,27,w,2,'shade','soft',.26)
    box(20,23,5,2,'shade','soft',.28)
    for v in (21,22):
        for u in (40.6,41.45):s.circle(X(u),Y(v),1.12,'none','soft')
    box(16.7,14.15,4.6,1.05,'shade','none')
    # East approach. Project the twelve deck tiles from the model, as on A–02.
    for p in parts:
        if p['group']=='bridge' and not p['top']:
            box(p['x'],p['y'],p['w'],p['d'],'shade','dim',.2)
    for key,room in ROOM_LABELS.items():
        a,b=room['plan']
        size=2.55 if key in ('kitchen','dining','bath1','bath2') else 2.98
        if key=='bridge':
            box(a-2.25,b-1,4.5,1.5,'shade','none')
        s.room(X(a),Y(b),key,size,'middle',caps=True,bold=True,space=.15)
    for u,lo,hi,name in [(21.5,10,39,'A'),(4.5,9,29,'B')]:
        line(u,lo,u,hi,.18,'dim','4 1 1 1')
        for v in (lo,hi):
            if name=='B':
                # Offset the section labels to keep the furniture and fittings legible.
                line(u,v,-.7,v,.18,'dim','4 1 1 1')
                label=-2.4
            else:
                label=u
            s.circle(X(label),Y(v),3.4,'bg','ink',.3)
            s.text(X(label),Y(v)+1.16,name,3.2,'middle',bold=True)
            s.poly([(X(label)+3.6,Y(v)-1.4),(X(label)+6.3,Y(v)),(X(label)+3.6,Y(v)+1.4)],'ink','none')
    for u,v in [(0,0),(12,0),(29,19),(43,19)]:s.line(X(u),Y(v)-1,X(u),24,.15,'dim')
    dim(s,X(0),X(43),26,'17,20')
    for a,b,t in [(0,12,'4,80'),(12,29,'6,80'),(29,43,'5,60')]:dim(s,X(a),X(b),38,t)
    for v in (0,37):s.line(X(0)-1,Y(v),31,Y(v),.15,'dim')
    # Break the carport extension line at the edges of the bridge.
    s.line(X(29)-1,Y(51),X(21)+1,Y(51),.15,'dim')
    s.line(X(13)-1,Y(51),31,Y(51),.15,'dim')
    dim(s,Y(0),Y(37),40,'14,80',True)
    dim(s,Y(37),Y(51),40,'5,60',True)
    dim(s,Y(0),Y(51),33,'20,40',True)
    for v in (19,34,51):s.line(X(43)+1,Y(v),251,Y(v),.15,'dim')
    dim(s,Y(19),Y(34),249,'6,00',True)
    dim(s,Y(34),Y(51),249,'6,80',True)
    for u,v,name in [(27.3,45,'EINGANG'),(36,51.5,'ZUFAHRT')]:
        line(u,v+1.2,u,v-3,.34)
        s.poly([(X(u),Y(v-3.1)),(X(u)-1.5,Y(v-1.9)),(X(u)+1.5,Y(v-1.9))],'ink','none')
        if name=='EINGANG':
            s.text(X(u-1),Y(v+1.2),name,2.9,'end',mono=True)
        else:
            s.text(X(u),Y(v+2.4),name,2.9,'middle',mono=True)
    north(s,252,44)
    s.text(200,63,'WESTGARTEN',3.4,'middle','soft',mono=True,space=.65)
    s.text(135,222,'OSTGARTEN',3.4,'middle','soft',mono=True,space=.65)
    frame(s,[
      (95,'Grundriss in 1,12 m Höhe',[
       'Der Wohnraum verbindet den Schlaftrakt im Süden',
       'mit Küche und Carport im Norden. Die Terrasse',
       'liegt oben im Blatt, der Eingang unten.',
       'Norden zeigt wie auf Blatt 47 nach rechts.']),
      (129,'Leseschlüssel',[
       'Vollton zeigt geschnittene Wände, Doppellinien Glas.',
       'Dunkle Striche im Vollton markieren Fenster über',
       'dem Schnitt. Hell gestrichelt ist der Dachrand.',
       'HWR steht für Hauswirtschaftsraum. Möbel sind',
       'schematisch. Die Schnitte A und B folgen auf A–04.']),
      (166,'Außenrahmen mit Carport',[
       'Bauantrag  67 Fuß × 56 Fuß 5 Zoll.',
       'Gerastert  20,40 × 17,20 m ohne Dachüberstand.'])
    ],[('Stadt Los Angeles · Gesamtplan, Bl. 47',DOSSIER+'47'),
       ('Schlaftrakt und Atelier, Bl. 48',DOSSIER+'48'),('Wohntrakt und Küche, Bl. 49',DOSSIER+'49')])


def site(s,parts):
    x,y=60,38
    X=lambda a:x+4*a
    Y=lambda a:y+4*a
    def box(a,b,w,h,*args):s.rect(X(a),Y(b),4*w,4*h,*args)
    def line(a,b,c,d,*args):s.line(X(a),Y(b),X(c),Y(d),*args)
    # Diagram of the model landscape within the chosen sheet crop.
    for p in parts:
        a,b,w,d=(p[k] for k in ('x','y','w','d'))
        if p['z']!=3 or p['group']!='garden' or p['color']==378:continue
        lo=max(b,-4)
        hi=min(b+d,58)
        if hi<=lo:continue
        if p['color'] in (3,323):
            box(a,lo,w,hi-lo,'shade','none')
            for n in range(2*(hi-lo)):
                line(a+.1,lo+.2+.5*n,a+w-.18,lo+.2+.5*n,.12,'dim')
        else:box(a,lo,w,hi-lo,'none','dim',.14)
    for k in range(12):box(13,46+k,8,1,'bg','ink',.2)
    for a,b,w,d in [(0,-3,14,43),(14,16,30,18),(28,34,16,18)]:
        box(a+.85,b+1.15,w,d,'shade','none')
    corners=[(0,-3),(14,-3),(14,16),(44,16),(44,52),(28,52),(28,34),(14,34),(14,40),(0,40)]
    s.poly([(X(u),Y(v)) for u,v in corners],'bg','ink',.6)
    for i in range(1,43):line(.2,i-3,13.8,i-3,.12,'shade')
    for i in range(15,44):line(i,16.2,i,51.8 if i>28 else 33.8,.12,'shade')
    line(14,16,14,34,.3)
    for v in [0,19,30,33,36,51]:
        a,b={0:(0,12),19:(12,43),30:(12,29),33:(29,43),36:(0,12),51:(29,43)}[v]
        line(a,v,b,v,.22,'soft','1.5 1')
    for u,a,b in [(12,0,19),(12,30,36),(29,30,51),(43,19,51)]:
        line(u,a,u,b,.22,'soft','1.5 1')
    for u in (18,23,28,33,38):box(u,15,1,1,'ink','none')
    box(12,21,2,3,'shade','ink',.34)
    for k in range(5):line(12.2,21.3+k*.5,13.8,21.3+k*.5,.15)
    for p in parts:
        if p['group']!='lights' or p['z']!=24:continue
        u,v=p['x']+1,p['y']+1
        s.circle(X(u),Y(v),4,'shade','ink',.42)
        s.circle(X(u),Y(v),2.9,'none','soft',.17)
        line(u-1.4,v,u+1.4,v,.14)
        line(u,v-1.4,u,v+1.4,.14)
    for a,b,w,d in [(1.2,5,9.5,2.4),(17,26,10,2.4),(30.75,41,10,2.4)]:
        box(a,b,w,d,'bg','none')
    for a,b,label in [(6,6.45,'SÜDFLÜGEL'),(22,27.5,'WOHNBEREICH')]:
        s.text(X(a),Y(b),label,3,'middle',bold=True,space=.2)
    s.room(X(36),Y(42.5),'carport',3,'middle',caps=True,bold=True,space=.2)
    for u,v,r in [(21,41,20),(38,3,19),(-3,8,7),(-3,15,8),(-3,29,6),(6,44,8),
                  (25,39,7),(22,7,8),(29,10,7),(45,13,7),(46,28,6),(46,37,8),(3,47,5)]:
        cx,cy=X(u),Y(v)
        for k in (0,1):
            pts=[]
            for j in range(96):
                a=j*pi/48
                rad=r*(.95+.043*sin(11*a+u)+.061*cos(5*a+v)+.03*sin(31*a+k)-.12*k)
                pts.append((cx+rad*cos(a),cy+rad*sin(a)))
            s.poly(pts,'bg' if not k else 'none','soft' if not k else 'dim',.22 if not k else .13)
        for j in range(13):
            a=2*pi*j/13+v
            t=r*(.63+.18*sin(8*a))
            s.line(cx,cy,cx+t*cos(a),cy+t*sin(a),.12,'dim')
        s.circle(cx,cy,r*.10,'ink','none')
    for a,b,u,v,t in [(4,16,-7,14,'01'),(4,23,-7,25,'02'),(37,24,49,22,'03'),
                      (13,22,17,11,'04'),(21,41,15,44,'05'),(17,52,10,54,'06')]:
        line(a,b,u,v,.24)
        s.circle(X(u),Y(v),4.15,'bg','ink',.3)
        s.text(X(u),Y(v)+1.08,t,3.15,'middle',mono=True)
    s.rect(53,246,24,5.5,'shade','none')
    s.rect(192,259,24,5.5,'bg','none')
    s.text(65,250,'BACH',2.92,'middle',mono=True,space=.75)
    s.text(204,263,'ZUFAHRT',2.92,'middle',mono=True,space=.5)
    north(s,253,42)
    frame(s,[
      (95,'Dachaufsicht',[
       '01   Oberlicht über dem westlichen Bad',
       '02   Oberlicht über dem östlichen Bad',
       '03   Oberlicht über der Küche',
       '04   Schornstein am Wohnraum']),
      (131,'Garten und Zugang',[
       '05   Platane vor dem Eingang',
       '06   Fußbrücke aus Holz',
       'Der Weg zur Haustür knickt am Baum ab.',
       'Die Zufahrt zum offenen Carport liegt nördlich.']),
      (166,'Ausschnitt',[
       'Striche zeigen die Baukörper unter dem Dach.',
       'Bach und Pflanzen sind frei gesetzte Modellteile.'])
    ],[('Stadt Los Angeles · Lageplan, Bl. 47',DOSSIER+'47'),
       ('Beschreibung des Zugangs, Bl. 39',DOSSIER+'39'),('Neutra Institute · Haus und Garten',INSTITUTE)])


def elevations(s,parts):
    ansichten(s,parts)
    frame(s,[
      (95,'01    Westansicht',[
       'Links liegt die Küche mit 0,96 m hoher Brüstung.',
       'Zur Terrasse reicht das Glas bis zum Boden.',
       'Fünf Balkenköpfe treten vor den Dachrand.',
       'Rechts liegen die Fenster des Schlafzimmers.']),
      (131,'02    Ostansicht',[
       'Vom Atelier zum Wohnraum steigt die Brüstung',
       'von 0,96 m auf 1,28 m. Das Fensterband reicht',
       'bis zur Eingangstür. Seine sieben Felder folgen',
       'der Teilung der Modellpaneele.']),
      (166,'Darstellung',[
       'Höhen ab Fußboden im Modell. Bäume frei ergänzt.',
       'Fotovergleich mit Bild 10 (West) und 11 (Ost).'])
    ],[('Stadt Los Angeles · Beschreibung, Bl. 3',DOSSIER+'3'),
       ('Neutra Institute · Galerie, Bilder 10 und 11',INSTITUTE),('Julius Shulman · Getty, Job 3679, 1964',GETTY)])


def section_parts(parts,cut,start,end):
    for p in parts:
        if p['group'] in ('base','garden','floor','plants','bridge'):continue
        if not p['x']<=cut<p['x']+p['w']:continue
        a=max(start,p['y'])
        b=min(end,p['y']+p['d'])
        if a<b:yield p,a,b


def sections(s,parts):
    for tag,cut,start,end,ground,title in [('A',21.5,10,39,108,'TERRASSE  /  WOHNRAUM  /  EINGANG'),
                                           ('B',4.5,9,29,233,'SCHLAFZIMMER  /  BÄDER  /  ATELIER')]:
        x0=147-4*(end-start)
        X=lambda u:x0+8*(u-start)
        Z=lambda k:ground-3.2*(k-FLOOR)
        s.text(22,ground-81,f'{tag} – {tag}',4.5,bold=True,space=.3)
        s.text(270,ground-81,title,3.1,'end',mono=True,space=.21)
        s.line(22,ground-78,270,ground-78,.19,'dim')
        s.line(X(start),ground,X(end),ground,.68)
        for i in range(2*(end-start)):
            u=X(start)+4*i
            s.line(u,ground+3.1,u+3,ground+.22,.15,'dim')
        for p,a,b in section_parts(parts,cut,start,end):
            w=(b-a)*8
            top=Z(p['z']+p['h'])
            h=p['h']*3.2
            if p['color']==GLASS:
                s.rect(X(a),top,w,h,'bg','soft',.24)
                if h>8:
                    for side in (-.6,.6):s.line(X(a)+w/2+side,top,X(a)+w/2+side,top+h,.32)
                    for d in (-1,1):s.line(X(a)+1.7,top+h/2+3.5+d,X(a)+6.3,top+h/2-3.5+d,.16,'dim')
                    if tag=='A' and p['z']>FLOOR:
                        z=p['z']
                        level=f'+{(z-FLOOR)*.16:.2f}'.replace('.',',')
                        s.line(X(b)+1,Z(z),245,Z(z),.19,'soft')
                        s.poly([(217,Z(z)-2.3),(221,Z(z)-2.3),(219,Z(z))],'soft','none')
                        s.text(225,Z(z)-1.2,level,3.1,mono=True)
                else:
                    for j in range(1,int(w/2)):s.line(X(a)+j*2-1,top+h,X(a)+j*2,top,.18,'soft')
            elif p['group']=='shelf':
                s.rect(X(a),top,w,h,{WOOD:'shade',LEATHER:'bg'}.get(p['color'],'soft'),'ink',.31)
            elif p['group']=='interior':
                s.rect(X(a),top,w,h,'shade','ink',.31)
            elif p['group']=='roof':
                s.rect(X(a),top,w,h,'soft' if p['z']==23 else 'shade','ink',.26)
            else:
                s.rect(X(a),top,w,h,'ink','ink',.08)
        if tag=='A':
            dim(s,X(16),X(19),ground-70,'1,20')
            for u in (16,19):s.line(X(u),ground-71,X(u),Z(24)-1,.15,'soft')
            s.room(X(14),ground-19,'terrace',3.2,'middle',c='soft')
            for u,label in [(22.5,'Tisch'),(34,'Zugang')]:
                s.text(X(u),ground-19,label,3.2,'middle',c='soft')
            s.text(X(27.5),ground-29,'Regal',3.2,'middle',c='soft')
            s.line(X(28.6),ground-29.8,X(29.5),Z(10.5),.2,'soft')
            s.circle(X(29.5),Z(10.5),.53,'bg','none')
            s.text(X(27.5),ground-14,'Sofa',3.2,'middle',c='soft')
            for u,v,text in [(19,31,'4,80'),(31,34,'1,20')]:
                dim(s,X(u),X(v),ground+12,text)
                for k in (u,v):s.line(X(k),ground+4,X(k),ground+14,.16,'dim')
            for z,label in ((24,'+3,20'),(19,'+2,40'),(4,'±0,00')):
                y=Z(z)
                s.line(32,y,75,y,.19,'soft')
                s.poly([(52,y-2.3),(56,y-2.3),(54,y)],'soft','none')
                s.text(33,y-1.2,label,3.1,mono=True)
        else:
            for u,key in [(16,'bath1'),(23,'bath2')]:
                s.room(X(u),ground-26,key,3.75,'middle',bold=True)
                s.text(X(u),ground-73,'Oberlicht',3.3,'middle',c='soft')
                for t in (u-1,u+1):
                    s.line(X(t),ground-61,X(t),ground-31,.15,'dim','1.5 1.3')
            for u,v,label in [(13,20,'2,80'),(20,26,'2,40')]:
                dim(s,X(u),X(v),ground+13,label)
                for k in (u,v):s.line(X(k),ground+4,X(k),ground+15,.16,'dim')
            for z in (4,19,24):s.line(40,Z(z),X(start),Z(z),.16,'dim')
            dim(s,Z(19),Z(4),45,'2,40',True)
            dim(s,Z(24),Z(19),45,'0,80',True)
    frame(s,[
      (95,'A    Vom Garten zum Eingang',[
       'Die Schnittlinie verläuft zwischen zwei Trägern.',
       'Westen liegt links. Hinter der hohen Verglasung',
       'stehen Tisch und Sofa. Über dem Regal beginnt',
       'das östliche Fensterband in 1,28 m Höhe.']),
      (131,'B    Licht von oben',[
       'Die Schnittebene trifft beide Oberlichter. Unter',
       'den transparenten Platten bleibt das Raster frei.',
       'Die Öffnungen liegen im Modell jeweils eine',
       'Noppe südlich der ersten Rekonstruktion.']),
      (166,'Höhenannahme',[
       'Vom Fußboden bis zur Dachhaut sind 20 Lagen',
       'angesetzt. Mobiliar und Aufbauten sind vereinfacht.'])
    ],[('Stadt Los Angeles · Schlaftrakt, Bl. 48',DOSSIER+'48'),
       ('Wohntrakt und Küche, Bl. 49',DOSSIER+'49'),('Bauantrag von 1960 · Feld 10, Bl. 54',DOSSIER+'54')])


def study_svg():
    s=Sheet(5,25)
    innenansicht(s)
    return s.svg('22 34 252 112','Open Brick Atlas · Studie nach Bild 03. Über dem Sofa läuft eine '
                 'Bücherreihe bis zum Kamin. Rechts vom Sofa sind vier Reihen sichtbar.')


def shelf(s,parts):
    s.text(22,28,'01    Blick nach Osten',4.5,bold=True)
    s.text(274,28,'NORDEN LINKS    /    STUDIE NACH BILD 03    /    OHNE MASSSTAB',3.1,'end',mono=True,space=.21)
    s.line(22,31,274,31,.19,'dim')
    innenansicht(s)
    s.text(22,155,'02    Einbau im Modell',4.5,bold=True)
    s.text(274,155,'14 NOPPEN    /    8 LAGEN    /    1 : 25',3.1,'end',mono=True,space=.21)
    s.line(22,158,274,158,.19,'dim')
    modellansicht(s,parts)
    for x,label in [(92,'LEHNE'),(188,'VIER REIHEN'),(244,'ABSCHLUSS')]:
        s.text(x,233,label,2.95,'middle',mono=True,space=.2)
    for a,b,width in [(36,148,'2,80'),(148,228,'2,00'),(228,260,'0,80')]:
        dim(s,a,b,243,width)
    for x in (36,148,228,260):
        s.line(x,226,x,255 if x in (36,260) else 245,.16,'dim')
    dim(s,36,260,253,'5,60')
    for y in (172.8,224):s.line(261,y,274,y,.16,'dim')
    dim(s,172.8,224,272,'1,28',True)
    frame(s,[
      (95,'01    Vom Sofa zum Kamin',[
       'Eine Reihe Bücher läuft hinter dem Ledersofa',
       'weiter. Rechts davon reichen drei weitere Reihen',
       'bis zum Boden. Im zweiten Fach von unten liegen',
       'zwei Stapel neben den stehenden Büchern.',
       'Die Buchrücken sind frei gezeichnet.']),
      (136,'02    Lage für Lage',[
       'Die Ansicht zeigt die Teile in der hinteren Reihe,',
       'ohne Sitzfläche. Helle Felder fassen Bücher zu',
       'Gruppen zusammen. Die dünnen Fachböden des',
       'Vorbilds sind im Modell je eine Plattenlage stark.']),
      (168,'Annahmen',[
       'Die Länge folgt dem Fensterband. Die Regaltiefe',
       'von einer Noppe entspricht im Raster 0,40 m.'])
    ],[('Neutra Institute · Shulman Photo Archive, Bild 03',
        'https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-3.jpg'),
       ('Stadt Los Angeles · Familienbericht, Bl. 35',DOSSIER+'35'),
       ('Stadt Los Angeles · Gesamtplan, Bl. 47',DOSSIER+'47')])


def kamin_svg():
    s=Sheet(6,25)
    kaminblatt.raumstudie(s)
    return s.svg('22 34 252 112','Open Brick Atlas · Studie nach Bild 02 und 03. Die Platte '
                 'vor dem Kamin reicht links vor den Schränken bis zum Bücherregal.')


def hearth(s,parts):
    s.text(22,28,'01    Blick nach Süden',4.5,bold=True)
    s.text(274,28,'OSTEN LINKS    /    STUDIE NACH BILD 02 UND 03    /    OHNE MASSSTAB',3.1,'end',mono=True,space=.21)
    s.line(22,31,274,31,.19,'dim')
    kaminblatt.raumstudie(s)
    s.text(22,151.5,'02    Vorderansicht im Modell',4.5,bold=True)
    s.text(194,151.5,'1 : 25',3.1,'end',mono=True,space=.21)
    s.text(203,151.5,'03    Schnitt C–C',4.5,bold=True)
    s.text(274,151.5,'1 : 25',3.1,'end',mono=True,space=.21)
    s.line(22,154.5,194,154.5,.19,'dim')
    s.line(203,154.5,274,154.5,.19,'dim')
    kaminblatt.modell(s,parts,dim)
    frame(s,[
      (95,'01    Vom Regal zur Feuerstelle',[
       'Links stößt das Regal an die Schränke. Eine',
       'schmale Platte mit sichtbaren Fugen verbindet',
       'die Schrankfront mit dem offenen Gaskamin.',
       'Schmuck und Wandbild sind frei angedeutet.']),
      (131,'02    Kaminfront',[
       'Die beiden Schrankfelder reichen bis zur',
       'Unterkante der Haube. Diese Höhe von 0,96 m',
       'entspricht im Modell sechs Plattenlagen.',
       'Die Schränke bleiben im Modell geschlossen.']),
      (165,'03    Blick nach Westen',[
       'Die Platte ragt eine Noppe über den Sockel',
       'hinaus. Die Haube endet über der Sockelkante.'])
    ],[('Neutra Institute · Kamin, Bild 02',
        'https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-2.jpg'),
       ('Neutra Institute · Regal, Bild 03',
        'https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-3.jpg'),
       ('Stadt Los Angeles · Familienbericht, Bl. 35',DOSSIER+'35')])


def sheets():
    parts=json.loads((ROOT/'cytron.json').read_text(encoding='utf-8'))['parts']
    for i,paint in enumerate((plan,site,elevations,sections,shelf,hearth,schrankblatt.schrank),1):
        s=Sheet(i,(100,100,100,50,25,25,25)[i-1])
        paint(s,parts)
        yield s


def fingerprint(drawings):
    return sha256(''.join(s.svg() for s in drawings).encode()).hexdigest()


def pdf(drawings,filename, *, title='Cytron House | Sieben Modellzeichnungen',
        subject='Eigenzeichnungen nach dem Modell im Maßstab 1:50. A3 quer, Druck bei 100 %.'):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.units import mm
    from reportlab.lib.colors import HexColor
    from reportlab.pdfbase.pdfmetrics import stringWidth
    canvas=Canvas(str(filename),pagesize=(420*mm,297*mm),invariant=True, pageCompression=1)
    canvas.setCreator('Open Brick Atlas')
    canvas.setSubject(subject)
    canvas.setTitle(title)
    canvas.setAuthor('Open Brick Atlas')
    canvas.setKeywords(fingerprint(drawings))
    for s in drawings:
        key=f'A-0{s.index}'
        canvas.bookmarkPage(key)
        canvas.addOutlineEntry(key+'   '+s.title,key)
        canvas.scale(mm,mm)
        for tag,p,fill,stroke,w,opt in s.items:
            if fill!='none':canvas.setFillColor(HexColor(BLUE[fill]))
            if tag=='text':
                align,bold,mono,angle,space=opt
                font=('Courier' if mono else 'Helvetica')+('-Bold' if bold else '')
                canvas.saveState()
                canvas.translate(p[0],297-p[1])
                canvas.rotate(-angle)
                width=stringWidth(stroke,font,w)+(len(stroke)-1)*space
                t=canvas.beginText(-{'middle':.5,'start':0,'end':1}[align]*width,0)
                t.setFont(font,w)
                t.setCharSpace(space)
                t.textOut(stroke)
                canvas.drawText(t)
                canvas.restoreState()
                continue
            if stroke!='none':canvas.setStrokeColor(HexColor(BLUE[stroke]))
            canvas.setLineWidth(w)
            canvas.setDash(list(map(float,opt.split())) if opt else [])
            style=dict(fill=int(fill!='none'),stroke=int(stroke!='none'))
            if tag=='line':canvas.line(p[0],297-p[1],p[2],297-p[3])
            if tag=='circle':canvas.circle(p[0],297-p[1],p[2],**style)
            if tag=='rect':canvas.rect(p[0],297-p[1]-p[3],p[2],p[3],**style)
            if tag=='polygon':
                path=canvas.beginPath()
                path.moveTo(p[0],297-p[1])
                for i in range(2,len(p),2):path.lineTo(p[i],297-p[i+1])
                path.close()
                canvas.drawPath(path,**style)
        for _,x,y,label,url in s.links:
            canvas.linkURL(url,(x,296-y,x+stringWidth(label,'Helvetica',3.05),301-y),relative=1)
        canvas.showPage()
    canvas.save()


if __name__=='__main__':
    drawings=list(sheets())
    for name,drawing in zip(NAMES,drawings):
        (ROOT/name).write_bytes(drawing.svg().encode())
    (ROOT/'regal.svg').write_bytes(study_svg().encode())
    (ROOT/'kamin.svg').write_bytes(kamin_svg().encode())
    (ROOT/'schrank.svg').write_bytes(schrankblatt.study_svg().encode())
    if '--pdf' in sys.argv:
        import os
        from reportlab import rl_config
        # Date of this plan edition. Keep repeated exports byte-identical.
        os.environ.setdefault('SOURCE_DATE_EPOCH','1798675200')
        rl_config.useA85=False
        pdf(drawings,ROOT/PDF)
