"""Generate the two bilingual monographs and their static downloads.

From the project root run python3 -m studies.projects after studies/build.py.
For PDF regeneration see studies.print_folio.
"""
import hashlib
import json
from html import escape
from pathlib import Path
from . import build, sheets, detail_sheet, exports, validation, measure, terrain_sheet

ROOT=Path(__file__).resolve().parents[1]
WEB='https://open-brick-atlas.github.io/neutra-houses/'
GIT='https://github.com/open-brick-atlas/neutra-houses'
UCLA='https://www.library.ucla.edu/collections/explore/neutra-richard-and-dion-papers/'
HABS='https://www.loc.gov/item/ca0236/'
UCSB='https://oac.cdlib.org/findaid/ark:/13030/c8wd41b4'
UCSB_PDF='https://cdn.calisphere.org/data/13030/b4/c8wd41b4/files/c8wd41b4.pdf#page=2'
HABS_SHEETS=[
    ('Titel und Übersichtskarte','Title and location map'),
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
UCLA_CATALOG='https://digital.library.ucla.edu/catalog/ark:/21198/'
UCLA_IMAGES={
    'kemper':[
        ('zz001ndqv1','Gartenansicht, 1967','Garden view, 1967'),
        ('zz00091t87','Von Südwesten, 1967 · Karl-Hugo Schmölz','From the southwest, 1967 · Karl-Hugo Schmölz'),
        ('zz00091tkw','Wohnraum mit Kamin, 1967','Living room with fireplace, 1967'),
        ('zz00091tqz','Schwimmhalle, 1967 · Karl-Hugo Schmölz','Indoor pool, 1967 · Karl-Hugo Schmölz')],
    'lovell':[
        ('zz001hcnj9%2Fsm04qc2d','Blatt 2 · Wohnebene, 6. April 1928','Sheet 2 · Living floor plan, 6 April 1928'),
        ('zz001h920x','Blatt 4 · Ost-, West- und Südansicht, 6. April 1928','Sheet 4 · East, west and south elevations, 6 April 1928'),
        ('zz001h9cs5','Blatt 9 · Innenansichten und Details, Juni 1928','Sheet 9 · Interior elevations and details, June 1928')],
}
LOVELL_FOLDERS=[
    ('zz0025j6rm','Studien I','Studies I'),('zz0025j7ff','Studien II','Studies II'),
    ('zz0025fk1q','Baufotos I','Construction I'),('zz0025fkdd','Baufotos II','Construction II'),
    ('zz0025h4nn','Baufotos III','Construction III')]
KEMPER_PLANS='https://neutra-gesellschaft.de/wp-content/uploads/2023/01/Grundrsiss-'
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
               ('Eine Außentreppe verbindet den Sitzplatz am Wasser mit der oberen Galerie. Im Westen zeigt das Modell die Schwimmhalle in ihrer früheren Nutzung. Am Kamin treffen zwei Zeitschichten aufeinander. Die Feuerstelle folgt einer Aufnahme von 1967, Küche und Sitzgruppe orientieren sich an Fotos nach der Restaurierung.',
                'An outdoor stair links the poolside terrace to the upper gallery. The western hall is shown in its earlier use as a swimming pool. The fireplace follows a 1967 photograph. The kitchen and seating refer to photographs taken after restoration.')],
        compare=('Vom Hof in den Garten','From the court to the garden'),
        readings=('Die Nordansicht zeigt die Schieferfläche über der Durchfahrt. Im Süden stehen helle Fensterpfosten unter dem dunklen Sturz, der über die Ecke zur Loggia auskragt. Am niedrigen Wohnflügel zeichnet eine braune Blende das Dachbecken nach.',
                  'The slate surface above the drive is visible from the north. On the south side, pale mullions stand beneath a dark lintel that extends beyond the corner towards the loggia. A brown fascia traces the roof basin on the lower living wing.'),
        notes=('Die Schnitte der Neutra-Gesellschaft zeigen drei versetzte Baukörper. Der Wohnraum ist höher als die einzelnen Geschosse des Querflügels. Die Zeichnungen zeigen eine Variante ohne Schwimmhalle. Ihre Maße lassen sich nur bedingt auf das ausgeführte Haus übertragen.',
               'Sections published by the Neutra Society show three offset volumes. The living room is taller than either storey of the cross wing. The drawings show a scheme without the pool hall. Their dimensions may differ from the finished house.'),
        floors=[('ground','Erdgeschoss','Ground floor',17),('upper','Obergeschoss','Upper floor',35)],
        buttons=[('Küche','Kitchen'),('Sitzecke','Seating'),('Kamin + Schrank','Hearth + cabinet')],
        sources=[
            ('Neutra-Gesellschaft','https://neutra-gesellschaft.de/haus-kemper/','Baugeschichte, Fotografien und Lage der Schwimmhalle','Building history, photographs and location of the pool hall'),
            ('Ann-Kathrin Speicher · TU Darmstadt, 2018','https://www.ebk.architektur.tu-darmstadt.de/lehre_ebk/auszeichnungen_ebk/stillger_preis_ebk/index.de.jsp','Vergleich der Grundrissvarianten','Comparison of design variants'),
            ('Frank Peterschroeder · Schüco Profile 26','https://www.schueco.com/resource/blob/2506468/5a1770aefc833c8b3b505d4455877471/Profile_26.pdf?domain=il#page=26','Hof und Innenräume nach der Restaurierung, S. 26–29','Court and rooms after restoration, pp. 26–29')]),
    'lovell':dict(
        title='Lovell Health House',number='03',year='1927–29',height=846,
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
        readings=('Die Unterkante des Treppenfensters steigt nach Osten in zwei Stufen an. In der Westansicht liegt der nördliche Dachrand höher als der südliche. Die Dachplatte selbst bleibt im Modell waagerecht.',
                  'The base of the stair window steps up to the east. From the west, the north parapet is higher than the south one. The roof slab itself remains horizontal in the model.'),
        notes=('Ein Achsfeld misst laut Bauaufnahme 1,562 m. Vier Noppen entsprechen 1,60 m. Beim Vergleich der Geschosse zählen die Höhen über dem südlichen Beckenweg. Der Teilkeller, die nördlichen Nebentreppen und das separate Atelier fehlen.',
               'The survey gives a 1.562 m bay. Four studs represent 1.60 m. Floor heights are measured above the south pool walk. The partial basement, northern service stairs and separate studio are omitted.'),
        floors=[('pool','Becken','Pool',23),('living','Wohnen','Living',41),('entryfloor','Eingangsebene','Entry level',59)],
        buttons=[('Kamin','Fireplace'),('Sofa','Sofa'),('Bibliothek','Library')],
        sources=[
            ('Library of Congress · HABS CA-1936',HABS,'Grundrisse, Ansichten und Schnitte, Blätter 3–8','Plans, elevations and sections, sheets 3–8'),
            ('Historic American Buildings Survey, 1969','https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca0200/ca0236/data/ca0236data.pdf#page=4','Maße, Raumfolge und Einbauten, S. 3–7','Dimensions, room sequence and fitted furniture, pp. 3–7'),
            ('UC Santa Barbara · 0000318',UCSB,'Findbuch bei OAC · FlatFile 1, 1928','OAC finding aid · FlatFile 1, 1928')])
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
 <table><caption>{t('JPG zur Ansicht · TIFF für Details, je 0,43–0,60 MB. Auf Mobilgeräten kann ein Download starten.','JPG for viewing · TIFF for detail, 0.43–0.60 MB each. Mobile devices may start a download.')}</caption>
 {''.join(rows)}</table></details>"""


def version(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def edition(name,parts,details,files,en,terrain):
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
    cores=sum(p[2]==1 and p[6]==build.SLATE for p in parts)
    base_note=t(f'In der mittleren Sockellage bilden sandgrüne Platten die sichtbare Außenkante. Die {cores} verdeckten 8 × 8-Platten sind dunkelgrau.',
                f'Sand green plates form the visible rim of the middle base layer. Its {cores} concealed 8 × 8 plates are dark bluish gray.')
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
    planames.append(t('Geländerelief','Site relief'))
    codes.append('G–01')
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
            formats=[link('https://oac.cdlib.org/findaid/static/ark:/13030/c8wd41b4',t('Druckansicht','Print view')),
                     link(UCSB_PDF,t('PDF, S. 2','PDF, p. 2'))]
            record=link('https://neutra.org/resources/#neutra_archives',t('Bestandsbeschreibung beim Neutra Institute','Collection description at the Neutra Institute'))
            extra=f"""<p>{' · '.join(formats)}</p>
 <p>{t('Die HTML- und PDF-Fassung verzeichnen 35 Blaupausen einschließlich Dubletten. Der Archivzugriff kann eingeschränkt sein.','The HTML and PDF editions list 35 blueprints including duplicates. Archive access may be restricted.')}</p>
 <p>{record}</p>"""
        elif url=='https://neutra-gesellschaft.de/haus-kemper/':
            plans=link(KEMPER_PLANS+'1_Haus-Kemper_1309.png',t('Grundrisse mit Maßstab','Plans with scale bar'))
            sections=link(KEMPER_PLANS+'2_Haus-Kemper_1309.png',t('Bemaßte Schnitte','Dimensioned sections'))
            extra=f'<p>{plans} · {sections}</p>'
        return f'<li><b>{a(credit)}</b><p>{link(url,t(de,eng))}</p>{extra}</li>'
    examples=''.join(source(*entry) for entry in d['sources'])
    images=''
    for key,de,eng in UCLA_IMAGES[name]:
        jpg=link(f'https://iiif.library.ucla.edu/iiif/2/ark%3A%2F21198%2F{key}/full/1600,/0/default.jpg',t(de,eng)+' (JPG)')
        catalog=''
        if name=='kemper':
            label=t('Katalog','Catalogue')
            catalog=f' · <a href="{UCLA_CATALOG}{key}" aria-label="{label} · {a(t(de,eng))}">{label}</a>'
        images+=f'<p class="archive-item">{jpg}{catalog}</p>'
    if name=='lovell':
        folders=' · '.join(link(UCLA_CATALOG+key,t(de,eng)) for key,de,eng in LOVELL_FOLDERS)
        images+=f"""<p>{t('Die Blattnummern und Daten stehen im Schriftfeld. Für diese drei Blätter fanden wir keinen aufrufbaren Einzelkatalogeintrag. Die Zuordnung zu Karton und Rolle bleibt offen.','Sheet numbers and dates come from the title blocks. We found no accessible individual catalogue records for these three sheets. Their boxes and rolls remain unidentified.')}</p>
 <p><b>{t('Weitere Mappen, 1927–29','Related folders, 1927–29')}</b><br>{folders}</p>
 <p>{link(GIT+'/blob/main/studies/lovell-collections.md',t('Bildvergleich und Signaturen','Image comparison and references (German)'))}</p>"""
    else:
        images+=f"""<p>{t('Die Katalogeinträge enthalten die Signaturen und Rechtehinweise. Die UCLA kennzeichnet beide Innenaufnahmen als urheberrechtlich geschützt.','Catalogue records give archival references and rights information. UCLA marks both interiors as copyrighted.')}</p>"""
    def metres(value,signed=False):
        result=(f'{value:+.2f}' if signed and abs(value)>=.005 else f'{value:.2f}').replace('-','−')
        return result if en else result.replace('.',',')
    land={id(p) for p in terrain}
    structure=[p for p in parts if id(p) not in land]
    rows=''.join(f'<tr><th scope="row">{t(*labels)}</th><td>{metres(ref)}</td>'
                 f'<td>{metres(old)}</td><td>{metres(now)}</td><td>{metres(now-ref,True)}</td></tr>'
                 for labels,ref,old,now in measure.comparison(structure,name))
    if name=='kemper':
        basis=t('Die ersten beiden Zeilen zeigen Breiten, abgelesen am 10-m-Balken der Grundrisse. Die übrigen Werte sind Höhen aus den Schnitten. Unter dem Wohnpavillon bleibt der Geländesprung vereinfacht. Für die spätere Schwimmhalle fehlen gesicherte Maße.',
                'The first two widths use the 10 m scale bar on the plans. Heights come from the sections. The change in level beneath the pavilion is simplified. Dimensions of the later pool hall remain uncertain.')
        result=t('Der Boden des oberen Querflügels liegt jetzt drei Platten tiefer. Die Gartenansicht von 1967 zeigt den auskragenden Fenstersturz, die Aufnahme von Südwesten die Pergola. Im Wohnraum sitzt die Feuerstelle unter einer hellen Haube.',
                 'The upper floor of the cross wing now sits three plates lower. The 1967 garden photograph shows the projecting lintel, the southwest view the pergola. A pale hood hangs above the living room hearth.')
    else:
        basis=t('Die Bauaufnahme von 1969 gibt die Gesamtlänge einschließlich der Vorsprünge und die Höhen über dem Beckenweg an. Der letzte Wert bezeichnet den Unterschied zwischen den beiden Dachrändern.',
                'The 1969 survey gives the overall length including projections and the heights above the pool walk. The last row compares the two roof edges.')
        result=t('Zwei Grundrisse vom 6. April 1928 tragen dieselbe Blattnummer. Die Variante mit Gästezimmern stimmt in diesem Bereich mit der späteren Bauaufnahme überein. Der Vergleich zeigt sich auch im Modell am gestuften Treppenfenster, am Badoberlicht und an der längeren Sitzbank.',
                 'Two plans dated 6 April 1928 carry the same sheet number. The guest room layout matches that part of the later survey. The revised model also shows the stepped stair window, bathroom skylight and longer built-in seat.')
    comparison_html=f"""<section id="massvergleich" class="section">
 <div class="label">02 C &nbsp; / &nbsp; {t('Maßvergleich','Dimension check')}</div>
 <h2>{t('Vom Plan zum Modell','From drawing to model')}</h2>
 <div class="audit"><div><p>{result}</p><p>{basis}</p>
 <a href="{GIT}/blob/main/studies/{name}-review.md">{t('Prüfprotokoll mit Quellen','Review with references (German)')} ↗</a></div>
 <div><table><caption>{t('Gebäudemaße in Metern','Full-scale dimensions in metres')}</caption>
 <thead><tr><th scope="col">{t('Messgröße','Dimension')}</th><th scope="col">{t('Plan','Plan')}</th>
 <th scope="col">{t('Zuvor','Before')}</th><th scope="col">{t('Jetzt','Now')}</th><th scope="col">Δ</th></tr></thead>
 <tbody>{rows}</tbody></table>
 <p class="fine">{t('Δ = heutiges Modellmaß minus Planmaß, gerundet. Vergleich mit dem Modell aus PR #14. Eine Noppe entspricht 40 cm, eine Platte 16 cm.',
 'Δ = current model minus reference, rounded. Comparison with the model in PR #14. One stud represents 40 cm, one plate 16 cm.')}</p></div></div></section>"""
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
        (t('Sockel','Base'),f'{w*8} × {depth*8} mm'),(t('Mit Sockel und Gelände','With base and terrain'),total),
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
    desc=t(f'{title} in {city}. Gartenperspektive, zehn Planblätter und ein interaktives Modell mit drei Einbauten im Maßstab 1:50.',
           f'{title} in {city}. Garden perspective, ten drawings and an interactive 1:50 model with three fitted interiors.')
    deactive=' aria-current="page"' if not en else ''
    enactive=' aria-current="page"' if en else ''
    projection='modell.webp?v='+version(ROOT/name/'modell.webp')
    if name=='kemper':
        map_view='16/51.236/7.177'
        site_title=t('Vom Nordhang auf die Wiese','From the northern bank to the meadow')
        site_text=t('Die Zufahrt fällt um zwei Platten zum Hof ab. Westlich davon liegt die Böschung am Nordrand bis zu 2,72 m über dem Hof. Vor dem Wohnraum geht die Terrasse in die flache Wiese über.',
                    'The drive drops two plates to the court. To its west, the bank along the north edge rises up to 2.72 m above the court. The living room terrace opens onto a gently sloping meadow.')
        evidence=t('Das Geländemodell DGM1 von Geobasis NRW liefert Höhen im Meterraster. Die Daten von 2020 zeigen den späteren Garten. Am Haus sind die Anschlüsse vereinfacht, auf der Wiese die Höhenunterschiede verkleinert. Der Modellnorden liegt rund 36° östlich von Gitternord.',
                   'The 2020 Geobasis NRW DGM1 grid gives ground elevations at one-metre intervals. It records the later garden. The model simplifies the edges around the house and reduces the changes in height on the lawn. Model north is about 36° east of grid north.')
    else:
        map_view='17/34.1182/-118.2878'
        site_title=t('Vom Beckenweg zum Dundee Drive','From the pool walk to Dundee Drive')
        site_text=t('Vom südlichen Beckenweg steigt das Gelände über den Patio bis zur Straße um 52 Platten an. Das sind 8,32 m im Maßstab des Hauses. Die Bauaufnahme von 1969 ergibt 8,38 m.',
                    'The ground rises 52 plates from the south pool walk past the patio to the road. This represents 8.32 m at full scale. The 1969 survey gives 8.38 m.')
        evidence=t('In zwei USGS-Laserscans fehlen am Südhang direkt vor dem Haus Bodenmesspunkte. Die Stufen folgen dort der historischen Ansicht. Der Sockel endet auf Höhe des Beckenwegs. Der Modellnorden liegt rund 25° östlich von Gitternord.',
                   'Two USGS lidar surveys lack ground returns in the strip just south of the house. The steps there follow the historic elevation drawing. The base cuts off the hillside at pool walk level. Model north is about 25° east of grid north.')
    site_html=f'''<section class="section" id="gelaende" data-count="{len(terrain)}">
 <div class="label">02 D &nbsp; / &nbsp; {t('Gelände','Terrain')}</div>
 <h2>{site_title}</h2>
 <div class="comparison"><figure><a class="interiorSheet" href="{plate(9)}"><img loading="lazy" src="{plate(9)}" width="1200" height="800" alt="{t('Höhenstufen, Dachumriss und Höhenprofil','Terrain bands, roof outline and height profile')}"></a>
 <figcaption><span>G–01 · {planames[9]}</span><a href="{plate(9)}" download>SVG ↓</a></figcaption></figure>
 <div><p>{site_text}</p><p>{evidence}</p>
 <a class="download" href="?lang={lang}&amp;view=terrain#modell" id="showTerrain">{t('Gelände mit Sockel in 3D','Terrain and base in 3D')} ↓</a>
 <p class="fine">{num(len(terrain))} {t('Geländeteile im Gesamtmodell, ohne Sockel','terrain pieces in the full model, excluding the base')}</p>
 <div class="links">{download('terrain.ldr','LDraw')}{download('terrain.csv',t('Stückliste','Parts list'))}<a href="{GIT}/blob/main/studies/{name}-site.md">{t('Höhendaten und Methode','Heights and method (German)')} ↗</a></div>
 <p class="fine"><a href="https://www.openstreetmap.org/#map={map_view}">{t('Umgebung auf OpenStreetMap','Surroundings on OpenStreetMap')} ↗</a> · <a href="https://www.openstreetmap.org/copyright">{t('© OpenStreetMap-Mitwirkende','© OpenStreetMap contributors')}</a></p></div></div></section>'''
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
 <figcaption><span><b>{t('Abb.','Fig.')} 01</b>{t(*d['caption'])}</span>
 <div class="gardenChoice"><a href="{picture}" id="gardenArt" aria-current="true" data-alt="{a(t(*d['alt']))}">{t('KI-Illustration','AI illustration')}</a><a href="{projection}" id="gardenModel" data-alt="{title} · {t('Modell mit Gelände aus der Gartenperspektive','Garden view of the model with terrain')}">{t('Modellansicht','Model view')}</a></div>
 <div><a href="#gelaende">{t('Gelände','Terrain')} ↓</a><a href="#modell">{t('Modell','Model')} 1 : 50 ↓</a></div></figcaption></figure>
 <section class="pair section" id="haus"><div><div class="label">01 &nbsp; / &nbsp; {t('Das Haus','The house')}</div>
 <h2>{t(*d['headline'])}</h2><p>{t(*d['intro'][0])} <a class="ref" href="#quellen">[1]</a></p>
 <p>{t(*d['intro'][1])} <a class="ref" href="#quellen">{'[2]' if name=='lovell' else '[3]'}</a></p></div>
 <dl class="facts">{facts}</dl></section>
 <section id="plaene" class="section">
 <div class="label">02 &nbsp; / &nbsp; {t('Zeichnungen','Drawings')}</div><h2>{t('Planmappe','Plan set')}</h2>
 <div class="folio"><div class="register">
 <p>{t('Sechs Zeichnungen zum Haus, drei zu den Einbauten und ein Geländeplan. Die Maßlinien schließen den Modellsockel ein.','Six drawings of the house, three of the fittings and one terrain plan. Overall dimensions include the plinth.')}</p>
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
 {comparison_html}
 {site_html}
 <div id="einbauten"></div>{interiors}
 <section id="modell" class="section">
 <div class="label">03 &nbsp; / &nbsp; {t('Architekturstudie aus LEGO® Steinen','Architectural study in LEGO® bricks')}</div>
 <div class="modelhead"><h2>{t('Modell','Model')} 1 : 50</h2><a href="../{t('massstab','scale')}.html">{t('Maßstabsrechner','Scale calculator')} ↗</a></div>
 <noscript><img src="{plate(0)}" alt="{planames[0]}"><p>{t('Das 3D-Modell benötigt JavaScript. Alle Zeichnungen und Teilelisten bleiben verfügbar.','The 3D model requires JavaScript. All drawings and parts lists remain available.')}</p></noscript>
 <div id="stage">
  <div class="tool views">{views}</div>
  <canvas tabindex="0" aria-label="{t('Drehen durch Ziehen oder Pfeiltasten. Stein per Klick auswählen.','Drag or use arrows to rotate. Click to inspect a piece.')}"></canvas>
  <div class="tool zoom"><button id="plus" aria-label="{t('Vergrößern','Zoom in')}">+</button><button id="minus" aria-label="{t('Verkleinern','Zoom out')}">−</button><button id="home" aria-label="{t('Zurücksetzen','Reset')}">↺</button><button id="expand" aria-label="{t('Großansicht','Expand')}">⤢</button></div>
  <div class="compass"><svg width="33" height="33" viewBox="-20 -20 40 40"><circle r="19" fill="#faf9f2cc" stroke="#69847c"/><g id="north"><path d="M0 -16L5 0L-5 0Z" fill="#b44321"/><path d="M0 16L5 0H-5Z" fill="#193f39"/></g></svg><span>{t('Modell-N','Model N')}</span></div>
  <div id="measure"><span></span><b></b></div>
  <div id="detail" aria-live="polite" hidden><button id="dismiss" aria-label="{t('Schließen','Close')}">×</button><strong></strong><span></span></div>
  <div class="workbar">
   <div class="controls" id="houseTools"><button id="roof">{t('Dach','Roof')}</button><button id="studs">{t('Noppen','Studs')}</button><button id="inside">{t('Einbauten','Built-ins')}</button><button id="terrain">{t('Gelände','Terrain')}</button><button id="plants">{t('Grünflächen','Lawn')}</button><button id="rooms">{t('Räume','Rooms')}</button>
   <label>{t('Höhe','Height')} <input type="range" id="cut" min="1"></label></div>
   <div class="controls" id="floorTools">{''.join(control(k,t(de,eng)) for k,de,eng,_ in d['floors'])}{control('terrain',t('Nur Gelände','Terrain only'))}</div>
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
 <p>{t('LDraw enthält alle Teile in ihrer Position. Die MPD-Datei gliedert Haus, Dach, Gelände und Einbauten. Die Stückliste zählt jedes Teil einmal.','LDraw contains every piece in its position. The MPD separates the house, roof, terrain and fittings. The inventory counts each piece once.')}</p>
 <p>{base_note} <a href="{GIT}/blob/main/studies/plinth.md">{t('Teilewahl und Verbund','Parts and connections (German)')} ↗</a></p>
 <div class="links">{download(name+'.ldr','LDraw')}{download(name+'.mpd','MPD')}{download(name+'.csv',t('Stückliste','Inventory'))}{download('model.json','JSON')}</div></article></div></section>
 <section class="section" id="quellen"><div class="label">04 &nbsp; / &nbsp; {t('Nachweise','References')}</div>
 <h2>{t('Quellen und Bildnachweis','Sources and credits')}</h2><div class="pair"><ol class="sources">{examples}
 <li id="ucla"><b>UCLA · Richard and Dion Neutra Papers</b>
 <p>{link(UCLA,t('Bestand 1179 und Zugang','Collection 1179 and access'))} · {link(GIT+'/blob/main/studies/archive.md',t('Findbuch und Signaturen','Finding aid and references'))}</p>
 {images}</li></ol>
 <article class="credit"><h3>{t('Was die Zeichnungen zeigen','Reading the drawings')}</h3>
 <p>{t('Die KI-Illustration folgt der Gartenansicht des Modells. Vegetation, Materialien, Licht und bauliche Einzelheiten sind frei interpretiert. Für die Lage der Steine sind die direkt aus den Modelldaten erzeugte Ansicht und die Planblätter maßgeblich.','The AI illustration follows the garden view of the model. Planting, materials, lighting and architectural details are interpretations. The model view and drawings use the actual brick positions.')}</p>
 <p>{t('Die überarbeiteten Modellpläne nutzen die hier verlinkten Archivquellen. Die Bilddateien bleiben bei den Sammlungen.','The revised model drawings reflect the archive comparisons. Images remain with the collections.')}</p>
 <div class="links"><a href="{picture}" download>{t('Gartenperspektive','Garden view')} ↓</a><a href="{projection}" download>{t('Modellansicht','Model view')} ↓</a><a href="{GIT}/tree/main/studies">{t('Zeichnungscode','Drawing code')} ↗</a></div></article></div></section>
 <p class="fine notice">{t('LEGO® ist eine Marke der LEGO Gruppe. Diese unabhängige Studie wurde von der LEGO Gruppe weder unterstützt noch autorisiert.','LEGO® is a trademark of the LEGO Group, which does not sponsor or endorse this independent study.')}</p>
</main><footer><span>Open Brick Atlas · 2027</span><a href="#anfang">{t('Nach oben','Top')} ↑</a></footer>
<script defer src="{asset('studies/renderer.js')}"></script>
<script defer src="{local('model.js')}"></script>
<script defer src="{asset('studies/project.js')}"></script>
</body></html>
"""


