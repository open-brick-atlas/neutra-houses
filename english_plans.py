"""English lettering on the original drawing geometry.

Run python3 english_plans.py for the SVGs, add --pdf for the A3 set.
Each line in the title block has a fixed baseline. Translate complete
paragraphs as a unit, keeping the same number of lines. An unmapped
caption raises an error instead of silently publishing German lettering.
"""
import os
import re
import sys
from xml.etree import ElementTree as ET

import fassaden
import plaene

ROOT = plaene.ROOT
PDF = 'Cytron-House-Plans-A3.pdf'
NAMES = [name.replace('.svg', '-en.svg') for name in plaene.NAMES]
SVG = '{http://www.w3.org/2000/svg}'
DESC = 'Open Brick Atlas · Original drawing based on the 1:50 model. Print at 100% on A3 paper.'

# German source strings double as keys, so a change to the original needs
# review even if the new captions are the same length.
LABELS = {
    'OPEN BRICK ATLAS     /     ARCHITEKTUR     +     KALIFORNIEN':
        'OPEN BRICK ATLAS     /     ARCHITECTURE     +     CALIFORNIA',
    'QUELLEN    /    DIREKTLINKS': 'SOURCES    /    DIRECT LINKS',
    'EIGENZEICHNUNG    /    2026': 'ORIGINAL DRAWING    /    2026',
    'Rekonstruktion nach dem 1:50-Modell.': 'Reconstruction based on the 1:50 model.',
    'Maße in Metern aus dem Modellraster.': 'Dimensions in metres from the model grid.',
    'Für den Modellbau. Kein Bestandsaufmaß.': 'For model building. Site dimensions are unverified.',
    'A3    /    DRUCK 100 %': 'A3    /    PRINT AT 100%',
    'KONTROLLSTRECKE   100 mm     /     A3  QUER': 'CHECK BAR   100 mm     /     A3  LANDSCAPE',

    # A–01
    'Grundriss': 'Floor plan',
    'KAMIN   /   A–06': 'HEARTH   /   A–06',
    'REGAL   /   A–05': 'SHELF   /   A–05',
    'SCHLAFEN': 'BEDROOM',
    'BAD 1': 'BATH 1',
    'BAD 2': 'BATH 2',
    'ATELIER': 'STUDIO',
    'WOHNEN': 'LIVING',
    'ESSEN': 'DINING',
    'KÜCHE': 'KITCHEN',
    'HWR': 'UTILITY',
    'TERRASSE': 'TERRACE',
    'EINGANG': 'ENTRY',
    'ZUFAHRT': 'DRIVE',
    'WESTGARTEN': 'WEST GARDEN',
    'OSTGARTEN': 'EAST GARDEN',
    'Grundriss in 1,12 m Höhe': 'Plan at 1.12 m above floor level',
    'Der Wohnraum verbindet den Schlaftrakt im Süden': 'The living room links the bedroom wing to the south',
    'mit Küche und Carport im Norden. Die Terrasse': 'with the kitchen and carport to the north. The terrace',
    'liegt oben im Blatt, der Eingang unten.': 'is at the top of the plan and the entrance at the bottom.',
    'Norden zeigt wie auf Blatt 47 nach rechts.': 'North is to the right, as on page 47.',
    'Leseschlüssel': 'Key',
    'Vollton zeigt geschnittene Wände, Doppellinien Glas.': 'Solid walls mark the cut. Double lines indicate glass.',
    'Dunkle Striche im Vollton markieren Fenster über': 'Dark dashes in solid walls show windows above',
    'dem Schnitt. Hell gestrichelt ist der Dachrand.': 'the cut. Light dashes trace the edge of the roof.',
    'HWR steht für Hauswirtschaftsraum. Möbel sind': 'Utility denotes the laundry room. The furniture is',
    'schematisch. Die Schnitte A und B folgen auf A–04.': 'schematic. See A–04 for sections A and B.',
    'Außenrahmen mit Carport': 'Overall dimensions including carport',
    'Bauantrag  67 Fuß × 56 Fuß 5 Zoll.': 'Building permit application    67 ft × 56 ft 5 in.',
    'Gerastert  20,40 × 17,20 m ohne Dachüberstand.': 'Model grid    20.40 × 17.20 m excluding overhangs.',
    'Stadt Los Angeles · Gesamtplan, Bl. 47': 'City of Los Angeles · Overall plan, p. 47',
    'Schlaftrakt und Atelier, Bl. 48': 'Bedroom wing and studio, p. 48',
    'Wohntrakt und Küche, Bl. 49': 'Living area and kitchen, p. 49',

    # A–02
    'Dach und Garten': 'Roof and garden',
    'SÜDFLÜGEL': 'SOUTH WING',
    'WOHNBEREICH': 'LIVING AREA',
    'BACH': 'CREEK',
    'Dachaufsicht': 'Roof plan',
    '01   Oberlicht über dem westlichen Bad': '01   Skylight over the west bathroom',
    '02   Oberlicht über dem östlichen Bad': '02   Skylight over the east bathroom',
    '03   Oberlicht über der Küche': '03   Skylight over the kitchen',
    '04   Schornstein am Wohnraum': '04   Living room chimney',
    'Garten und Zugang': 'Garden and approach',
    '05   Platane vor dem Eingang': '05   Sycamore at the entrance',
    '06   Fußbrücke aus Holz': '06   Wooden footbridge',
    'Der Weg zur Haustür knickt am Baum ab.': 'The path to the front door turns at the tree.',
    'Die Zufahrt zum offenen Carport liegt nördlich.': 'The driveway leads to the open carport to the north.',
    'Ausschnitt': 'Site detail',
    'Striche zeigen die Baukörper unter dem Dach.': 'Dashes trace the outline of the house below the roof.',
    'Bach und Pflanzen sind frei gesetzte Modellteile.': 'The creek and planting are illustrative.',
    'Stadt Los Angeles · Lageplan, Bl. 47': 'City of Los Angeles · Site plan, p. 47',
    'Beschreibung des Zugangs, Bl. 39': 'Description of the approach, p. 39',
    'Neutra Institute · Haus und Garten': 'Neutra Institute · House and garden',

    # A–03
    'West und Ost': 'West and east',
    'WESTANSICHT': 'WEST ELEVATION',
    'GARTEN   /   NORDEN LINKS': 'GARDEN   /   NORTH TO THE LEFT',
    'Küche': 'Kitchen',
    'Balkenköpfe': 'Beam ends',
    'Schornstein': 'Chimney',
    'Badoberlichter': 'Bathroom skylights',
    'OSTANSICHT': 'EAST ELEVATION',
    'EINGANG   /   NORDEN RECHTS': 'ENTRANCE   /   NORTH TO THE RIGHT',
    'Atelier': 'Studio',
    'Wohnraum': 'Living room',
    'Eingang': 'Entrance',
    'Küchenoberlicht': 'Kitchen skylight',
    '01    Westansicht': '01    West elevation',
    'Links liegt die Küche mit 0,96 m hoher Brüstung.': 'At left, the kitchen sill is 0.96 m above the floor.',
    'Zur Terrasse reicht das Glas bis zum Boden.': 'The glazing facing the terrace reaches the floor.',
    'Fünf Balkenköpfe treten vor den Dachrand.': 'Five beams project beyond the roof edge.',
    'Rechts liegen die Fenster des Schlafzimmers.': 'The bedroom windows are on the right.',
    '02    Ostansicht': '02    East elevation',
    'Vom Atelier zum Wohnraum steigt die Brüstung': 'The sill rises from 0.96 m in the studio to 1.28 m',
    'von 0,96 m auf 1,28 m. Das Fensterband reicht': 'in the living room. The ribbon window extends',
    'bis zur Eingangstür. Seine sieben Felder folgen': 'to the front door. Its seven divisions reflect',
    'der Teilung der Modellpaneele.': 'the width of the panels in the model.',
    'Darstellung': 'Drawing conventions',
    'Höhen ab Fußboden im Modell. Bäume frei ergänzt.': 'Heights refer to the model floor. Trees are illustrative.',
    'Fotovergleich mit Bild 10 (West) und 11 (Ost).': 'Compare photographs 10 (west) and 11 (east).',
    'Stadt Los Angeles · Beschreibung, Bl. 3': 'City of Los Angeles · Description, p. 3',
    'Neutra Institute · Galerie, Bilder 10 und 11': 'Neutra Institute · Gallery, photographs 10 and 11',

    # A–04
    'Schnitte A und B': 'Sections A and B',
    'TERRASSE  /  WOHNRAUM  /  EINGANG': 'TERRACE  /  LIVING ROOM  /  ENTRANCE',
    'Terrasse': 'Terrace',
    'Tisch': 'Table',
    'Zugang': 'Approach',
    'Regal': 'Shelf',
    'SCHLAFZIMMER  /  BÄDER  /  ATELIER': 'BEDROOM  /  BATHROOMS  /  STUDIO',
    'Bad 1': 'Bath 1',
    'Oberlicht': 'Skylight',
    'Bad 2': 'Bath 2',
    'A    Vom Garten zum Eingang': 'A    From the garden to the entrance',
    'Die Schnittlinie verläuft zwischen zwei Trägern.': 'The section runs between two beams. West is to',
    'Westen liegt links. Hinter der hohen Verglasung': 'the left. A table and sofa sit behind the full-height',
    'stehen Tisch und Sofa. Über dem Regal beginnt': 'glazing. Above the bookcase, the east ribbon',
    'das östliche Fensterband in 1,28 m Höhe.': 'window starts 1.28 m above the floor.',
    'B    Licht von oben': 'B    Light from above',
    'Die Schnittebene trifft beide Oberlichter. Unter': 'The section cuts through both skylights. The space',
    'den transparenten Platten bleibt das Raster frei.': 'below the clear plates remains open. Both openings',
    'Die Öffnungen liegen im Modell jeweils eine': 'are one stud further south than in the first version',
    'Noppe südlich der ersten Rekonstruktion.': 'of the model.',
    'Höhenannahme': 'Assumed height',
    'Vom Fußboden bis zur Dachhaut sind 20 Lagen': 'The model uses 20 plate courses from floor to roof.',
    'angesetzt. Mobiliar und Aufbauten sind vereinfacht.': 'Furniture and rooftop details are simplified.',
    'Stadt Los Angeles · Schlaftrakt, Bl. 48': 'City of Los Angeles · Bedroom wing, p. 48',
    'Bauantrag von 1960 · Feld 10, Bl. 54': '1960 building permit application · Field 10, p. 54',

    # A–05
    'Innenansicht · Bücherregal': 'Interior · Bookcase',
    '01    Blick nach Osten': '01    Looking east',
    'NORDEN LINKS    /    STUDIE NACH BILD 03    /    OHNE MASSSTAB':
        'NORTH AT LEFT    /    STUDY AFTER PHOTO 03    /    NOT TO SCALE',
    '02    Einbau im Modell': '02    Built-in bookcase in the model',
    '14 NOPPEN    /    8 LAGEN    /    1 : 25': '14 STUDS    /    8 PLATE COURSES    /    1 : 25',
    'LEHNE': 'BACKREST',
    'VIER REIHEN': 'FOUR ROWS',
    'ABSCHLUSS': 'END PANEL',
    '01    Vom Sofa zum Kamin': '01    From sofa to fireplace',
    'Eine Reihe Bücher läuft hinter dem Ledersofa': 'One row of books runs behind the leather sofa.',
    'weiter. Rechts davon reichen drei weitere Reihen': 'To the right, three more rows extend down to the',
    'bis zum Boden. Im zweiten Fach von unten liegen': 'floor. On the second shelf up, two stacks of books',
    'zwei Stapel neben den stehenden Büchern.': 'lie beside the upright volumes.',
    'Die Buchrücken sind frei gezeichnet.': 'The individual spines are illustrative.',
    '02    Lage für Lage': '02    Course by course',
    'Die Ansicht zeigt die Teile in der hinteren Reihe,': 'The elevation shows the rear row of parts with',
    'ohne Sitzfläche. Helle Felder fassen Bücher zu': 'the seat removed. Light areas represent groups',
    'Gruppen zusammen. Die dünnen Fachböden des': 'of books. A single plate course stands for each',
    'Vorbilds sind im Modell je eine Plattenlage stark.': 'of the thin shelves in the original.',
    'Annahmen': 'Model assumptions',
    'Die Länge folgt dem Fensterband. Die Regaltiefe': 'The bookcase runs the length of the ribbon window.',
    'von einer Noppe entspricht im Raster 0,40 m.': 'Its depth of one stud represents 0.40 m at full scale.',
    'Neutra Institute · Shulman Photo Archive, Bild 03': 'Neutra Institute · Shulman Photo Archive, photo 03',
    'Stadt Los Angeles · Familienbericht, Bl. 35': 'City of Los Angeles · Family account, p. 35',

    # A–06
    'Kamin und Schränke': 'Fireplace and cabinets',
    '01    Blick nach Süden': '01    Looking south',
    'OSTEN LINKS    /    STUDIE NACH BILD 02 UND 03    /    OHNE MASSSTAB':
        'EAST AT LEFT    /    STUDY AFTER PHOTOS 02 AND 03    /    NOT TO SCALE',
    '02    Vorderansicht im Modell': '02    Front elevation in the model',
    '03    Schnitt C–C': '03    Section C–C',
    'SCHRÄNKE': 'CABINETS',
    'je 2 Noppen breit': '2 studs wide each',
    '01    Vom Regal zur Feuerstelle': '01    From bookcase to hearth',
    'Links stößt das Regal an die Schränke. Eine': 'On the left, the bookcase meets the cabinets.',
    'schmale Platte mit sichtbaren Fugen verbindet': 'A narrow ledge with visible joints runs in front',
    'die Schrankfront mit dem offenen Gaskamin.': 'of the cabinets up to the open gas fireplace.',
    'Schmuck und Wandbild sind frei angedeutet.': 'The ornaments and artwork are illustrative.',
    '02    Kaminfront': '02    Fireplace elevation',
    'Die beiden Schrankfelder reichen bis zur': 'The tops of both cabinets align with the bottom',
    'Unterkante der Haube. Diese Höhe von 0,96 m': 'edge of the hood. This height of 0.96 m translates',
    'entspricht im Modell sechs Plattenlagen.': 'to six plate courses in the model.',
    'Die Schränke bleiben im Modell geschlossen.': 'The model shows the cabinets closed.',
    '03    Blick nach Westen': '03    Looking west',
    'Die Platte ragt eine Noppe über den Sockel': 'The ledge projects one stud beyond the plinth.',
    'hinaus. Die Haube endet über der Sockelkante.': 'The front of the hood aligns with the plinth edge.',
    'Neutra Institute · Kamin, Bild 02': 'Neutra Institute · Fireplace, photo 02',
    'Neutra Institute · Regal, Bild 03': 'Neutra Institute · Bookcase, photo 03',

    # A–07
    'Schrankwand': 'Cabinet divider',
    '01    Blick nach Norden': '01    Looking north',
    'WESTEN LINKS    /    STUDIE NACH BILD 04 UND 05    /    OHNE MASSSTAB':
        'WEST AT LEFT    /    STUDY AFTER PHOTOS 04 AND 05    /    NOT TO SCALE',
    '02    Vom Esszimmer': '02    From the dining room',
    '03    Von der Küche': '03    From the kitchen',
    '01    Zwischen zwei Räumen': '01    Between two rooms',
    'Links am Fenster bleibt der Blick in die Küche': 'On the left, the view into the kitchen stays open',
    'frei. Unter den drei Holzfeldern öffnet sich': 'beside the window. A serving hatch opens above',
    'eine Durchreiche über der dunklen Arbeitsplatte.': 'the dark counter beneath three wood panels.',
    'Tisch, Stuhl und Geschirr sind frei gezeichnet.': 'The table, chair and crockery are illustrative.',
    '02    Esszimmerseite': '02    Dining room side',
    'Die Ansicht unten zeigt die Holzfront im': 'The lower drawing shows the wooden front on',
    'Modellraster. Die Fugen folgen den Bauteilen.': 'the model grid. The joints follow the individual',
    'Rechts neben der Schrankwand führt der Weg': 'bricks. The passage to the right of the cabinet',
    'in die Küche.': 'leads into the kitchen.',
    '03    Küchenseite': '03    Kitchen side',
    'Die Familie beschreibt Schiebetüren aus': 'The family recalls sliding doors of glass-like',
    'glasähnlichem Kunststoff. Im Modell bleiben sie fest.': 'plastic. In the model the panels are fixed.',
    'Neutra Institute · Wohnraum, Bild 04': 'Neutra Institute · Living room, photo 04',
    'Neutra Institute · Esszimmer, Bild 05': 'Neutra Institute · Dining room, photo 05',
    'Neutra Institute · Küche, Bild 07': 'Neutra Institute · Kitchen, photo 07',

    'FENSTER': 'WINDOW',
    'im Westen': 'to the west',
    'GESCHIRR': 'DISHES',
    'Rundplatten': 'Round plates',
    'SCHIEBETÜR': 'SLIDING DOOR',
    'fest im Modell': 'fixed in the model',

    # Window comparisons
    'Fotostudie': 'Photo study',
    'Drei Achsfelder · schmal und breit': 'Three bays · narrow and wide panes',
    'Erster Entwurf': 'First model',
    'Drei Paneele · Holzstreifen vor der Tür': 'Three panels · wood strip by the door',
    'Heutiges Modell': 'Current model',
    'Sieben Paneele · Fenster bis zur Tür': 'Seven panels · glazing up to the door',
    'OST  /  WOHNEN': 'EAST  /  LIVING',
    'Tür': 'Door',
}

