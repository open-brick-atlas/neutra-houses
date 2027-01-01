"""Reconstruct the proposed Cytron order at the original stud coordinates."""
from audit import check
from catalog_check import DATA, changes
from cytron import CAT, build, ldraw, modules


def replace(part, rules):
    key = part['id'], part['color']
    if key not in rules:
        return [part]
    target, count, layout = rules[key]
    # The clear 1 x 2 x 5 alternative is not used in the original model.
    w, d, h, top = (2, 1, 15, True) if target == '46212a' else CAT[target]
    if layout == 'crosswise':
        part = dict(part, rotation=(part['rotation'] + 1) % 4)
        layout = 'strips'
    if part['rotation'] % 2:
        w, d = d, w
    nx, ny, nz = {'mould': (1, 1, 1), 'square': (1, 1, 1), 'stack': (1, 1, count),
                  'strips': (1, count, 1) if w >= d else (count, 1, 1)}[layout]
    if (nx * ny * nz, nx * w, ny * d, nz * h, top) != (
            count, part['w'], part['d'], part['h'], part['top']):
        raise ValueError(f'Incompatible replacement for {key}')
    return [dict(part, id=target, w=w, d=d, h=h, x=part['x'] + i*w,
                 y=part['y'] + j*d, z=part['z'] + k*h)
            for i in range(nx) for j in range(ny) for k in range(nz)]


def proposal():
    rules = changes(DATA/'changes.csv')
    parts = [piece for p in build() for piece in replace(p, rules)]
    return sorted(parts, key=lambda p: p['z'])


if __name__ == '__main__':
    parts = proposal()
    print(check(parts, (DATA/'resolved.csv').read_text(encoding='utf-8')))
    print(modules(parts)[2])
    (DATA/'proposal.ldr').write_bytes(ldraw(parts, 'proposal.ldr', steps=True).encode())
