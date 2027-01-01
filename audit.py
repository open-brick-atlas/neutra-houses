"""Kollisions-, Verbund- und Stücklistenprüfung auf dem Noppenraster.

x und y zählen Noppen, z zählt Plattenlagen ab dem Sockel. Jeder Quader
belegt [x,x+w) × [y,y+d) × [z,z+h). Nur eine genoppte Oberseite (top)
greift in das darüberliegende Teil. Die Prüfung setzt ein durchgängiges
Aufnahmeraster an der Unterseite voraus. Sie modelliert weder Klemmkräfte
noch Durchbiegung, Montagereihenfolge oder die Innengeometrie von Formteilen.
"""
import csv
import io
from collections import Counter


def read_inventory(csv_text):
    if not isinstance(csv_text, str):
        raise ValueError("CSV-Text fehlt")
    rows = csv.reader(io.StringIO(csv_text, newline=""), strict=True)
    counts = Counter()
    try:
        if next(rows, []) != ["id", "color", "count"]:
            raise ValueError("CSV-Kopf muss id,color,count sein")
        for row in rows:
            if (len(row) != 3 or not row[0].strip()
                    or not all(v.isascii() and v.isdecimal() for v in row[1:])
                    or int(row[2]) <= 0):
                raise ValueError(f"CSV-Zeile {rows.line_num} ungültig")
            key = row[0], int(row[1])
            if key in counts:
                raise ValueError(f"Doppelte Stücklistenzeile für {key}")
            counts[key] = int(row[2])
    except csv.Error as error:
        raise ValueError(f"CSV-Zeile {rows.line_num}: {error}") from error
    return counts


def check(parts, csv_text):
    """Gibt Kennzahlen zurück, bei Verletzung einer Prüfregel folgt ValueError."""
    if not isinstance(parts, (list, tuple)) or not parts:
        raise ValueError("Leeres oder ungültiges Modell")
    cells = {}
    expected = Counter()
    for i, p in enumerate(parts):
        if (not isinstance(p, dict)
                or not all(isinstance(p.get(k), str) and p[k].strip() for k in ("id", "group"))
                or type(p.get("top")) is not bool
                or any(type(p.get(k)) is not int for k in ("x", "y", "z", "w", "d", "h", "color"))
                or min(p["w"], p["d"], p["h"]) <= 0 or min(p["z"], p["color"]) < 0):
            raise ValueError(f"Ungültiges Teil {i}: {p}")
        expected[p["id"], p["color"]] += 1
        for x in range(p["x"], p["x"] + p["w"]):
            for y in range(p["y"], p["y"] + p["d"]):
                for z in range(p["z"], p["z"] + p["h"]):
                    pos = x, y, z
                    if pos in cells:
                        raise ValueError(f"Kollision {pos}: Teile {cells[pos]} und {i}")
                    cells[pos] = i

    actual = read_inventory(csv_text)
    if expected != actual:
        raise ValueError(f"Stückliste: fehlt {dict(expected-actual)}, zu viel {dict(actual-expected)}")

    base = next((i for i, p in enumerate(parts) if p["z"] == 0), None)
    if base is None:
        raise ValueError("Kein Teil auf z=0")
    graph = [set() for _ in parts]
    below, above = Counter(), Counter()
    contacts = {}
    for (x, y, z), upper in cells.items():
        if z != parts[upper]["z"]:
            continue
        lower = cells.get((x, y, z - 1))
        if lower is None or not parts[lower]["top"]:
            continue
        contacts[x, y, z] = lower, upper
        graph[lower].add(upper)
        graph[upper].add(lower)
        below[upper] += 1
        above[lower] += 1

    # Auch getrennte Fundamentinseln müssen über reale Kontakte verbunden sein.
    seen, stack = {base}, [base]
    while stack:
        for other in graph[stack.pop()] - seen:
            stack.append(other)
            seen.add(other)
    if len(seen) != len(parts):
        i = min(set(range(len(parts))) - seen)
        raise ValueError(f"{len(parts)-len(seen)} Teile ohne Verbund mit Teil {base}, z. B. {i}: {parts[i]}")

    # Jede Noppenkante einer unteren Fuge genau einmal, nur bei Kontakten
    # auf beiden Seiten. Gleiches Oberteil überbrückt die Fuge.
    bridged = coincident = 0
    for (x, y, z), (lower, upper) in contacts.items():
        for pos in ((x+1, y, z), (x, y+1, z)):
            other = contacts.get(pos)
            if other is not None and lower != other[0]:
                if upper == other[1]:
                    bridged += 1
                else:
                    coincident += 1
    return dict(parts=len(parts), bom_lines=len(actual), components=1,
                connections=sum(map(len, graph)) // 2, contacts=len(contacts),
                hanging=sum(p["z"] > 0 and not below[i] for i, p in enumerate(parts)),
                single_stud=sum(below[i] + above[i] == 1 for i in seen),
                single_stud_below=sum(n == 1 for n in below.values()),
                bridged_joints=bridged, coincident_joints=coincident)


def lift_interface(fixed, roof, level, pads, clearance=1):
    """Check a horizontal split after check() on the combined model.

    The minimum z of the moving assembly defines the bottom of the swept
    volume. Include the apertures in a conservative clearance envelope.
    Studs intended to release at the interface are counted separately.
    """
    def footprint(p):
        return {(x, y) for x in range(p['x'], p['x'] + p['w'])
                       for y in range(p['y'], p['y'] + p['d'])}

    if not roof or min(p['z'] for p in roof) != level:
        raise ValueError('Falsche Trennebene')
    projection = set().union(*(footprint(p) for p in roof))
    envelope = {(x+dx, y+dy) for x, y in projection
                for dx in range(-clearance, clearance+1)
                for dy in range(-clearance, clearance+1)}
    for p in fixed:
        if p['z'] + p['h'] > level and footprint(p) & envelope:
            raise ValueError(f'Hubweg blockiert oder Reserve unterschritten: {p}')

    support = {xy: p for p in fixed if p['z'] + p['h'] == level for xy in footprint(p)}
    plates = [footprint(p) for p in roof if p['z'] == level]
    bearing = [len(cells & support.keys()) for cells in plates]
    if min(bearing) < 2:
        raise ValueError('Dachplatte mit weniger als zwei Auflagefeldern')
    face = set().union(*plates)
    engaged = {xy for xy in face if xy in support and support[xy]['top']}
    if engaged != pads:
        raise ValueError(f'Abweichende Haltepunkte: {sorted(engaged ^ pads)}')
    return dict(level=level, clearance=clearance, studs=len(engaged),
                bearing_cells=sum(bearing), min_bearing=min(bearing),
                resting_only=sum(not cells & engaged for cells in plates),
                lower_plates=len(plates))