UNCHANGED = {
    'CARPORT', 'Sofa', 'N', 'A', 'B', 'C', 'A – A', 'B – B',
    'CH   /   01', 'LOS ANGELES     /     1961', 'Cytron House', 'Richard J. Neutra',
    '2249 North Benedict Canyon Drive', 'Julius Shulman · Getty, Job 3679, 1964',
}


def translate(text):
    if text in UNCHANGED or re.fullmatch(r'A–\d+|1 : \d+', text):
        return text
    if re.fullmatch(r'(?:[±+]|≈ )?\d+(?:,\d+)?(?: m| %)?', text):
        return text.replace(',', '.').replace(' %', '%')
    if text.startswith('ZEICHNUNG    /    '):
        return text.replace('ZEICHNUNG', 'DRAWING')
    return LABELS[text]


class EnglishSheet(plaene.Sheet):
    def __init__(self, source):
        super().__init__(source.index, source.scale)
        self.title = translate(source.title)
        self.items = []
        for tag, p, fill, value, size, style in source.items:
            if tag == 'text':
                # The kitchen aisle in the plan is only 12 mm wide.
                if value == 'KÜCHE':
                    size = 2.15
                value = translate(value)
            self.items.append((tag, p, fill, value, size, style))
        self.links = [(i, x, y, translate(label), url) for i, x, y, label, url in source.links]

    def svg(self, view=None, description=DESC):
        return super().svg(view, description).replace('<svg ', '<svg lang="en" ', 1)


