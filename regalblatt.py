"""Innenansicht A–05. Oben eine freie Studie, unten die Projektion des Teilemodells."""

from cytron import FLOOR, WOOD, LEATHER


def _buecher(s, x, ende, boden, muster=0, serie=False):
    """Frei gesetzte Buchrücken. Ein gleichmäßiger Satz steht unten links."""
    i=muster
    while x+.9 < ende:
        breite=2.84 if serie else (1.45,1.9,1.2,2.7,1.55,1.9,1.7,2.25,1.1)[i%9]
        breite=min(breite,ende-x)
        h=10.4 if serie else (8.3,9.1,10.8,9.6,10.5,8.15,10.1)[i%7]
        z=boden-h
        c='shade' if serie else ('soft','shade','bg','dim','bg')[i%5]
        strich='bg' if c in ('soft','dim') else 'soft'
        s.rect(x,z,breite,h,c,'soft',.145)
        if serie or i%3:
            s.line(x+.18,z+1.1,x+breite-.18,z+1.1,.19,strich)
            s.line(x+.18,boden-.87,x+breite-.18,boden-.87,.16,strich)
        if serie or i%4==0:
            s.rect(x+.27,z+2,breite-.54,1.85,strich,'none')
        if not serie and i%3==0:
            s.line(x+breite*.5,z+2,x+breite*.5,boden-1.6,.18,strich)
        x+=breite+.13
        i+=1


def _ostfenster(s):
    # Die schmalen Scheiben liegen vom Raum aus rechts im jeweiligen Feld.
    s.rect(36,42,224,39.1,'bg','ink',.48)
    s.rect(36,42,224,3.8,'shade','none')
    s.poly([(36,52),(105,77),(105,81),(36,81)],'shade','dim',.2)
    s.line(36,53.8,105,78.8,.18,'dim')
    # Blick in den Garten. Baum und Spiegelungen sind Staffage.
    s.poly([(169,81),(168,70),(155,55),(140,50),(141,49),(156,53),(154,43),
            (156,43),(158,54),(170,65),(175,58),(170,43),(172,43),(178,55),
            (190,49),(196,43),(199,43),(192,51),(180,58),(172,70),(175,81)],
           'shade','dim',.19)
    for x,y in [(126,49),(143,49),(151,58),(190,52),(205,47),(215,52),(173,48)]:
        for i in range(7):
            a=x+i*2.3
            b=y+(3*i)%7
            s.poly([(a,b),(a+2,b-2),(a+4,b-2.6),(a+3,b-1)],'shade','dim',.1)
    for i in range(3):
        a=36+224*i/3
        b=36+224*(i+1)/3
        f=b-224*.32/3
        for x,w in [(a,2.4),(f,.9)]:
            s.rect(x,42,w,39.1,'shade','ink',.26)
            s.line(x+.32,42,x+.32,81,.16,'soft')
        for x in (a+10,f+4.4):
            for d,k in [(0,8),(1.2,11),(2.35,5)]:
                s.line(x+d,69,x+d+k,69-1.45*k,.17,'dim')
    s.rect(36,40,224,2.4,'shade','ink',.32)
    for x in (36,110.67,185.33):
        s.rect(x,36.4,2.4,3.6,'dim','ink',.24)
    s.rect(36,79.8,224,1.2,'shade','ink',.23)
    # Kleines Glasgefäß vor dem Fenster.
    s.poly([(93,79.8),(92.3,78.5),(92.3,76.4),(94.8,74),(95.1,70.8),
            (94.5,70.4),(94.5,69.8),(96.8,69.8),(96.8,70.4),(96.3,70.8),
            (96.6,74),(99,76.4),(99,78.5),(98.4,79.8)],'bg','soft',.22)
    s.line(92.6,77.8,98.8,77.8,.22,'soft')
    s.line(93.3,76.5,94.9,74.9,.27,'ink')


