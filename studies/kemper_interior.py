"""Kemper interiors. Each step adds the actual pieces used in the full model.

Coordinates follow build.House. Furniture is based on post-restoration photos.
One horizontal stud corresponds to 40 cm and one vertical plate to 16 cm.
"""

WHITE, ASH, SLATE, WOOD, GLASS, LEAF = 15, 28, 72, 70, 47, 378
PHOTOS = 'https://neutra-gesellschaft.de/wp-content/uploads/2023/01/'
LIVING = PHOTOS + 'Haus-Kemper_mor_739.png'
KITCHEN = PHOTOS + 'Haus-Kemper_ur_832.png'


def furnish(model):
    """Replace six schematic blocks with connected, separately viewable modules."""
    # The original placeholders participate in the slab layout. Replace after
    # the roof is tiled, preserving the bearing line at (32:38, 34, 20).
    proxy = type(model)()
    for box in ((48, 17, 3, 6, 2, 5), (48, 21, 3, 2, 6, 5),
                (32, 34, 3, 6, 1, 17), (31, 42, 3, 7, 1, 3),
                (40, 40, 3, 2, 6, 3), (33, 45, 3, 5, 2, 2)):
        proxy.box(*box, WOOD)
    for part in proxy.parts:
        model.parts.remove(part)

    details = []
    b = model.box

    def begin(slug, title, description, source, credit, front):
        details.append(dict(id=slug, title=title, description=description,
                            source=source, credit=credit, front=front,
                            steps=[], labels=[]))

    def tile(x, y, z, w, d, colour):
        assert sorted((w, d)) in ([2, 2], [2, 4])
        model.parts.append([x, y, z, w, d, 1, colour,
                            '3068b' if w == d else 87079, 0])

    start = len(model.parts)

    def step(de, en):
        nonlocal start
        details[-1]['steps'].append(model.parts[start:])
        details[-1]['labels'].append([de, en])
        start = len(model.parts)

    # Kitchen facing the court. Two parallel runs frame the breakfast seat.
    begin('kitchen', ['Küche am Hof', 'Courtyard kitchen'], [
        'Am Fenster liegt die Spüle, gegenüber die Kochinsel. Eine gepolsterte Bank '
        'schließt die Gasse ab. Das Foto zeigt die restaurierte Küche. Die Längen '
        'und die Lage der Geräte sind im Modell geschätzt.',
        'The sink faces the window across from the cooking island. An upholstered '
        'bench closes the aisle. The photograph shows the restored kitchen. Run '
        'lengths and appliance positions are estimates.'],
        KITCHEN, 'Neutra-Gesellschaft · Haus Kemper', 'south')
    b(47, 18, 3, 8, 8, 1, WHITE)
    step('Boden unter beiden Zeilen', 'Floor beneath both runs')
    b(53, 18, 4, 2, 8, 1, ASH)
    b(47, 20, 4, 2, 6, 1, ASH)
    b(48, 18, 4, 5, 2, 1, ASH)
    step('Sockel und Bankfuß', 'Plinths and bench base')
    for y in (18, 20, 22, 24):
        b(53, y, 5, 2, 2, 3, ASH)
        if y != 18:
            b(47, y, 5, 2, 2, 3, ASH)
    step('Unterschränke in hellem Holz', 'Light timber base cabinets')
    b(48, 18, 5, 5, 2, 1, ASH)
    b(48, 19, 6, 5, 1, 1, SLATE)
    b(48, 18, 6, 5, 1, 3, SLATE)
    b(51, 19, 7, 1, 1, 1, WHITE)
    step('Sitzbank und Rückenpolster', 'Bench and upholstered back')
    tile(53, 18, 8, 2, 4, WHITE)
    b(53, 22, 8, 1, 1, 1, WHITE)
    b(54, 22, 8, 1, 4, 1, WHITE)
    b(53, 23, 8, 1, 2, 1, SLATE)
    b(53, 25, 8, 1, 1, 1, WHITE)
    step('Arbeitsfläche mit Spülbecken', 'Worktop and sink')
    tile(47, 20, 8, 2, 2, WHITE)
    tile(47, 22, 8, 2, 2, SLATE)
    tile(47, 24, 8, 2, 2, WHITE)
    step('Kochfeld zwischen zwei Ablagen', 'Hob between two work surfaces')
    b(54, 23, 9, 1, 1, 1, SLATE)
    b(53, 23, 10, 2, 1, 1, SLATE)
    step('Armatur über dem Fensterbecken', 'Tap over the sink')

    # Sofa along the garden glazing. The 12 × 6 floor plate allows the
    # freestanding table and console to be lifted out with the sofa.
    begin('sofa', ['Sitzecke am Garten', 'Garden seating'], [
        'Hinter dem hellen Ecksofa läuft eine Holzkonsole entlang der Glasfront. '
        'Die Aufnahme nach der Restaurierung zeigt darauf Bücher und eine Pflanze. '
        'Das Modell fasst die Polster zu größeren Feldern zusammen.',
        'A timber console runs behind the pale corner sofa along the glazing. '
        'The photograph after restoration shows books and a plant on top. '
        'The model groups the cushions into larger sections.'],
        LIVING, 'Neutra-Gesellschaft · Haus Kemper', 'north')
    b(29, 43, 3, 12, 6, 1, WHITE)
    step('Boden am Gartenfenster', 'Floor by the garden window')
    b(29, 45, 4, 12, 3, 1, ASH)
    b(29, 43, 4, 3, 2, 1, ASH)
    b(33, 43, 4, 6, 2, 1, LEAF)
    step('Winkelförmiger Sockel und Teppich', 'Corner base and rug')
    for x in (30, 32, 34, 36, 38):
        tile(x, 45, 5, 2, 2, WHITE)
    tile(30, 43, 5, 2, 2, WHITE)
    step('Sitzpolster über Eck', 'Seat cushions around the corner')
    b(29, 47, 5, 12, 1, 3, WHITE)
    b(29, 43, 5, 1, 4, 3, WHITE)
    b(40, 45, 5, 1, 2, 2, WHITE)
    step('Lehne und Armstütze', 'Back and armrest')
    b(29, 48, 4, 12, 1, 3, WOOD)
    b(29, 48, 7, 12, 1, 1, ASH)
    step('Konsole an der Verglasung', 'Console beside the glazing')
    for x in (34, 37):
        b(x, 43, 5, 1, 2, 1, SLATE)
    for x in (34, 36):
        b(x, 43, 6, 2, 2, 1, GLASS)
    step('Niedriger Tisch mit Glasplatten', 'Low table with glass panels')
    b(32, 48, 8, 2, 1, 1, WHITE)
    b(37, 48, 8, 1, 1, 1, SLATE)
    b(37, 48, 9, 2, 1, 1, LEAF)
    step('Buch und Pflanze', 'Book and plant')

    # The wall panel carries the original roof at z=20. The sideboard front
    # projects by one stud. A dark horizontal band represents the worktop.
    begin('panelling', ['Schrankwand im Wohnraum', 'Living room cabinetry'], [
        'Dunkle Wandfelder stehen unter einem hellen Abschluss. Davor sitzt ein '
        'niedriger Schrank mit dunkler Deckplatte. Das Foto belegt die Gliederung, '
        'die Schrankbreite von sechs Noppen ist eine Modellannahme.',
        'Dark wall panels meet a pale strip above. A low cabinet with a dark top '
        'stands in front. The photograph documents this arrangement. The six-stud '
        'cabinet width is an estimate.'],
        'https://www.schueco.com/resource/blob/2506468/5a1770aefc833c8b3b505d4455877471/Profile_26.pdf?domain=il#page=28',
        'Frank Peterschroeder · Schüco Profile 26 · 28', 'south')
    b(32, 34, 3, 6, 2, 1, ASH)
    step('Gemeinsamer Sockel', 'Shared base')
    b(32, 34, 4, 6, 1, 3, WOOD)
    b(32, 35, 4, 6, 1, 1, SLATE)
    step('Rückwand und Schattenfuge', 'Back and shadow line')
    for x in (32, 34, 36):
        b(x, 35, 5, 2, 1, 3, WOOD)
    step('Drei Schrankfelder', 'Three cabinet bays')
    b(32, 35, 8, 6, 1, 1, SLATE)
    b(32, 34, 7, 6, 1, 3, WOOD)
    step('Durchlaufende Deckplatte', 'Continuous cabinet top')
    b(32, 35, 9, 2, 1, 1, WHITE)
    b(36, 35, 9, 1, 1, 3, GLASS)
    step('Helle Objekte und Glas', 'Pale objects and glass')
    for z in (10, 13):
        b(32, 34, z, 2, 1, 3, WOOD)
        b(34, 34, z, 4, 1, 3, WOOD)
    step('Holzfelder bis zum Fries', 'Timber panels up to the frieze')
    b(32, 34, 16, 6, 1, 4, WHITE)
    step('Heller Fries unter der Decke', 'Pale frieze below the ceiling')
    return details
