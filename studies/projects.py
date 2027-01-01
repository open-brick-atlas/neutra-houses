"""Generate the two bilingual monographs and their static downloads.

From the project root run python3 -m studies.projects after studies/build.py.
For PDF regeneration see studies.print_folio.
"""
import hashlib
import json
from html import escape
from pathlib import Path
from . import build, sheets, detail_sheet, exports, validation

ROOT=Path(__file__).resolve().parents[1]
WEB='https://open-brick-atlas.github.io/neutra-houses/'
GIT='https://github.com/open-brick-atlas/neutra-houses'
UCLA='https://www.library.ucla.edu/collections/explore/neutra-richard-and-dion-papers/'
HABS='https://www.loc.gov/item/ca0236/'
UCSB='https://cdn.calisphere.org/data/13030/b4/c8wd41b4/files/c8wd41b4.pdf#page=2'
HABS_SHEETS=[
    ('Titel und Lageplan','Title and site plan'),
    ('Isometrie von Südwesten','Isometric view from the southwest'),
    ('Beckenebene','Pool level'),
    ('Wohnebene','Living level'),
    ('Eingangsebene','Entry level'),
    ('Süd- und Ostansicht','South and east elevations'),
    ('Nord- und Westansicht','North and west elevations'),
    ('Schnitte','Sections'),
    ('Garage und Atelier','Garage and studio'),
]
# IIIF image identifiers from UCLA's digitized Neutra Papers, collection 1179.
UCLA_IMAGES={
    'kemper':[
        ('zz001ndqv1','Gartenansicht, 1967','Garden view, 1967'),
        ('zz00091tkw','Wohnraum mit Kamin','Living room with fireplace'),
        ('zz00091tqz','Schwimmhalle','Indoor pool')],
    'lovell':[
        ('zz001hcnj9%2Fsm04qc2d','Grundriss der Wohnebene','Living floor plan'),
        ('zz001h9cs5','Innenansichten und Details','Interior elevations and details'),
        ('zz001h920x','Ost-, West- und Südansicht','East, west and south elevations')],
}
DATA={
    'kemper':dict(
        title='Haus Kemper',number='02',year='1961–67',height=846,
        city=('Wuppertal-Ronsdorf','Wuppertal-Ronsdorf, Germany'),
        label=('Wohnhäuser in Europa','European houses'),
        alt=('Haus Kemper vom Garten mit der verglasten Wohnhalle links und der tiefen Loggia über dem Carport rechts.',
             'Haus Kemper from the garden with the glazed living hall on the left and the deep loggia over the carport on the right.'),
        caption=('Gartenseite mit Loggia und Wohnpavillon','Garden elevation with loggia and living pavilion'),
        headline=('Zwei Gesichter eines Hauses','Two faces of a house'),
        intro=[('Vom Hof aus sieht man zuerst die geschlossene Schieferwand über dem Carport. Geht man darunter hindurch, öffnet sich die andere Seite des Hauses. Ein Fensterband zieht sich bis zur Loggia, die Decke des Wohnraums reicht über die Glasfront in den Garten.',
                'From the court, a solid slate wall rises above the carport. Walk beneath it and the other face of the house opens up. A ribbon of windows runs to the loggia. The living room ceiling continues beyond the glass into the garden.'),
               ('Eine Außentreppe verbindet den Sitzplatz am Wasser mit der oberen Galerie. Im Westen zeigt das Modell die Schwimmhalle in ihrer früheren Nutzung. Die Küche, die Sitzecke und die Schrankwand orientieren sich an Fotografien nach der Restaurierung.',
                'An outdoor stair links the poolside terrace to the upper gallery. The western hall is shown in its earlier use as a swimming pool. The kitchen, seating and cabinetry take their cues from photographs after restoration.')],
        compare=('Vom Hof in den Garten','From the court to the garden'),
        readings=('Die Nordansicht zeigt die Schieferfläche über der Durchfahrt. Auf der Südseite enden die Holzpfosten am Rand der Loggia. Am niedrigen Wohnflügel zeichnet eine braune Blende das Dachbecken nach.',
                  'The slate surface above the drive is visible from the north. On the south, timber mullions stop at the loggia. A brown fascia traces the roof basin on the lower living wing.'),
        notes=('Die Maße der Flügel sind geschätzt. Auf der undatierten Planvariante im Darmstädter Vergleich misst das obere Fensterband rund 60 Bildpunkte. Mit dem gewählten Faktor von 0,46 Noppen je Bildpunkt ergibt das 27,6 Noppen. Im Modell sind es 28. Ein bemaßter Ausführungsplan zur Kalibrierung fehlt.',
               'Wing dimensions are estimates. On the undated variant in the Darmstadt comparison the upper window band spans about 60 pixels. Our assumed scale of 0.46 studs per pixel gives 27.6 studs, rounded to 28. A dimensioned working drawing is still needed for calibration.'),
        floors=[('ground','Erdgeschoss','Ground floor',17),('upper','Obergeschoss','Upper floor',36)],
        buttons=[('Küche','Kitchen'),('Sitzecke','Seating'),('Schrank','Cabinet')],
        sources=[
            ('Neutra-Gesellschaft','https://neutra-gesellschaft.de/haus-kemper/','Baugeschichte, Fotografien und Lage der Schwimmhalle','Building history, photographs and location of the pool hall'),
            ('Ann-Kathrin Speicher · TU Darmstadt, 2018','https://www.ebk.architektur.tu-darmstadt.de/lehre_ebk/auszeichnungen_ebk/stillger_preis_ebk/index.de.jsp','Vergleich der Grundrissvarianten','Comparison of design variants'),
            ('Frank Peterschroeder · Schüco Profile 26','https://www.schueco.com/resource/blob/2506468/5a1770aefc833c8b3b505d4455877471/Profile_26.pdf?domain=il#page=26','Hof und Innenräume nach der Restaurierung, S. 26–29','Court and rooms after restoration, pp. 26–29')]),
    'lovell':dict(
        title='Lovell Health House',number='03',year='1927–29',height=845,
        city=('Los Angeles, Kalifornien','Los Angeles, California'),
        label=('Kalifornische Wohnhäuser','California houses'),
        alt=('Lovell Health House am Hang mit auskragender Schlafebene, zweigeschossiger Treppenverglasung und Schwimmbecken.',
             'Lovell Health House on the slope, with a projecting sleeping floor, double-height stair window and pool.'),
        caption=('Blick von Südwesten über die Poolterrasse','Looking northeast from the pool terrace'),
        headline=('Der Weg durchs Haus beginnt oben','The way in starts at the top'),
        intro=[('Die Straße liegt auf Höhe der Schlafräume. Vom Eingang geht es hinter dem hohen Südfenster hinab zum Wohnraum. Dort trifft der Blick auf ein Paar fest eingebauter Möbel. Das Sofa an der Nordwand steht dem Kamin gegenüber.',
                'The street meets the house at bedroom level. From the entrance, stairs behind the tall south window descend to the living room. A built-in sofa along the north wall faces the fireplace.'),
               ('Die nächste Treppe führt zur Terrasse Belle Vue. Ein Teil des Beckens liegt im Schatten des Hauses. Darüber springt das Wohngeschoss um ein Feld zurück. Der Vorsprung der Schlafebene wird erst vom Garten aus ganz sichtbar.',
                'The next stair leads to the Belle Vue terrace. Part of the pool lies in the shadow of the house. The living level steps back by one bay. From the garden the projection of the sleeping floor becomes clear.')],
        compare=('Ein Geschoss tritt zurück','One floor steps back'),
        readings=('An der Südseite verbindet die hohe Verglasung den Eingang mit der Wohnebene. Von Westen erkennt man die unterschiedlichen Tiefen der Geschosse. Die zusätzlichen Stützen unter der Terrasse gehören zur Modellkonstruktion.',
                  'On the south, double-height glass connects the entrance and living levels. The west view reveals the different floor depths. Additional supports below the terrace belong to the model.'),
        notes=('Das Achsmaß der Bauaufnahme beträgt 1,562 m. Vier Noppen entsprechen 1,60 m. Über dem südlichen Beckenweg liegen die Wohn- und Eingangsebene bei 24 und 44 Platten, die Attika bei 67. Der Teilkeller, die nördlichen Nebentreppen und das separate Atelier fehlen.',
               'The survey gives a 1.562 m bay. Four studs represent 1.60 m. The living and entry floors sit 24 and 44 plates above the south pool walk and the parapet reaches 67. The partial basement, northern service stairs and separate studio are omitted.'),
        floors=[('pool','Becken','Pool',23),('living','Wohnen','Living',41),('entryfloor','Eingangsebene','Entry level',59)],
        buttons=[('Kamin','Fireplace'),('Sofa','Sofa'),('Bibliothek','Library')],
        sources=[
            ('Library of Congress · HABS CA-1936',HABS,'Grundrisse, Ansichten und Schnitte, Blätter 3–8','Plans, elevations and sections, sheets 3–8'),
            ('Historic American Buildings Survey, 1969','https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/data/ca0236data.pdf#page=4','Maße, Raumfolge und Einbauten, S. 3–7','Dimensions, room sequence and fitted furniture, pp. 3–7'),
            ('UC Santa Barbara · 0000318',UCSB,'Verzeichnis der Blaupausen von 1928 (PDF, S. 2)','Inventory of the 1928 blueprints (PDF, p. 2)')])
}


