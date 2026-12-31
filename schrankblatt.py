"""A–07. Perspektivstudie der Schrankwand und zwei Projektionen der Modellteile."""

from cytron import FLOOR, WHITE, CHAR, CREAM


def _fenster(s):
    # Garten hinter dem Fensterband. In der Spiegelung lösen sich die
    # Baumkronen in kurze Linien auf, die Profile bleiben durchgehend.
    s.rect(25,36,72,108,'bg','none')
    s.line(25,98,97,96,.2,'dim')
    s.line(25,101,97,98,.18,'dim')
    for x,y,k in ((39,85,1.13),(62,86,.88),(77,81,.92),(48,83,.95),(83,80,.72)):
        s.line(x,y,x-1,98,.43,'dim')
        for side in (-1,1):
            for i in range(7):
                dx=side*(4+i%4)*k
                dy=(-2.8*i-6)*k
                x1=x+dx*.7
                y1=y+dy
                s.line(x-.3,y+5,x1,y1,.15,'dim')
                s.line(x1,y1,x+dx*1.6,y1-1.6*k,.19,'dim')
                s.line(x1,y1,x+dx*1.28,y1-4*k,.19,'dim')
                s.line(x+dx,y1-1,x+dx*1.2,y1-3.3*k,.16,'dim')
    # Senkrechte Rahmen und Oberkante des niedrigen Fensterbretts.
    for x,w in ((25,2.4),(51,2),(75,1.6),(93,2.8)):
        s.rect(x,40,w,99,'shade','soft',.29)
        s.line(x+.62,40,x+.62,139,.22)
    s.poly([(25,132),(96,110),(96,145),(25,145)],'shade','ink',.35)
    s.line(25,134,96,111.4,.25,'soft')
    for x in (29,55,78):
        for i in range(3):
            s.line(x+2*i,105,x+2*i+6,91,.16,'soft')


def _decke(s):
    # Fluchtlinien der Bretterdecke, darunter ein durchlaufender Balken.
    s.rect(25,35,246,11,'bg','none')
    for x in range(28,269,8):
        s.line(x,35,122+.84*(x-122),44,.18,'dim')
    s.rect(25,39,246,8.2,'shade','ink',.34)
    for x in (27,57,88,133,173,208,248):
        s.line(x,40.5,x+16,40.7,.14,'dim')
        s.line(x+1.5,45.1,x+14.5,44.7,.12,'dim')
    s.poly([(25,47.2),(271,47.2),(265,49.8),(31,49.8)],'bg','ink',.25)
    s.line(26,46.2,271,46.2,.22,'soft')


def _kuechenblick(s):
    # Zwischen dem ersten Schrankfeld und dem Fenster ist die kleine
    # Arbeitsnische sichtbar. Der Durchgang zur Küche liegt rechts.
    s.rect(94,47.2,137,94,'bg','soft')
    for x in range(96,229,4):
        s.line(x,48,122+.59*(x-122),65,.18,'dim')
    s.rect(106,62,107,4.4,'shade','soft')
    s.poly([(96,48),(107,66.4),(107,105),(96,111)],'shade','ink',.22)
    for x in (98,102,105.6):
        s.line(x,48+(x-96)*1.67,x,111-(x-96)*.55,.25,'soft')
    s.rect(107,66.4,22,25,'shade','soft')
    s.line(124,67,124,91,.22,'soft')
    s.line(107,91.4,129,91.4,.34)
    s.rect(107,92.4,22,11.8,'bg','soft')
    s.rect(120,98.6,2.6,2.9,'none','dim')
    s.poly([(94,111),(107,104.2),(127,104.2),(127,111)],'shade','ink')
    s.line(96,111.8,126,111.8,.4)
    for x in (109,113):
        s.rect(x,101.5,2.8,4.1,'bg','soft')
        s.rect(x+.6,100.8,1.6,.7,'soft','none')
    # Gelenkstrahler an der Rückwand.
    s.line(120,67,119,70,.45)
    s.poly([(117.6,69),(120,70.5),(117.6,75),(115.1,73.4)],'bg','ink',.3)
    s.line(115.1,72.7,117.7,74.3,.16,'dim')
    s.rect(194,64,28,58,'shade','soft')
    s.rect(194,89,28,15,'bg','soft')
    s.line(206,64,206,89,.23,'soft')
    s.line(209,104,209,122,.24,'soft')
    s.rect(194,103.3,28,1.3,'bg','soft')
    s.rect(194,120.8,28,2.3,'bg','soft')
    s.line(194,109,222,109,.23,'soft')
    s.line(205,123.1,215,143,.22,'dim')
    s.line(214,123.1,231,141,.22,'dim')
    s.rect(222,47.5,49,97,'shade','ink',.3)
    s.rect(217,47.5,5,97,'bg','ink',.3)
    s.line(223.4,48,223.4,144.5,.18,'soft')
    for x in range(225,271,4):
        s.line(x,50+x%9,x+.38,142-x%11,.11,'dim')
    s.rect(217,140.5,54,4,'bg','soft')
    s.line(196,144.5,268,144.5,.22,'soft')


