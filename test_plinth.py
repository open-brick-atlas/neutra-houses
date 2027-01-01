"""Regression against the geometry and contacts of PR #17 (b078d0e)."""
from itertools import product
import unittest

from studies import build, validation


# (pieces, interlocking pairs) indexed by (terrain present, roof present).
BASELINE = {
    'kemper': {(True, True): (3474, 5491), (True, False): (3341, 5122),
               (False, True): (2597, 3472), (False, False): (2464, 3103)},
    'lovell': {(True, True): (5692, 7465), (True, False): (5530, 7118),
               (False, True): (4215, 5182), (False, False): (4053, 4835)},
}


def cells(part):
    x, y, z, w, d, h = part[:6]
    return product(range(x, x+w), range(y, y+d), range(z, z+h))


def exposed(part, solid, bounds):
    """Can outside air reach a face? Ignore sealed voids and diagonal gaps."""
    todo = list(cells(part))
    visited = set()
    while todo:
        x, y, z = todo.pop()
        for p in ((x-1,y,z), (x+1,y,z), (x,y-1,z), (x,y+1,z), (x,y,z-1), (x,y,z+1)):
            if p in solid or p in visited:
                continue
            if any(i < 0 or i >= n for i, n in zip(p, bounds)):
                return True
            todo.append(p)
            visited.add(p)
    return False


class Plinth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {}
        for name in BASELINE:
            terrain = []
            parts = getattr(build, name)(terrain=terrain)
            cls.models[name] = parts, set(map(id, terrain))

    def test_stripe_and_core(self):
        for name, (width, depth, core, green) in {
            'kemper': (92, 64, 70, 14), 'lovell': (104, 40, 48, 0)
        }.items():
            parts, _ = self.models[name]
            middle = [p for p in parts if p[2] == 1]
            layer = {q: p[6] for p in middle for q in cells(p)}
            with self.subTest(house=name):
                self.assertEqual(len(layer), width*depth)
                for x, y in product(range(width), range(depth)):
                    if x in (0, width-1) or y in (0, depth-1):
                        self.assertEqual(layer[x,y,1], build.GREEN, (x, y))
                for x, y, _, w, d, _, color, *_ in middle:
                    if x and y and x+w < width and y+d < depth:
                        self.assertEqual(color, build.SLATE, (x, y))
                self.assertEqual(sum(p[6:8] == [build.SLATE, 41539] for p in middle), core)
                self.assertEqual(sum(p[6:8] == [build.GREEN, 41539] for p in parts), green)

    def test_contacts(self):
        for name, (parts, terrain) in self.models.items():
            for (land, roof), expected in BASELINE[name].items():
                with self.subTest(house=name, terrain=land, roof=roof):
                    audit = validation.analyze(p for p in parts
                                               if (land or id(p) not in terrain) and (roof or not p[8]))
                    self.assertEqual((audit['parts'], audit['contacts']), expected)
                    self.assertEqual(audit['components'], 1)
                    for key in ('overlaps', 'unsupported', 'floating'):
                        self.assertEqual(audit[key], 0, key)

    def test_scarce_pairs_on_surface(self):
        for name, (parts, _) in self.models.items():
            solid = {q for p in parts for q in cells(p)}
            bounds = [max(p[i]+p[i+3] for p in parts) for i in range(3)]
            hidden = [p for p in parts
                      if int(build.CATALOG[str(p[7]), p[6]]['set_count']) <= 5
                      and not exposed(p, solid, bounds)]
            self.assertEqual(hidden, [], name)