def habs_scans(t):
    base='https://tile.loc.gov/storage-services'
    folder='pnp/habshaer/ca/ca0200/ca0236/sheet'
    rows=[]
    for i,labels in enumerate(HABS_SHEETS,1):
        title=t(*labels)
        label=f'{t("Blatt","Sheet")} {i} · {title}'
        jpg=f'{base}/service/{folder}/{i:05}v.jpg'
        tif=f'{base}/master/{folder}/{i:05}a.tif'
        rows.append(f'<tr><th scope="row">{i:02} · {title}</th>'
                    f'<td><a href="{jpg}" aria-label="{label} · JPG">JPG</a></td>'
                    f'<td><a href="{tif}" aria-label="{label} · TIFF">TIFF</a></td></tr>')
    return f"""<details class="scans" id="habs">
 <summary>{t('Bauaufnahme 1969 · Alle neun Blätter direkt öffnen','1969 survey · Direct links to all nine sheets')}</summary>
 <table><caption>{t('JPG für die Ansicht, TIFF für Details','JPG for viewing, TIFF for detail')}</caption>
 {''.join(rows)}</table></details>"""


def version(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def edition(name,parts,details,files,en):
    d=DATA[name]
    def t(de,english):
        return english if en else de
    def a(s):
        return escape(s,quote=True)
    def asset(path):
        return '../'+path+'?v='+version(ROOT/path)
    def local(path):
        return path+'?v='+hashlib.sha256(files[path]).hexdigest()[:12]
    def link(url,label):
        return f'<a href="{a(url)}">{a(label)}</a>'
    def download(path,label):
        return f'<a href="{local(path)}" download>{a(label)} ↓</a>'
    def num(value):
        return f'{value:,}' if en else f'{value:,}'.replace(',','.')
    def fact(key,value):
        return f'<div><dt>{key}</dt><dd>{value}</dd></div>'
    lang=t('de','en')
    home=WEB+name+'/'
    title=d['title']
    city=t(*d['city'])
    year=d['year']
    other='lovell' if name=='kemper' else 'kemper'
    second=DATA[other]
    entry=t('index.html?lang=de','en.html?lang=en')
    w,depth,height=(max(p[k]+p[k+3] for p in parts) for k in range(3))
    total=num(len(parts))
    pairs=len({(p[6],p[7]) for p in parts})
    steps=sum(len(det['steps']) for det in details)
    fittings=sum(len(s) for det in details for s in det['steps'])
    menu=[('haus','Haus','House'),('plaene','Pläne','Drawings'),('fassaden','Fassaden','Elevations'),
          ('einbauten','Einbauten','Built-ins'),('modell','3D-Modell','3D model'),('quellen','Quellen','Sources')]
    nav=''.join(link('#'+key,t(de,eng)) for key,de,eng in menu)
    brand=(ROOT/'index.html').read_text(encoding='utf8').split('<header>')[1].split('<nav')[0].strip()
    pdf=t('plaene.pdf','plans.pdf')
    pdf+='?v='+version(ROOT/name/pdf)
    planames=[text.split('|')[en] for text in sheets.TITLES[name]+sheets.VIEWS]+[det['title'][en] for det in details]
    codes=['A–0'+str(i+1) for i in range(6)]+['I–0'+str(i+1) for i in range(3)]
    def plate(i):
        return local(codes[i].lower().replace('–','')+('-en' if en else '')+'.svg')
    current=' aria-current="true"'
    choices=''.join(f'<a href="{plate(i)}"{current if i==0 else ""}><span>{codes[i]}</span><b>{a(text)}</b></a>' for i,text in enumerate(planames))
    def control(view,label):
        return f'<button data-view="{view}" aria-pressed="false">{label}</button>'
    views=''.join(control(k,t(de,eng)) for k,de,eng in [
        ('garden','Garten','Garden'),('entry','Eingang','Entrance'),('plan','Grundriss','Plan'),
        ('base','Sockel','Base'),('lift','Dachhub','Roof lift'),('south','Süd','South'),('west','West','West')])
    interiors=''
    for i,det in enumerate(details):
        slug=det['id']
        views+=control(slug,t(*d['buttons'][i]))
        text=a(det['title'][en])
        desc=a(det['description'][en])
        href=plate(i+6)
        dims=[max(p[k]+p[k+3] for p in sum(det['steps'],[]))-min(p[k] for p in sum(det['steps'],[])) for k in range(3)]
        n=sum(map(len,det['steps']))
        m=len(det['steps'])
        interiors+=f"""
 <section id="{slug}" class="section fitting">
  <div class="label">{codes[i+6]} &nbsp; / &nbsp; {t('Innenausbau','Built-in furniture')}</div>
  <h2>{text}</h2>
  <div class="comparison">
   <figure><a class="interiorSheet" href="{href}"><img width="1200" height="800" loading="lazy" src="{href}" alt="{text} · {t('Axonometrie und Ansichten','Axonometric and elevations')}"></a>
   <figcaption><span>{codes[i+6]} · {text}</span><a href="{href}" download>SVG ↓</a></figcaption></figure>
   <div><p>{desc}</p>
   <dl class="facts">{fact(t('Grundfläche','Footprint'),f"{dims[0]} × {dims[1]} "+t('Noppen','studs'))}{fact(t('Höhe','Height'),str(dims[2])+t(' Platten',' plates'))}{fact(t('Teile im Hausmodell','Pieces in the house'),n)}</dl>
   <p><a class="download" href="?lang={lang}&amp;view={slug}&amp;step=1#modell" data-focus="{slug}">{m} {t('Bauschritte in 3D','steps in 3D')} <span>↓</span></a></p>
   <div class="links">{download(slug+'.ldr','LDraw')}{download(slug+'.csv',t('Stückliste','Parts list'))}<a href="?lang={lang}&amp;view={slug}&amp;context=1#modell" data-locate="{slug}">{t('Lage im Haus','Locate in house')}</a></div>
   <p class="fine">{t('Vorlage','Reference')} · {link(det['source'],det['credit'])}</p></div>
  </div>
 </section>"""
    def source(credit,url,de,eng):
        extra=''
        if url==HABS:
            extra=habs_scans(t)
        elif url==UCSB:
            directory=link('https://www.museum.ucsb.edu/search-collection/#n',t('UCSB-Verzeichnis unter N','UCSB directory under N'))
            extra=f"""<p>{directory} · {link('https://neutra.org/resources/#neutra_archives',t('Bestandsbeschreibung beim Neutra Institute','Collection description at the Neutra Institute'))}</p>
 <p>{t('Das Findbuch verzeichnet 35 Blaupausen einschließlich Dubletten. Die beiden weiteren Links führen zu Bestandsnachweisen.','The finding aid lists 35 blueprints including duplicates. The two additional links lead to collection records.')}</p>"""
        return f'<li><b>{a(credit)}</b><p>{link(url,t(de,eng))}</p>{extra}</li>'
    examples=''.join(source(*entry) for entry in d['sources'])
    medium=t('Fotografien','Photographs') if name=='kemper' else t('Zeichnungen von 1928','Drawings from 1928')
    images=' · '.join(link(f'https://iiif.library.ucla.edu/iiif/2/ark%3A%2F21198%2F{key}/full/1600,/0/default.jpg',t(de,eng))
                      for key,de,eng in UCLA_IMAGES[name])
    labels=[t('Süden','South'),t('Westen','West'),t('Norden','North')]
    alts=[(3,labels[0]),(4,labels[1]),(5,t('Schnitt','Section'))]
    if name=='kemper':
        alts=[(9,labels[2]),*alts[:2]]
    def elevation(i):
        return local('north'+('-en' if en else '')+'.svg') if i==9 else plate(i)
    tabs=''.join(f'<a href="{elevation(i)}"{current if j==0 else ""}>{text}</a>' for j,(i,text) in enumerate(alts))
    facts=''.join(fact(k,v) for k,v in [
        (t('Architekt','Architect'),'Richard J. Neutra'),(t('Ort','Location'),city),
        (t('Projektzeitraum','Project period'),year),(t('Maßstab','Scale'),'1 : 50'),
        (t('Sockel','Base'),f'{w*8} × {depth*8} mm'),(t('Teile mit Sockel','Pieces with base'),total),
        (t('Teile-Farb-Kombinationen','Part and colour pairs'),pairs)])
    roof=[p for p in parts if p[8]]
    roof_groups=validation.analyze(roof)['components']
    audit=validation.analyze(parts)
    measures=''.join(fact(k,num(v)) for k,v in [
        (t('Teile unter dem Dach','Pieces below the roof'),len(parts)-len(roof)),
        (t('Dachteile','Roof pieces'),len(roof)),
        (t('Getrennte Dachgruppen','Separate roof groups'),roof_groups),
        (t('Verbundene Teilepaare','Connected pairs of pieces'),audit['contacts']),
        (t('Überlappungen','Overlaps'),audit['overlaps']),
        (t('Teile ohne direkte Auflage','Pieces without direct support'),audit['unsupported'])])
    titleline=f'{title}, {year} · Richard J. Neutra'
    desc=t(f'{title} in {city}. Gartenperspektive, neun Planblätter und ein interaktives Modell mit drei Einbauten im Maßstab 1:50.',
           f'{title} in {city}. Garden perspective, nine drawings and an interactive 1:50 model with three fitted interiors.')
    deactive=' aria-current="page"' if not en else ''
    enactive=' aria-current="page"' if en else ''
    picture='garten.webp?v='+version(ROOT/name/'garten.webp')
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titleline} | Open Brick Atlas</title>
<meta name="description" content="{a(desc)}"><meta name="theme-color" content="#f6f3e9">
<meta property="og:title" content="{titleline}"><meta property="og:image" content="{home}{picture}">
<meta property="og:description" content="{a(desc)}"><meta property="og:type" content="website">
<link rel="alternate" hreflang="de" href="{home}?lang=de"><link rel="alternate" hreflang="en" href="{home}en.html">
<link rel="alternate" hreflang="x-default" href="{home}">
<link rel="icon" href="../favicon.svg"><link rel="apple-touch-icon" href="../apple-touch-icon.png">
<script src="{asset('language.js')}"></script>
<link rel="stylesheet" href="{asset('atlas.css')}"><link rel="stylesheet" href="{asset('studies/project.css')}">
<noscript><style>#stage,.legend,[data-focus],[data-locate],#enlarge{{display:none}}</style></noscript>
</head>
<body id="anfang" class="{name}">
<header>
 {brand}
 <nav aria-label="{t('Projekt','Project')}">{nav}</nav>
 <div class="languages" role="group" aria-label="{t('Sprache','Language')}"><a href="index.html?lang=de" data-lang="de" lang="de"{deactive}>DE</a> | <a href="en.html" data-lang="en" lang="en"{enactive}>EN</a></div>
 <a class="git" href="{GIT}">GitHub<span aria-hidden="true" class="arrow">↑</span></a>
