"""Interior details refer to exact house parts and connect in every build step."""
from collections import Counter
import unittest

from studies import build, validation


class LovellDetails(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        details = []
        cls.parts = build.lovell(details)
        cls.details = {item['id']: item for item in details}

    def test_house_subsets(self):
        self.assertEqual(set(self.details), {'hearth', 'couch', 'library'})
        house = Counter(map(tuple, self.parts))
        for item in self.details.values():
            self.assertEqual(len(item['labels']), len(item['steps']))
            self.assertTrue(item['source'].endswith('ca0236data.pdf#page=8'))
            for field in [item['title'], item['description'], *item['labels']]:
                self.assertEqual(len(field), 2)
                self.assertTrue(all(text.strip() for text in field))
            for step in item['steps']:
                self.assertTrue(step)
                for part in step:
                    self.assertEqual(house[tuple(part)], 1, part)
                    house[tuple(part)] -= 1
                    self.assertIn((str(part[7]), part[6]), build.CATALOG)
                    self.assertFalse(part[8])

    def test_prefix_connections(self):
        for name, item in self.details.items():
            built = []
            for number, step in enumerate(item['steps'], start=1):
                with self.subTest(name=name, step=number):
                    # Only the floor is abstracted away for this stand-alone check.
                    built.extend([x, y, z-27, *tail] for x, y, z, *tail in step)
                    report = validation.analyze(built)
                    self.assertEqual(report['overlaps'], 0)
                    self.assertEqual(report['unsupported'], 0)
                    self.assertEqual(report['components'], 1)
                    self.assertEqual(report['floating'], 0)

    def test_furniture_profiles(self):
        def cells(item):
            return {(i-16, j-4, k-27): c for step in item['steps']
                    for x, y, z, w, d, h, c, *_ in step
                    for i in range(x, x+w) for j in range(y, y+d) for k in range(z, z+h)}
        hearth = cells(self.details['hearth'])
        for x in (28, 29, 30):
            for z in range(2, 7):
                self.assertNotIn((x, 25, z), hearth)
                self.assertEqual(hearth[x, 26, z], build.SLATE)
            self.assertEqual(hearth[x, 25, 7], build.WHITE)
            self.assertEqual(hearth[x, 27, 17], build.WHITE)
        for x in (26, 27, 31):
            self.assertEqual(hearth[x, 25, 4], build.SLATE)
        seat = cells(self.details['couch'])
        for x in range(24, 36):
            self.assertEqual(seat[x, 15, 2], build.GREEN)
            self.assertEqual(seat[x, 14, 5], build.GREEN)
            self.assertEqual(seat.get((x, 16, 2)), build.GREEN if x >= 30 else None)
            self.assertNotIn((x, 15, 3), seat)
        library = cells(self.details['library'])
        for z in (1, 5, 9, 13):
            for x in range(43, 59):
                self.assertEqual(library[x, 14, z], build.SLATE)
        for y in range(15, 19):
            self.assertEqual(library[57, y, 2], build.GREEN)
            self.assertEqual(library[58, y, 4], build.GREEN)
