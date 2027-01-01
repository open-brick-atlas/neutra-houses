"""Kemper interiors. Each step adds the actual pieces used in the full model.

Coordinates follow build.House. The hearth follows UCLA 828/4. Furniture follows restoration photos.
One horizontal stud corresponds to 40 cm and one vertical plate to 16 cm.
"""

WHITE, ASH, SLATE, WOOD, GLASS, LEAF = 15, 28, 72, 70, 47, 378
PHOTOS = 'https://neutra-gesellschaft.de/wp-content/uploads/2023/01/'
LIVING = PHOTOS + 'Haus-Kemper_mor_739.png'
KITCHEN = PHOTOS + 'Haus-Kemper_ur_832.png'


def furnish(model):
    """Add the fitted units before tiling the ceiling over the hearth."""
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

    # The 1967 photograph records a low projecting fire bed and a pale
    # box hood, open below. The adjacent cabinet follows the restored room.
    begin('panelling', ['Kamin und Schrankwand', 'Fireplace and cabinetry'], [
        'Die Aufnahme von 1967 zeigt die helle Haube über der auskragenden '
        'Feuerstelle. Der Grundriss der Neutra-Gesellschaft gibt die Lage vor. '
        'Der niedrige Schrank daneben folgt dem restaurierten Zustand. '
        'Die Höhe der Feueröffnung ist im Modell geschätzt.',
        'The 1967 photograph shows a pale hood over a projecting hearth. '
        'The Neutra-Gesellschaft plan guides its placement. The low cabinet '
        'beside it follows the restored room. The opening height is an estimate.'],
        'https://digital.library.ucla.edu/catalog/ark:/21198/zz00091tkw',
        'UCLA · 1179 · 828/4 · 1967', 'south')
    b(35, 34, 3, 10, 2, 1, ASH)
    step('Zurückgesetzter Sockel', 'Recessed base')
    b(34, 34, 4, 4, 2, 1, WHITE)
    b(38, 34, 4, 1, 2, 1, WHITE)
    b(39, 34, 4, 6, 1, 3, WOOD)
    b(39, 35, 4, 6, 1, 1, SLATE)
    step('Auskragung und Schrankfuß', 'Hearth projection and cabinet plinth')
    for x in range(34, 39):
        b(x, 34, 5, 1, 3, 1, SLATE)
    for x in (39, 41, 43):
        b(x, 35, 5, 2, 1, 3, WOOD)
    step('Dunkle Feuerplatte und drei Fronten', 'Dark hearth and three cabinet doors')
    b(35, 34, 6, 4, 1, 3, SLATE)
    b(36, 35, 6, 2, 1, 1, WOOD)
    b(39, 35, 8, 6, 1, 1, SLATE)
    b(39, 34, 7, 6, 1, 3, WOOD)
    step('Feuerrückwand und Deckplatte', 'Fireback and cabinet top')
    for x in (35, 37):
        b(x, 34, 9, 2, 3, 1, WHITE)
    b(39, 35, 9, 2, 1, 1, WHITE)
    b(43, 35, 9, 1, 1, 3, GLASS)
    step('Haubenansatz und Glas', 'Hood soffit and glass')
    b(35, 34, 10, 4, 2, 6, WHITE)
    for x in range(35, 39):
        b(x, 36, 10, 1, 1, 6, WHITE)
    for z in (10, 13):
        b(39, 34, z, 2, 1, 3, WOOD)
        b(41, 34, z, 4, 1, 3, WOOD)
    step('Helle Haube und Holzfelder', 'Pale hood and timber panels')
    b(35, 34, 16, 4, 2, 5, WHITE)
    for x in range(35, 39):
        b(x, 36, 16, 1, 1, 5, WHITE)
    b(39, 34, 16, 6, 1, 5, WHITE)
    step('Haube und Fries bis zur Decke', 'Hood and frieze to the ceiling')
    return details