def sheets():
    return [EnglishSheet(sheet) for sheet in plaene.sheets()]


def comparisons():
    data, parts = fassaden.read('fotopunkte.json'), fassaden.read('cytron.json')['parts']
    for key in ('foto', 'alt', 'neu'):
        diagram = ET.fromstring(fassaden.diagram(key, data, parts))
        diagram.set('lang', 'en')
        texts = list(diagram.iter(SVG+'text'))
        for label in texts:
            label.text = translate(label.text)
        diagram.find(SVG+'title').text = 'Cytron House · East window · ' + texts[0].text
        diagram.find(SVG+'desc').text = (
            f'{texts[-2].text}. The sill is at {texts[2].text} of the wall height. '
            'The dashed line shows the photographic estimate. The shaded band indicates '
            'how the result varies with the choice of reference points.'
        )
        ET.register_namespace('', SVG[1:-1])
        yield f'ost-{key}-en.svg', ET.tostring(diagram, encoding='unicode') + '\n'


if __name__ == '__main__':
    drawings = sheets()
    for name, sheet in zip(NAMES, drawings, strict=True):
        (ROOT / name).write_bytes(sheet.svg().encode())
    for name, data in comparisons():
        (ROOT / name).write_bytes(data.encode())
    if '--pdf' in sys.argv:
        from reportlab import rl_config
        os.environ.setdefault('SOURCE_DATE_EPOCH', '1798675200')
        rl_config.useA85 = False
        plaene.pdf(drawings, ROOT / PDF, title='Cytron House | Model drawings',
                   subject='Drawings based on the 1:50 model. A3 landscape, print at 100%.')
