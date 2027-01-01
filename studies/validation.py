"""Audit standard bricks, plates and tiles on an integer stud/plate grid.

Faces meeting side to side do not connect. Any shared vertical stud is an
edge, including a single stud at the end of a cantilever. This reports
topology only. It cannot certify clutch, load capacity or build sequence.
"""
from collections import Counter, defaultdict
import csv
from io import StringIO


# Independent reference, (local X studs, local Z studs, height in plates).
# Check the outer faces in https://library.ldraw.org/library/official/parts/<id>.dat
# 3023.dat is an official alias of 3023b.dat with the identity transform.
DIMENSIONS = {
    3024: (1, 1, 1), 3023: (2, 1, 1), 3623: (3, 1, 1), 3710: (4, 1, 1),
    3666: (6, 1, 1), 3460: (8, 1, 1), 3022: (2, 2, 1), 3021: (3, 2, 1),
    3020: (4, 2, 1), 3795: (6, 2, 1), 3034: (8, 2, 1), 3031: (4, 4, 1),
    3032: (6, 4, 1), 3035: (8, 4, 1), 3958: (6, 6, 1), 3036: (8, 6, 1),
    41539: (8, 8, 1), 3027: (16, 6, 1), 3028: (12, 6, 1), 3029: (12, 4, 1),
    3030: (10, 4, 1), 4282: (16, 2, 1), 3832: (10, 2, 1), 92438: (16, 8, 1),
    87079: (4, 2, 1), '3068b': (2, 2, 1), 3068: (2, 2, 1),
    3005: (1, 1, 3), 3004: (2, 1, 3), 3622: (3, 1, 3), 3010: (4, 1, 3),
    3009: (6, 1, 3), 3008: (8, 1, 3), 3003: (2, 2, 3), 3002: (3, 2, 3),
    3001: (4, 2, 3), 2456: (6, 2, 3), 3007: (8, 2, 3),
}
TILES = {87079, '3068b', 3068}
CSV_HEADER = 'part_ldraw,color_ldraw,quantity'


def _checked(parts):
    rows = list(parts)
    for i, row in enumerate(rows):
        if len(row) != 9 or not all(type(v) is int for v in row[:7]):
            raise ValueError(f'Part {i}: expected seven integers, part ID and roof flag')
        _, _, z, w, d, h, color, pid, roof = row
        if z < 0 or color < 0 or roof not in (0, 1):
            raise ValueError(f'Part {i}: invalid base, colour or flag')
        if type(pid) not in (int, str):
            raise ValueError(f'Part {i}: invalid part ID')
        if (max(w, d), min(w, d), h) != DIMENSIONS.get(pid):
            raise ValueError(f'Part {i}: {pid}.dat does not match {w} × {d} × {h}')
    return rows


def analyze(parts):
    """Report contacts, direct support and connectivity with zero-based row indices.

    Unsupported parts have no stud directly below and are above the ground.
    Floating parts have no path to ground, even via connections from above.
    Detached parts are outside the first largest connected component.
    An overlap pair counts once regardless of the volume of intersection.
    """
    parts = _checked(parts)
    cells = defaultdict(list)
    overlaps = set()
    for i, (x, y, z, w, d, h, *_) in enumerate(parts):
        for u in range(x, x + w):
            for v in range(y, y + d):
                for k in range(z, z + h):
                    owners = cells[u, v, k]
                    overlaps.update((j, i) for j in owners)
                    owners.append(i)

    adjacency = [set() for _ in parts]
    unsupported = []
    for i, (x, y, z, w, d, *_) in enumerate(parts):
        if not z:
            continue
        below = {j for u in range(x, x + w) for v in range(y, y + d)
                 for j in cells.get((u, v, z - 1), ())
                 if parts[j][2] + parts[j][5] == z and parts[j][7] not in TILES}
        if not below:
            unsupported.append(i)
        adjacency[i].update(below)
        for j in below:
            adjacency[j].add(i)

    seen, largest, sizes, floating = set(), set(), [], []
    for i in range(len(parts)):
        if i in seen:
            continue
        todo, component = [i], set()
        while todo:
            j = todo.pop()
            if j not in component:
                component.add(j)
                todo.extend(adjacency[j] - component)
        seen.update(component)
        if len(component) > len(largest):
            largest = component
        sizes.append(len(component))
        if all(parts[j][2] > 0 for j in component):
            floating.extend(component)

    return dict(parts=len(parts), overlaps=len(overlaps),
                components=len(sizes), largest_component=len(largest),
                detached_indices=sorted(seen - largest),
                unsupported=len(unsupported), floating=len(floating),
                isolated=adjacency.count(set()), contacts=sum(map(len, adjacency)) // 2,
                unsupported_indices=unsupported, floating_indices=sorted(floating),
                component_sizes=sorted(sizes, reverse=True),
                overlap_pairs=[list(pair) for pair in sorted(overlaps)])