def _sofa(s):
    # Abgesetzter Sockel und schmale, auskragende Sitzplatte.
    s.rect(40,123,101,9.2,'shade','soft',.25)
    s.rect(40,123,101,4.6,'bg','none')
    s.rect(36,123,112,1.4,'soft','ink',.28)
    for i in range(3):
        x=36+i*112/3
        w=112/3
        for y,h in ((97.5,19.5),(117.4,5.5)):
            s.poly([(x+.14,y+1.5),(x+.7,y+.44),(x+2.25,y),(x+w-2.25,y),
                    (x+w-.7,y+.44),(x+w-.14,y+1.5),(x+w-.14,y+h-1.4),
                    (x+w-.65,y+h-.38),(x+w-2,y+h),(x+2,y+h),
                    (x+.65,y+h-.38),(x+.14,y+h-1.4)],'bg','ink',.32)
            s.line(x+1.4,y+1.35,x+w-1.4,y+1.35,.17,'dim')
            s.line(x+.88,y+1.9,x+.88,y+h-1.65,.18,'dim')
            s.line(x+w-.88,y+1.9,x+w-.88,y+h-1.65,.18,'dim')


def innenansicht(s):
    """Gemeinsames Motiv auf Blatt und Website, ohne eingebettetes Fremdbild."""
    _ostfenster(s)
    s.rect(36,81,224,51.2,'bg','ink',.44)
    s.rect(36,81,224,1.4,'soft','ink',.25)
    s.rect(36,94,224,1.3,'soft','ink',.25)
    s.rect(36,95.3,112,37,'shade','ink',.27)
    s.rect(228,95.3,32,37,'shade','ink',.27)
    s.circle(230.1,97.6,.54,'bg','ink',.22)
    s.line(242,95.3,242,132,.18,'soft')
    s.rect(148,130.3,80,1.9,'shade','ink',.32)
    for x in (148,187.4,226.8):
        s.rect(x,95.3,1.2,35,'shade','ink',.23)
    for y in (106.2,118.3):
        s.rect(149.2,y,77.6,1.1,'soft','ink',.24)
    _buecher(s,44,124,94)
    _buecher(s,124.4,239.7,94,4)
    _buecher(s,149.4,187.2,106.2,1)
    _buecher(s,188.9,226.4,106.2,7)
    _buecher(s,149.4,187.2,118.3,3)
    _buecher(s,149.4,178.9,130.3,serie=True)
    _buecher(s,179.1,187.2,130.3)
    _buecher(s,203,207.6,130.3,4)
    for x,y,n in ((191,118.3,5),(209,118.3,4),(189.6,130.3,2)):
        for i in range(n):
            links=x+(.2,.8,0)[i%3]
            w=(12,11,12.4,10.9)[i%4]
            s.rect(links,y-2,w,1.96,'shade' if i%2 else 'dim','ink',.2)
            s.line(links+1,y-1,links+w-1,y-1,.21,'bg')
            y-=2.02
    _sofa(s)
    # Kamin am südlichen Bildrand, angedeutetes Mauerwerk und vorspringender Herd.
    s.rect(250,91,21,28.2,'bg','soft',.32)
    for i in range(10):
        y=91+2.8*i
        s.line(250,y,271,y,.18,'dim')
        for x in (252+4*i%8,260+4*i%8,268+4*i%8):
            if x<271:s.line(x,y,x,y+2.8,.16,'dim')
    s.rect(243,36.4,28,54.6,'shade','ink',.49)
    s.rect(220,118.3,51,13.9,'shade','ink',.44)
    s.line(220,120.4,271,120.4,.31)
    for x in range(224,271,8):
        s.line(x,118.3,x,120.4,.2,'dim')
    s.line(25,132.2,271,132.2,.58)
    for x,d in ((28,28),(61,85),(151,72),(231,40)):
        s.line(x,134.1,x+d,134.1,.23,'dim')
    for x,d in ((41,60),(123,31),(161,20),(199,67)):
        s.line(x,138.8,x+d,138.8,.14,'dim')


def modellansicht(s,parts):
    """Ansicht der hinteren Reihe in y=29. Bei 1:25 misst eine Noppe 16 mm."""
    for p in parts:
        if p['group']!='shelf' or not p['y']<=29<p['y']+p['d']:continue
        x=36+16*(26-p['x']-p['w'])
        y=224-6.4*(p['z']+p['h']-FLOOR)
        w,h=16*p['w'],6.4*p['h']
        if p['color']==LEATHER:
            s.rect(x,y,w,h,'bg','ink',.36)
        elif p['color']==WOOD:
            s.rect(x,y,w,h,'shade','ink',.36)
        else:
            s.rect(x,y,w,h,'soft','ink',.36)
            s.rect(x+.42,y+.42,w-.84,h-.84,'none','bg',.16)
    s.rect(36,172.8,224,51.2,'none','ink',.52)
