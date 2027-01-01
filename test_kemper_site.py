"""Kemper outdoor profiles, court access and detachable terrain."""
import unittest

from studies import build, kemper_site as site, validation


class KemperSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.land = []
        cls.parts = build.kemper(terrain=cls.land)
        cls.surface = {}
        for x, y, z, w, d, h, color, *_ in cls.land:
            for i in range(x, x+w):
                for j in range(y, y+d):
                    key = (i, j)
                    cls.surface[key] = max(cls.surface.get(key, (0, 0)), (z+h-3, color))

    def test_grid_and_north_profile(self):
        self.assertEqual(len(site.Y), len(site.CM))
        for y, row in zip(site.Y, site.CM):
            self.assertEqual(len(site.X), len(row))
            for x, cm in zip(site.X, row):
                self.assertEqual(site.relative_cm(x, y), cm)
        self.assertEqual(site.relative_cm(21, 2), (249+269+120+46)/4)
        # Compare actual top faces against the uncompressed DGM1 profile.
        court = self.surface[72, 28][0]
        for x, cm in [(0, 206), (24, 269), (48, 247), (56, 208), (91, 23)]:
            level, color = self.surface[x, 0]
            self.assertEqual(color, build.GREEN)
            self.assertLessEqual(abs((level-court)*16 - cm), 8)
        self.assertEqual(max(h for h, _ in self.surface.values())-court, 17)

    def test_drive_and_terrace(self):
        levels = [self.surface[72, y][0] for y in range(50)]
        self.assertEqual(levels, sorted(levels, reverse=True))
        self.assertEqual(set(levels), {1, 2, 3})
        for y, level in enumerate(levels):
            self.assertEqual(self.surface[69, y], (level, build.SLATE))
        self.assertTrue(all(self.surface[x, 42] == (1, build.SLATE)
                            for x in range(62, 84)))
        self.assertTrue(all(self.surface[x, 52] == (1, build.STONE)
                            for x in range(6, 62)))
        self.assertEqual(self.surface[24, 60], (2, build.GREEN))
        self.assertEqual(self.surface[56, 60], (1, build.GREEN))
        self.assertTrue(self.surface.keys().isdisjoint(
            build.region((3, 6, 18, 34), (18, 16, 29, 34),
                         (29, 6, 56, 34), (18, 34, 62, 50))))

    def test_removable_site(self):
        for x, y, z, w, d, h, color, part, roof in self.land:
            self.assertTrue(0 <= x < x+w <= 92 and 0 <= y < y+d <= 64)
            self.assertGreaterEqual(z, 3)
            self.assertFalse(roof)
        terrain = set(map(id, self.land))
        building = [part for part in self.parts if id(part) not in terrain]
        self.assertEqual(building, build.kemper(terrain=False))
        # test_studies checks both corresponding assemblies with terrain.
        for roof in (True, False):
            with self.subTest(roof=roof):
                report = validation.analyze(p for p in building if roof or not p[8])
                self.assertEqual(report['components'], 1)
                for key in ('overlaps', 'unsupported', 'floating'):
                    self.assertEqual(report[key], 0)