def generate(name):
    details=[]
    terrain=[]
    study_seat=[]
    parts=build.lovell(details,study_seat,terrain=terrain) if name=='lovell' else build.kemper(details,terrain=terrain)
    files=exports.outputs(name,parts,details,terrain=terrain)
    data=dict(name=name,parts=parts,terrain=build.terrain_indices(parts,terrain),details=details,studySeat=study_seat,levels=DATA[name]['floors'],
              rooms=[sheets.MARKS[name][i] for i in range(len(DATA[name]['floors']))])
    files['model.json']=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    files['model.js']=b'const atlasModel='+files['model.json']+b';\n'
    for en in (False,True):
        ext='-en.svg' if en else '.svg'
        files['g01'+ext]=terrain_sheet.draw(name,parts,terrain,en).encode()
        for i in range(6):
            files[f'a0{i+1}'+ext]=sheets.draw(parts,name,i,en).encode()
        if name=='kemper':
            files['north'+ext]=sheets.draw(parts,name,3,en,north=True).encode()
        for i,det in enumerate(details,1):
            files[f'i0{i}'+ext]=detail_sheet.draw(det,name,i,en).encode()
        files['en.html' if en else 'index.html']=edition(name,parts,details,files,en,terrain).encode()
    return files


if __name__=='__main__':
    for name in DATA:
        for path,body in generate(name).items():
            (ROOT/name/path).write_bytes(body)
