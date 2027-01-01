"""Check the modelled hillside independently of the presentation and exports."""
import unittest

from studies import build, terrain_sheet, validation


class LovellSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.land = []
        cls.parts = build.lovell(terrain=cls.land)
        cls.surface = {}
        for x, y, z, w, d, h, color, *_ in cls.land:
            for i in range(x, x+w):
                for j in range(y, y+d):
                    key = (i-16, j-4)
                    cls.surface[key] = max(cls.surface.get(key, (0, 0)), (z+h-3, color))

    def test_removable_site(self):
        for x, y, z, w, d, h, color, part, roof in self.land:
            self.assertTrue(0 <= x < x+w <= 104 and 0 <= y < y+d <= 40)
            self.assertGreaterEqual(z, 3)
            self.assertFalse(roof)
        site = set(map(id, self.land))
        building = [part for part in self.parts if id(part) not in site]
        self.assertEqual(building, build.lovell(terrain=False))
        # test_studies checks the two corresponding assemblies with the site.
        for roof in (True, False):
            with self.subTest(roof=roof):
                audit = validation.analyze(p for p in building if roof or not p[8])
                self.assertEqual(audit['components'], 1)
                for key in ('overlaps', 'unsupported', 'floating'):
                    self.assertEqual(audit[key], 0)

    def test_street_curve_and_approach(self):
        # HABS 5 and 8, report pp. 3, 8. The curb and upper landing meet.
        road = {p for p, (_, c) in self.surface.items() if c == build.SLATE}
        edge = [min(x for x, j in road if j == y) for y in range(-4, 22)]
        self.assertEqual(sorted(edge), edge)
        self.assertEqual((edge[0], edge[-1]), (74, 86))
        self.assertEqual({self.surface[p][0] for p in road}, {52})
        self.assertAlmostEqual(52*.16 - (796.5-769)*.3048, -.062)
        tops = terrain_sheet.heights(self.parts)
        for x in range(77, 88):
            for y in range(14, 19):
                self.assertEqual(tops[x+16, y+4], 52)

    def test_profiles_and_open_walks(self):
        # South profile at the edge of the patio and north of the guest rooms.
        for y, start, end in ((32, 33, 48), (-2, 31, 46)):
            levels = [self.surface[x, y][0] for x in range(start, end+1)]
            self.assertEqual(levels, sorted(levels))
            self.assertGreaterEqual(len(set(levels)), 8)
            self.assertEqual((levels[0], levels[-1]), (1, 24))
        self.assertTrue(all(self.surface[x, 32] == (24, build.GREEN)
                            for x in range(48, 84)))
        self.assertLess(self.surface[48, 35][0], 24)
        self.assertTrue(self.surface.keys().isdisjoint(
            build.region((-14, 0, 4, 12), (-14, 12, 32, 32), (48, 20, 84, 32))))