</header>
<main>
 <div class="links other"><a href="../{entry}">01 · Cytron House</a><a href="../{other}/{entry}">{second['number']} · {second['title']}</a></div>
 <div class="intro"><div><div class="label">{t(*d['label'])} &nbsp; / &nbsp; {t('Studie','Study')} {d['number']}</div>
 <h1>{title}</h1></div><div class="byline"><b>Richard J. Neutra</b><span>{city}</span></div><span class="year">{year}</span></div>
 <figure class="garden"><img fetchpriority="high" src="{picture}" width="1860" height="{d['height']}" alt="{t(*d['alt'])}">
 <figcaption><span><b>{t('Abb.','Fig.')} 01</b>{t(*d['caption'])} · {t('KI-Illustration nach dem Modell','AI illustration based on the model')}</span>
 <div><a href="#plaene">{t('Planmappe','Plan set')} ↓</a><a href="#modell">{t('Modell','Model')} 1 : 50 ↓</a></div></figcaption></figure>
 <section class="pair section" id="haus"><div><div class="label">01 &nbsp; / &nbsp; {t('Das Haus','The house')}</div>
 <h2>{t(*d['headline'])}</h2><p>{t(*d['intro'][0])} <a class="ref" href="#quellen">[1]</a></p>
 <p>{t(*d['intro'][1])} <a class="ref" href="#quellen">{'[2]' if name=='lovell' else '[3]'}</a></p></div>
 <dl class="facts">{facts}</dl></section>
 <section id="plaene" class="section">
 <div class="label">02 &nbsp; / &nbsp; {t('Zeichnungen','Drawings')}</div><h2>{t('Planmappe','Plan set')}</h2>
 <div class="folio"><div class="register">
 <p>{t('Sechs Zeichnungen zum Haus und drei zu den Einbauten. Die Maßlinien schließen den Modellsockel ein.','Six drawings of the house and three of the fittings. Overall dimensions include the plinth.')}</p>
 <nav id="sheets" aria-label="{t('Planblatt auswählen','Select a sheet')}">{choices}</nav>
 <a class="download" href="{pdf}" download>{t('Planmappe','Plan set')} · PDF A3<span>↓</span></a></div>
 <figure class="preview"><a id="openSheet" href="{plate(0)}"><img id="sheet" width="1200" height="800" src="{plate(0)}" alt="{planames[0]}"></a>
 <figcaption><span id="sheetName" aria-live="polite">A–01 · {planames[0]}</span><div><button id="enlarge">{t('Vergrößern','Enlarge')} ⤢</button><a id="svgFile" href="{plate(0)}" download>SVG ↓</a></div></figcaption></figure></div>
 <dialog id="lightbox" aria-labelledby="boxTitle">
 <div class="bar"><strong id="boxTitle"></strong><button id="smaller" aria-label="{t('Verkleinern','Zoom out')}">−</button><button id="larger" aria-label="{t('Vergrößern','Zoom in')}">+</button><button id="closeBox" aria-label="{t('Schließen','Close')}" autofocus>×</button></div>
 <div class="scroll" tabindex="0"><img id="largeSheet" alt=""></div></dialog></section>
 <section class="section" id="fassaden"><div class="label">02 B &nbsp; / &nbsp; {t('Fassadenvergleich','Compare elevations')}</div>
 <h2>{t(*d['compare'])}</h2><div class="comparison"><figure><nav id="variants">{tabs}</nav>
 <img id="elevationDrawing" loading="lazy" width="1200" height="800" src="{elevation(alts[0][0])}" alt="{alts[0][1]}"></figure>
 <div><p>{t(*d['readings'])}</p><p>{t(*d['notes'])}</p>
 <a href="{GIT}/blob/main/studies/README.md">{t('Maßvergleich und Quellen','Measurements and sources')} ↗</a></div></div></section>
 <div id="einbauten"></div>{interiors}
 <section id="modell" class="section">
 <div class="label">03 &nbsp; / &nbsp; {t('Architekturstudie aus LEGO® Steinen','Architectural study in LEGO® bricks')}</div>
 <div class="modelhead"><h2>{t('Modell','Model')} 1 : 50</h2><a href="../{t('massstab','scale')}.html">{t('Maßstabsrechner','Scale calculator')} ↗</a></div>
 <noscript><img src="{plate(0)}" alt="{planames[0]}"><p>{t('Das 3D-Modell benötigt JavaScript. Alle Zeichnungen und Teilelisten bleiben verfügbar.','The 3D model requires JavaScript. All drawings and parts lists remain available.')}</p></noscript>
 <div id="stage">
  <div class="tool views">{views}</div>
  <canvas tabindex="0" aria-label="{t('Drehen durch Ziehen oder Pfeiltasten. Stein per Klick auswählen.','Drag or use arrows to rotate. Click to inspect a piece.')}"></canvas>
  <div class="tool zoom"><button id="plus" aria-label="{t('Vergrößern','Zoom in')}">+</button><button id="minus" aria-label="{t('Verkleinern','Zoom out')}">−</button><button id="home" aria-label="{t('Zurücksetzen','Reset')}">↺</button><button id="expand" aria-label="{t('Großansicht','Expand')}">⤢</button></div>
  <div class="compass"><svg width="33" height="33" viewBox="-20 -20 40 40"><circle r="19" fill="#faf9f2cc" stroke="#69847c"/><g id="north"><path d="M0 -16L5 0L-5 0Z" fill="#b44321"/><path d="M0 16L5 0H-5Z" fill="#193f39"/></g></svg><span>{t('Nord','North')}</span></div>
  <div id="measure"><span></span><b></b></div>
  <div id="detail" aria-live="polite" hidden><button id="dismiss" aria-label="{t('Schließen','Close')}">×</button><strong></strong><span></span></div>
  <div class="workbar">
   <div class="controls" id="houseTools"><button id="roof">{t('Dach','Roof')}</button><button id="studs">{t('Noppen','Studs')}</button><button id="inside">{t('Einbauten','Built-ins')}</button><button id="plants">{t('Grünflächen','Planting')}</button><button id="rooms">{t('Räume','Rooms')}</button>
   <label>{t('Höhe','Height')} <input type="range" id="cut" min="1"></label></div>
   <div class="controls" id="floorTools">{''.join(control(k,t(de,eng)) for k,de,eng,_ in d['floors'])}</div>
   <div class="controls" id="buildSteps" hidden><button id="context">{t('Im Haus','In place')}</button>
   <button id="prev" aria-label="{t('Zurück','Previous')}">−</button><input id="step" min="1" type="range" aria-label="{t('Bauschritt','Step')}"><button id="next" aria-label="{t('Weiter','Next')}">+</button><output id="stepTitle"></output></div>
   <div class="controls" id="roofs" hidden><button id="deck">{t('Dach allein','Roof only')}</button><button id="pads">{t('Auflager','Supports')}</button><label id="layers" hidden>{t('Dachlage','Course')} <input type="range" min="1" id="course"></label><label id="distance">{t('Hub','Lift')} <input id="lift" type="range" min="0" max="24" value="12"></label></div>
  </div>
  <div id="pins"></div>
 </div>
 <div class="legend"><span id="count" aria-live="polite"></span><span>{t('Tippen zum Aktivieren · Ziehen zum Drehen · Stein antippen für Teilenummer und Lage','Tap to activate · Drag to rotate · Tap a piece for its ID and position')}</span></div>
 <section class="study"><div>
 <div class="label">{t('Konstruktion','Construction')} &nbsp; / &nbsp; {t('Dach','Roof')}</div>
 <h2>{t('Was trägt das Dach?','What supports the roof?')}</h2>
 <p>{t('Mit dem Dachhub kannst du alle Dachgruppen gemeinsam anheben. „Auflager“ markiert die Steine unter den Dachgruppen. „Dach allein“ zeigt, wie die Lagen aufeinanderliegen.','Lift all the roof groups together. “Supports” highlights the pieces directly below the roof groups. “Roof only” lets you inspect each course in sequence.')}</p>
 <p>{t('Im Gesamtmodell bilden die Steine über ihre Noppen einen zusammenhängenden Verbund. Das abgehobene Dach zerfällt rechnerisch in mehrere Gruppen. Ob sie sich am gebauten Haus lösen lassen, ist offen.','The full model forms one connected assembly through stud contacts. In isolation the roof splits into several groups. Removing them from a physical build has yet to be tested.')}</p>
 <div class="links"><button class="link" data-roof="lift">{t('Dach anheben','Lift roof')}</button><button class="link" data-roof="pads">{t('Auflager zeigen','Show supports')}</button><button class="link" data-roof="deck">{t('Dach aufbauen','Build roof')}</button></div>
 </div><div><dl>{measures}</dl><p class="links"><a href="{GIT}/actions">{t('CI-Prüfungen','CI checks')} ↗</a></p></div></section>
 <div class="notes"><article><h2>{t('Vom Raum zum Einbau','From room to fitting')}</h2>
 <p>{t(f'Die drei Einbauten setzen sich aus {fittings} Teilen in {steps} Schritten zusammen. Sie sind in den {total} Teilen des Hauses bereits enthalten. „Im Haus“ zeigt die Lage des gewählten Einbaus farbig im Grundriss.',f'The three fittings use {fittings} pieces in {steps} steps. All of them are included in the {total} pieces of the house. “In place” highlights the selected fitting on the plan.')}</p>
 <p>{t('Die nummerierten Schritte gelten für die einzelnen Einbauten. Beim Gesamtmodell gruppiert LDraw nach Unterkante. Die Tragfähigkeit der Auskragungen und die Montagefolge des Hauses sind offen.','The numbered steps apply to individual fittings. LDraw groups the complete house by base height. The strength of cantilevers and assembly order of the house remain unverified.')}</p></article>
 <article><h2>{t('Dateien zum Modell','Model files')}</h2>
 <p>{t('LDraw enthält alle Teile in ihrer Position. Die MPD-Datei gliedert Haus, Dach und Einbauten. Die Stückliste zählt jedes Teil einmal.','LDraw contains every piece in its position. The MPD separates the house, roof and fittings. The inventory counts each piece once.')}</p>
 <div class="links">{download(name+'.ldr','LDraw')}{download(name+'.mpd','MPD')}{download(name+'.csv',t('Stückliste','Inventory'))}{download('model.json','JSON')}</div></article></div></section>
 <section class="section" id="quellen"><div class="label">04 &nbsp; / &nbsp; {t('Nachweise','References')}</div>
 <h2>{t('Quellen und Bildnachweis','Sources and credits')}</h2><div class="pair"><ol class="sources">{examples}
 <li id="ucla"><b>UCLA · Richard and Dion Neutra Papers</b>
 <p>{link(UCLA,t('Bestand 1179 und Zugang','Collection 1179 and access'))} · {link(GIT+'/blob/main/studies/archive.md',t('Findbuch und Signaturen','Finding aid and references'))}</p>
 <p><b>{medium} (JPG)</b><br>{images}</p></li></ol>
 <article class="credit"><h3>{t('Was die Zeichnungen zeigen','Reading the drawings')}</h3>
 <p>{t('Die Gartenperspektive ist eine KI-generierte Interpretation des Modells. Vegetation, Licht, Verglasung und Ausstattung sind zeichnerische Ergänzungen. Die Pläne zeigen die tatsächlichen Positionen der Steine.','The garden illustration is an AI interpretation of the model. Planting, light, glazing and furnishing are illustrative. The drawings use the actual brick positions.')}</p>
 <p>{t('Die Signaturen stammen aus dem UCLA-Findbuch. Die hier verlinkten Digitalisate kamen nach der Modellierung zum Vergleich hinzu.','The archival references come from the UCLA finding aid. We added the digitized items for comparison after building the model.')}</p>
 <div class="links"><a href="{picture}" download>{t('Gartenperspektive','Garden view')} ↓</a><a href="{GIT}/tree/main/studies">{t('Zeichnungscode','Drawing code')} ↗</a></div></article></div></section>
 <p class="fine notice">{t('LEGO® ist eine Marke der LEGO Gruppe. Diese unabhängige Studie wurde von der LEGO Gruppe weder unterstützt noch autorisiert.','LEGO® is a trademark of the LEGO Group, which does not sponsor or endorse this independent study.')}</p>