def _schrank(s):
    # Die drei hellen Felder sind eine eigene Studie nach der Aufnahme.
    # Die Anzahl der Bauteilfugen im Aufriss darunter weicht davon ab.
    s.rect(126,47.2,66,53.6,'shade','ink',.46)
    for i in range(3):
        x=126+22*i
        s.line(x,47.2,x,100.8,.32)
        s.line(x+.58,48,x+.58,100.4,.14,'soft')
        for j in range(1,11):
            a=x+j*2
            t=49+(i*4+j*7)%12
            b=99-(i*7+j*3)%15
            s.line(a,t,a+.32,b,.115,'dim')
            if j in (2,7):
                for k in (0,1.0,2.0):
                    s.poly([(a+k,t+7),(a+1.5+k*.65,t+11),(a+2+k*.5,t+16),
                            (a+1.5+k*.65,t+21),(a+k,t+26)],'shade','dim',.115)
    s.rect(126,100.8,66,1.1,'bg','soft')
    # Geöffnete Durchreiche, zurückliegende Wand der Küche und östliche Wange.
    s.rect(126,101.9,33,16.3,'shade','ink',.32)
    s.rect(159,101.9,23,15.2,'bg','ink',.27)
    s.rect(159.7,103,17.1,9.3,'shade','soft')
    s.poly([(176.8,103),(182,101.9),(182,116.9),(176.8,112.3)],'bg','soft')
    s.poly([(159.7,112.3),(176.8,112.3),(182,116.9),(159.7,116.9)],'bg','soft')
    s.rect(182,101.9,10,15,'shade','ink',.3)
    for x in range(127,157,2):
        s.line(x,103+x%5,x+.12,116-x%4,.14,'dim')
    s.circle(128.6,114.3,.54,'bg','ink')
    # Unterschrank, zurückspringende Sockelzone im Anschnitt und dunkle Platte.
    s.rect(92,122,105,22.7,'shade','ink',.35)
    for x in (92,118,144,170,197):
        s.line(x,122.4,x,144.6,.26,'soft')
    s.line(92,128.1,197,128.1,.29)
    for x in (105,131,157,183.5):
        s.circle(x,125.5,.71,'bg','ink')
        s.circle(x+9.4,131.2,.69,'bg','ink')
    s.poly([(92,122),(96,116.9),(192,116.9),(197,122)],'bg','ink',.41)
    s.rect(92,122,105,1.2,'bg','ink',.36)
    s.line(96,118.4,118.4,118.4,.2,'dim')
    s.line(98,119.7,113,119.7,.21,'dim')
    s.rect(192,47.2,1.2,69.2,'bg','ink',.25)
    # Flaches Tablett.
    s.poly([(139,118.3),(162,118.3),(166,117.3),(164,119.3),
            (162,120.3),(139,120.3),(137,119.7),(135,117.3)],'shade','ink',.22)
    s.line(138,119,163,119,.19,'soft')