def ldraw(parts, name):
    """Place each part at the centre of its top surface. Group by bottom height."""
    rows = [f'0 {name} - 1:50 study', f'0 Name: {name}.ldr', '0 Author: Open Brick Atlas']
    last = None
    for x, y, z, w, d, h, color, pid, _ in sorted(_checked(parts), key=lambda p: p[2]):
        if last is not None and last != z:
            rows.append('0 STEP')
        last = z
        rotation = '0 0 1 0 1 0 -1 0 0' if w < d else '1 0 0 0 1 0 0 0 1'
        rows.append(f'1 {color} {20*x+10*w} {-8*(z+h)} {20*y+10*d} {rotation} {pid}.dat')
    return '\r\n'.join(rows) + '\r\n'


def inventory(parts):
    """Count complete part/colour pairs in numeric order."""
    counts = Counter((p[7], p[6]) for p in _checked(parts))
    ordered = sorted(counts, key=lambda p: (int(str(p[0]).rstrip('b')), str(p[0]), p[1]))
    rows = [CSV_HEADER] + [f'{pid},{c},{counts[pid, c]}' for pid, c in ordered]
    return '\r\n'.join(rows) + '\r\n'


def _decode(line):
    """Reconstruct a grid footprint from one LDraw type-1 placement."""
    fields = line.split()
    if len(fields) != 15 or fields[0] != '1' or not fields[-1].endswith('.dat'):
        raise ValueError('Expected an LDraw type-1 placement')
    code = fields[-1][:-4]
    pid = int(code) if code.isdigit() else code
    if pid not in DIMENSIONS:
        raise ValueError(f'Unrecognised LDraw part {pid}')
    a, b, h = DIMENSIONS[pid]
    color, cx, cy, cz, xx, xy, xz, yx, yy, yz, zx, zy, zz = map(int, fields[1:-1])
    if ((xy, yx, yy, yz, zy) != (0, 0, 1, 0, 0) or
            xx != zz or xz != -zx or xx*xx + xz*xz != 1):
        raise ValueError('Expected an upright rotation in 90-degree increments')
    w, d = abs(xx)*a + abs(xz)*b, abs(zx)*a + abs(zz)*b
    x, rx = divmod(cx - 10*w, 20)
    y, ry = divmod(cz - 10*d, 20)
    top, rz = divmod(-cy, 8)
    if rx or ry or rz:
        raise ValueError('Off-grid LDraw placement')
    return x, y, top-h, w, d, h, color, pid


def verify_exports(parts, ldr, csv_text):
    """Require the model, LDraw geometry, STEP boundaries and CSV to agree."""
    expected = Counter(tuple(p[:8]) for p in _checked(parts))
    actual, step, last = Counter(), False, None
    for line in ldr.splitlines():
        if line == '0 STEP':
            if step or last is None:
                raise ValueError('Empty LDraw step')
            step = True
        elif line.startswith('0 '):
            continue
        else:
            row = _decode(line)
            if last is not None and (row[2] < last or (row[2] > last) != step):
                raise ValueError('Incorrect LDraw step boundary')
            actual[row] += 1
            last, step = row[2], False
    if step or actual != expected:
        raise ValueError('LDraw placements differ from model')

    rows = csv.reader(StringIO(csv_text))
    if next(rows, []) != CSV_HEADER.split(','):
        raise ValueError('Unexpected inventory columns')
    found = {}
    for row in rows:
        code, color, count = row
        pid = int(code) if code.isdigit() else code
        color, count = int(color), int(count)
        if count <= 0 or (pid, color) in found:
            raise ValueError('Invalid or duplicate inventory entry')
        found[pid, color] = count
    if found != Counter((row[7], row[6]) for row in actual.elements()):
        raise ValueError('Inventory differs from LDraw')
