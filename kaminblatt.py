"""Innenansicht A–06. Die Raumstudie ist frei gezeichnet, die Details folgen dem Modell."""

from cytron import FLOOR, SILVER


def _decke(s):
    # Deckenbretter und die zwei sichtbaren Balkenebenen.
    for i in range(-19,20):
        x=149+i*6.4
        s.line(x,36,149+(x-149)*.59,59,.18,'dim')
    s.rect(26,38,245,8,'shade','ink',.35)
    s.rect(26,45,245,1.1,'bg','ink',.2)
    s.rect(71,55.3,172,4.1,'shade','ink',.26)
    for x,w in [(33,34),(68,41),(125,22),(198,30),(217,46)]:
        s.line(x,40,x+w,40.5,.15,'dim')
        s.line(x+3,43,x+w*.7,42.6,.15,'dim')


def _regal(s):
    # Schräg gesehene Ostwand, Fluchtpunkt im Raum bei (149, 92).
    def y(x,b):return 92+(b-92)*(149-x)/73
    def feld(x1,x2,oben,unten,c='bg',strich='ink',breite=.24):
        s.poly([(x1,y(x1,oben)),(x2,y(x2,oben)),(x2,y(x2,unten)),
                (x1,y(x1,unten))],c,strich,breite)

    feld(26,76,59.4,91,'bg','ink',.38)
    feld(26,76,59.4,61.1,'shade')
    for x in (29,47,63,74):
        feld(x,x+1.6,61.1,91,'shade')
    for x in (32,52,66):
        for i in range(3):
            s.line(x+i,84,x+i+4,75+i,.15,'dim')
    # Die Böden verschwinden nach unten hinter Sitzpolster und Kaminplatte.
    feld(26,76,91,123,'shade')
    for i,b in enumerate((101.5,112.3,123)):
        x=27+i
        n=0
        while x<73:
            w=min(75-x,(.8,1.4,1.05,1.9,.95,1.2)[(n+i)%6]*(149-x)/100)
            h=(6.2,7.5,8,7.2,6.6)[(n+i)%5]
            feld(x,x+w,b-h,b,('shade','dim','bg','bg')[n%4],'soft',.14)
            if n%3:
                s.line(x,y(x,b-h+1),x+w,y(x+w,b-h+1),.18,'soft')
            x+=w+.1
            n+=1
        feld(26,76,b,b+.87,'soft')
    feld(26,76,91,92.4,'soft')
    # Anschnitt der Rückenlehne und ein Paar abgelegter Bücher.
    s.poly([(26,111),(39,110.3),(40,110.8),(43.5,139),(43,141),
            (26,145)],'bg','ink',.4)
    s.line(38,111,41,137,.2,'dim')
    for i in range(5):
        x=47-i%2
        feld(x,x+14,121.5-i*1.35,122.7-i*1.35,'dim' if i%2 else 'bg')


def _schrank(s):
    s.rect(76,102,64,23.5,'shade','ink',.38)
    for x in (76,107.5,140):
        s.line(x,102,x,125.5,.42)
        s.line(x+.65,103,x+.65,125,.15,'soft')
    for y in range(105,125,2):
        for x,w in [(78,26),(109.5,28)]:
            dx=.5*(y%3)
            s.line(x+dx,y,x+w-dx,y+.32,.1,'dim')
    s.rect(76,100.9,64,1.1,'soft','ink')
    # Angedeutete Staffage wie auf Bild 02, ohne Anspruch auf die Originalformen.
    s.rect(91,99,7,1.9,'shade','soft')
    s.poly([(92,99),(93,97),(90.8,94.1),(91,91.3),(92,89.8),(95.6,89),
            (97,90.2),(97.2,92.7),(98,94.4),(97.2,95.3),(97.1,96),
            (95.3,96.9),(96,99)],'shade','ink',.29)
    s.line(95.6,90.5,94.8,92.9,.22,'soft')
    s.line(94.8,92.9,96.1,94,.22,'soft')
    for x,h in [(109,15),(112.4,17.4),(115.8,15.7)]:
        s.rect(x-.35,100.5-h,.7,h,'soft')
        s.rect(x-1.1,100.1,2.2,.65,'bg')
        s.line(x,100.5-h,x,99.7-h,.18)
    s.rect(119,65,27,34.4,'shade','ink',.32)
    s.rect(120.5,66.6,24,31.2,'bg','soft')
    for i in range(11):
        x=122+i*1.7
        s.poly([(x,95-i%3),(x+3,85-i%4),(x+1,79+i%4),(x+6,68+i%3),
                (x+3,79+i%4),(x+5,84-i%3)],'shade','dim',.14)


def _feuerstelle(s):
    # Waagerechte Mauerwerksfugen, seitliche Wange und schlanke Abschlusskante.
    s.rect(140,101.8,66,23.8,'shade','ink',.3)
    for i in range(12):
        y=102+i*1.96
        s.line(140,y,206,y,.16,'soft')
        for x in range(148+5*(i%2),206,10):
            s.line(x,y,x,y+1.96,.14,'dim')
    s.line(149,102,149,125.5,.4)
    s.line(150,102,150,125.5,.2,'dim')
    s.rect(204.8,102,1.6,37,'bg','ink',.36)
    s.rect(139,46.2,71,55.9,'bg','ink',.53)
    s.rect(150,102.2,54.8,1.45,'dim','none')
    # Die Aufhängung vor dem Mauerwerk ist nur schematisch wiedergegeben.
    for x,y,r in ((158,114.3,4),(164,116.3,3.8),(154,108,4.35)):
        s.line(x-2,103,x,y,.53,'ink')
        s.circle(x,y,r,'bg','soft',.29)
        s.circle(x,y,r-.7,'none','dim',.17)