def _essplatz(s):
    # Tisch und gebogene Lehne überlagern die untere Schrankfront.
    s.poly([(25,138),(62,127),(111,127),(111,145),(25,145)],'shade','ink',.4)
    s.line(108.8,127,108.8,145,.31)
    s.line(27,139,61,128.6,.2,'dim')
    s.poly([(113,145),(117,139),(123,136),(134,136),(140,141),
            (140,145)],'bg','ink',.39)
    s.poly([(132,139),(132,132),(133,125),(135,123),(139,122.7),
            (143,124),(145,127),(144,132),(141,140),(139,145),
            (137,145),(137.5,143),(135,141)],'shade','ink',.5)
    s.line(140,126,140.4,133,.18,'soft')
    s.line(142.6,129,139,141,.28,'soft')
    s.line(116,142,126,140,.18,'dim')
    s.line(126,140,135,143,.18,'dim')
    # Obstschale, Kanne und zwei Tassen.
    for x,y,r in ((57,128,2.9),(63,127,3.8),(68,127,3),(60,125,2.5),(66,124,2.8)):
        s.circle(x,y,r,'shade','soft')
    s.poly([(51,127),(73,127),(71,130.3),(68,132),(57,132),(53,130.3)],'bg','ink',.31)
    s.rect(58,132,9,1.1,'shade','ink')
    s.line(53,128.3,71,128.3,.16,'soft')
    s.circle(84.8,119,4,'bg','ink',.48)
    s.poly([(76,129),(75,126),(77,119),(72,113.5),(75,113.5),(78,115),
            (78,112.3),(85,112.3),(84,119),(86,126),(85,129)],'shade','ink',.33)
    s.line(78.8,127,80.4,118,.2,'soft')
    s.line(78,111.4,85,111.4,.37)
    s.rect(80.5,110.3,1.8,1,'ink','none')
    for x,y in ((91,126),(77,134)):
        s.circle(x+7,y+1.9,1.33,'none','ink',.39)
        s.poly([(x,y),(x+6.6,y),(x+5.9,y+4.4),(x+.7,y+4.4)],'shade','ink',.31)
        s.line(x-1.7,y+4.8,x+8.9,y+4.8,.37)


def raumstudie(s):
    """Freier Blick vom Essplatz zur Küche. Westen links, Osten rechts."""
    _fenster(s)
    _decke(s)
    _kuechenblick(s)
    _schrank(s)
    _essplatz(s)


def study_svg():
    from plaene import Sheet
    s=Sheet(7,25)
    raumstudie(s)
    return s.svg('22 34 252 112','Open Brick Atlas · Studie nach Bild 04 und 05. '
                 'Drei Holzfelder über der Durchreiche zwischen Esszimmer und Küche.')