</main><footer><span>Open Brick Atlas · 2027</span><a href="#anfang">{t('Nach oben','Top')} ↑</a></footer>
<script defer src="{asset('studies/renderer.js')}"></script>
<script defer src="{local('model.js')}"></script>
<script defer src="{asset('studies/project.js')}"></script>
</body></html>
"""


def generate(name):
    details=[]
    parts=getattr(build,name)(details)
    files=exports.outputs(name,parts,details)
    data=dict(name=name,parts=parts,details=details,levels=DATA[name]['floors'],
              rooms=[sheets.MARKS[name][i] for i in range(len(DATA[name]['floors']))])
    files['model.json']=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    files['model.js']=b'const atlasModel='+files['model.json']+b';\n'
    for en in (False,True):
        ext='-en.svg' if en else '.svg'
        for i in range(6):
            files[f'a0{i+1}'+ext]=sheets.draw(parts,name,i,en).encode()
        if name=='kemper':
            files['north'+ext]=sheets.draw(parts,name,3,en,north=True).encode()
        for i,det in enumerate(details,1):
            files[f'i0{i}'+ext]=detail_sheet.draw(det,name,i,en).encode()
        files['en.html' if en else 'index.html']=edition(name,parts,details,files,en).encode()
    return files


if __name__=='__main__':
    for name in DATA:
        for path,body in generate(name).items():
            (ROOT/name/path).write_bytes(body)