def _platte(s):
    # Rücksprung und Schattenfuge unter der durchlaufenden Vorderkante.
    s.rect(73,132,113,7,'shade','dim')
    s.line(75,136.2,186,136.2,.19,'dim')
    s.rect(186,132,1.25,7,'shade')
    s.rect(65,132,138,1.9,'bg','soft')
    s.poly([(64,129.7),(76,125.3),(202.8,125.3),(209,129.7)],'shade','ink',.44)
    s.rect(64,129.7,145,2.6,'dim','ink',.35)
    for i in range(17):
        x=64+145*i/16
        s.line(x,129.7,76+(202.8-76)*i/16,125.3,.14,'soft')
        s.line(x,129.7,x,132.3,.19,'soft')
    s.line(70,127.5,205.9,127.5,.16,'soft')
    s.poly([(75,127.6),(79,125.9),(95,125.9),(92,127.6)],'bg','ink',.24)


def raumstudie(s):
    """Blick nach Süden mit Bücherregal im Osten und Durchgang rechts."""
    _decke(s)
    s.rect(76,59.4,162,79.6,'bg','ink',.4)
    s.rect(210,72,22,58,'shade','soft',.32)
    s.line(233.2,60,233.2,131,.27,'soft')
    s.line(210,128.8,232,128.8,.23,'dim')
    s.line(235,59.4,235,132.5,.18,'dim')
    s.line(232,130,238,135,.19,'soft')
    s.line(206,139,227,130,.18,'dim')
    # Flache Fensterprofile an der Gartenseite.
    s.poly([(238,59.4),(269,48),(269,142),(238,139)],'bg','soft',.34)
    for x in (238,246,265):
        s.rect(x,59.4-(x-238)*.37,1.7,79.6+(x-238)*.46,'shade','ink',.24)
    for x in (250,252.5,254):
        s.line(x,102,x+7,83,.19,'dim')
    _regal(s)
    _schrank(s)
    _feuerstelle(s)
    _platte(s)
    s.line(44,139,238,139,.42)
    for x,d in ((44,40),(102,57),(173,39),(217,29)):
        s.line(x,141.7,x+d,141.7,.18,'dim')
        s.line(x+5,144,x+d-9,144,.14,'dim')


def modell(s,parts,dim):
    """1 : 25. Im Aufriss liegt Osten links, im Schnitt Norden rechts."""
    kamin=[p for p in parts if p['group']=='hearth']
    X=lambda y:36+16*(29-y)
    U=lambda x:210+16*(x-12)
    Z=lambda z:256-6.4*(z-FLOOR)
    # Blick nach Süden. Vordere Teile verdecken die hinteren.
    for p in sorted(kamin,key=lambda p:p['x']+p['w']):
        a,b,w,d,z,h=(p[k] for k in ('x','y','w','d','z','h'))
        farbe='shade' if b>=25 else 'bg'
        if z==FLOOR+1:farbe='dim'
        if z>=FLOOR+6:farbe='soft'
        if p['color']==SILVER:farbe='dim'
        s.rect(X(b+d),Z(z+h),16*d,6.4*h,farbe,'ink',.33)
        if b<=22.5<b+d:
            s.rect(U(a),Z(z+h),16*w,6.4*h,farbe,'ink',.38)
    # Bezug des Schnittes, Führungslinien und Höhen.
    s.line(31,256,169,256,.44)
    s.line(205,256,263,256,.44)
    for x in (36,164,210,258):
        s.line(x,257,x,267,.16,'dim')
    dim(s,36,164,265.5,'3,20')
    dim(s,210,258,265.5,'1,20')
    for z in (4,10,19):
        s.line(165,Z(z),192,Z(z),.17,'dim')
    dim(s,Z(19),Z(10),176,'1,44',True)
    dim(s,Z(10),Z(4),176,'0,96',True)
    dim(s,Z(19),Z(4),189,'2,40',True)
    for z,a in ((6,258),(10,242)):
        s.line(a+1,Z(z),272,Z(z),.17,'dim')
    dim(s,Z(10),Z(6),270,'0,64',True)
    for x in (242,258):
        s.line(x,231,x,243,.17,'soft')
    dim(s,242,258,235,'0,40')
    # Schnittebene bei y=22,5 in Richtung Westen.
    x=X(22.5)
    s.line(x,157.5,x,258.5,.19,'bg','3 1 1 1')
    s.line(x,217.4,x,243.2,.19,'soft','3 1 1 1')
    for y in (159,257):
        s.circle(x,y,2.38,'bg','ink',.25)
        s.text(x,y+.9,'C',2.55,'middle',mono=True)
        s.poly([(x+2.7,y-.9),(x+4.4,y),(x+2.7,y+.9)],'ink','none')
    s.text(36,188,'SCHRÄNKE',3.3,mono=True,space=.21)
    s.text(36,194,'je 2 Noppen breit',3.08,c='soft')
    for x in (52,84):
        s.line(x,202,x,230,.18,'soft')
        s.circle(x,230,.56,'soft','none')
    s.line(52,202,84,202,.18,'soft')
    s.line(52,197,52,202,.18,'soft')