def modell(s,parts,dim):
    """Links Blick nach Norden, rechts nach Süden. Osten wechselt die Seite."""
    cabinet=[p for p in parts if p['group']=='cabinet']
    Z=lambda z:256-6.4*(z-FLOOR)
    m=lambda count,unit:f'{count*unit:.2f}'.replace('.',',')
    west=min(p['y'] for p in cabinet)
    east=max(p['y']+p['d'] for p in cabinet)
    top=max(p['z']+p['h'] for p in cabinet)
    counter=max(p['z']+p['h'] for p in cabinet if p['color']==CHAR)
    bridge=min(p['z'] for p in cabinet if p['id']=='3020')
    # Projektion entlang x. Alle Frontbauteile berühren die jeweilige
    # Außenebene. So enthält die Zeichnung keine verdeckten Fugen.
    for kitchen,left in [(False,27),(True,162)]:
        right=left+16*(east-west)
        plane=36 if kitchen else 35
        for p in cabinet:
            if not p['x']<=plane<p['x']+p['w']:continue
            y,d,z,h=(p[k] for k in ('y','d','z','h'))
            x=left+16*(east-y-d if kitchen else y-west)
            color={CREAM:'shade',CHAR:'bg',WHITE:'soft'}[p['color']]
            if p['id']=='4073':
                # Die Rundplatten besitzen einen eingezogenen Fuß.
                s.rect(x+1.6,Z(z)-1.9,12.8,1.9,'dim','ink',.2)
                s.rect(x,Z(z+h),16,6.4*h-1.9,'soft','ink',.25)
            else:
                s.rect(x,Z(z+h),16*d,6.4*h,color,'ink',.31)
        s.line(left-4,256,right+4,256,.44)
        for x in (left,right):
            s.line(x,257,x,267,.16,'dim')
        dim(s,left,right,265.5,m(east-west,.4))
    # Höhenkette von der Arbeitsplatte über die Durchreiche bis zum Abschluss.
    for z in (FLOOR,counter,bridge,top):
        s.line(124,Z(z),144 if z in (FLOOR,top) else 134,Z(z),.17,'dim')
    for lo,hi in ((FLOOR,counter),(counter,bridge),(bridge,top)):
        dim(s,Z(hi),Z(lo),132,m(hi-lo,.16),True)
    dim(s,Z(top),Z(FLOOR),143,m(top-FLOOR,.16),True)
    # Freie Öffnung über der Platte sowie Teilung des Oberschranks.
    dim(s,91,107,(Z(bridge)+Z(counter))/2+1,'0,40')
    s.line(259,Z(counter),270,Z(counter),.17,'dim')
    s.line(259,256,270,256,.17,'dim')
    dim(s,Z(counter),256,268,m(counter-FLOOR,.16),True)
    s.text(27,173,'FENSTER',3.3,mono=True,space=.2)
    s.text(27,179,'im Westen',3.08,c='soft')
    s.line(27,182,27,224,.17,'soft')
    s.line(59,221,59,224,.17,'soft')
    dim(s,27,59,213,'0,80')
    s.text(232,174,'GESCHIRR',3.3,mono=True,space=.2)
    s.text(232,180,'Rundplatten',3.08,c='soft')
    s.line(218,189,233,189,.21,'soft')
    s.line(233,189,233,183,.21,'soft')
    s.circle(218,189,.71,'bg','ink',.17)
    s.text(232,197,'SCHIEBETÜR',3.3,mono=True,space=.2)
    s.text(232,203,'fest im Modell',3.08,c='soft')
    s.line(232.8,206,232.8,215,.21,'soft')
    s.line(232.8,215,179,215,.21,'soft')
    s.line(179,215,179,211.2,.21,'soft')
    s.line(179,211.2,179,198,.21,'bg')
    s.circle(179,198,.71,'bg','ink',.17)


def schrank(s,parts):
    from plaene import dim, frame, DOSSIER
    s.text(22,28,'01    Blick nach Norden',4.5,bold=True)
    s.text(274,28,'WESTEN LINKS    /    STUDIE NACH BILD 04 UND 05    /    OHNE MASSSTAB',3.1,'end',mono=True,space=.21)
    s.line(22,31,274,31,.19,'dim')
    raumstudie(s)
    for x,label in [(22,'02    Vom Esszimmer'),(153,'03    Von der Küche')]:
        s.text(x,151.5,label,4.5,bold=True)
        s.text(x+121,151.5,'1 : 25',3.1,'end',mono=True,space=.21)
        s.line(x,154.5,x+121,154.5,.19,'dim')
    modell(s,parts,dim)
    photo='https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-{}.jpg'
    frame(s,[
      (95,'01    Zwischen zwei Räumen',[
       'Links am Fenster bleibt der Blick in die Küche',
       'frei. Unter den drei Holzfeldern öffnet sich',
       'eine Durchreiche über der dunklen Arbeitsplatte.',
       'Tisch, Stuhl und Geschirr sind frei gezeichnet.']),
      (131,'02    Esszimmerseite',[
       'Die Ansicht unten zeigt die Holzfront im',
       'Modellraster. Die Fugen folgen den Bauteilen.',
       'Rechts neben der Schrankwand führt der Weg',
       'in die Küche.']),
      (165,'03    Küchenseite',[
       'Die Familie beschreibt Schiebetüren aus',
       'glasähnlichem Kunststoff. Im Modell bleiben sie fest.'])
    ],[('Neutra Institute · Wohnraum, Bild 04',photo.format(4)),
       ('Neutra Institute · Esszimmer, Bild 05',photo.format(5)),
       ('Neutra Institute · Küche, Bild 07',photo.format(7)),
       ('Stadt Los Angeles · Familienbericht, Bl. 35',DOSSIER+'35')])
