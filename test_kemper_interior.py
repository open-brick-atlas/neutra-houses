"""Kemper interior details belong to the full house, with no display-only parts."""
from collections import Counter
import unittest

from studies import build, validation


class KemperInteriors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        details = []
        cls.parts = build.kemper(details)
        cls.details = {item['id']:item for item in details}
        cls.cells = {(i,j,k):color for x,y,z,w,d,h,color,*_ in cls.parts
                     for i in range(x,x+w) for j in range(y,y+d) for k in range(z,z+h)}

    def test_exact_membership(self):
        self.assertEqual(set(self.details), {'kitchen', 'sofa', 'panelling'})
        wanted = Counter(tuple(p) for item in self.details.values()
                         for stage in item['steps'] for p in stage)
        actual = Counter(map(tuple,self.parts))
        self.assertFalse(wanted-actual)
        self.assertEqual(max(wanted.values()),1)
        self.assertFalse(any(p[8] for p in wanted))
        self.assertEqual({name:sum(map(len,item['steps'])) for name,item in self.details.items()},
                         {'kitchen':37, 'sofa':32, 'panelling':56})

    def test_each_prefix_and_export(self):
        for name,item in self.details.items():
            self.assertEqual(len(item['steps']),7)
            self.assertEqual(len(item['labels']),len(item['steps']))
            self.assertTrue(item['source'].startswith('https://'))
            for field in [item['title'],item['description'],*item['labels']]:
                self.assertEqual(len(field),2)
                self.assertTrue(all(word.strip() for word in field))
            accumulated = []
            for n,pieces in enumerate(item['steps'],1):
                with self.subTest(id=name,step=n):
                    self.assertTrue(pieces)
                    accumulated.extend(pieces)
                    # Remove only the base height of the plinth.
                    local = [[x,y,z-3,*rest] for x,y,z,*rest in accumulated]
                    report = validation.analyze(local)
                    self.assertEqual(report['components'],1)
                    self.assertEqual(report['overlaps'],0)
                    self.assertEqual(report['unsupported'],0)
            validation.verify_exports(accumulated, validation.ldraw(accumulated,name),
                                      validation.inventory(accumulated))

    def test_room_features(self):
        c = self.cells
        # The same working height on opposite sides, with an open central aisle.
        self.assertEqual(c[47,22,8],build.SLATE)
        self.assertEqual(c[53,23,8],build.SLATE)
        self.assertNotIn((53,23,9),c)
        self.assertEqual(c[53,23,10],build.SLATE)
        for x in range(49,53):
            self.assertNotIn((x,22,6),c)
        # Clear coffee table, pale upholstery and console against the garden window.
        self.assertEqual([c[35,y,z] for y,z in ((43,6),(45,5),(47,7),(48,6),(49,10))],
                         [build.GLASS,build.WHITE,build.WHITE,build.WOOD,build.GLASS])
        # Panelling, dark horizontal top and an unbroken roof bearing strip.
        self.assertEqual(c[39,35,8],build.SLATE)
        for x in range(39,45):
            self.assertEqual(c[x,34,13],build.WOOD)
            for z in (16,20,21):
                self.assertEqual(c[x,34,z],build.WHITE)

    def test_projecting_hearth(self):
        # UCLA 828/4. The fire bed projects on the left. The hood starts
        # above a clear opening and reaches the roof beneath the flue.
        c = self.cells
        for x in range(34,39):
            self.assertEqual(c[x,36,5],build.SLATE)
            self.assertNotIn((x,36,4),c)
            for z in (6,7,8):
                self.assertNotIn((x,36,z),c)
        for x in range(35,39):
            self.assertEqual(c[x,34,7],build.SLATE)
            for z in range(9,21):
                self.assertEqual(c[x,36,z],build.WHITE)
        for x in range(35,38):
            self.assertEqual(c[x,34,23],build.SLATE)
        self.assertIn("zz00091tkw", self.details["panelling"]["source"])
