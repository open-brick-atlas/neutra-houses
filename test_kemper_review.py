"""Kemper plan reconstruction against the Neutra-Gesellschaft variant and 1967 photographs."""
import unittest
from itertools import groupby

from studies import build, measure


class KemperReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = build.kemper()
        cls.cells = {(i,j,k):color for x,y,z,w,d,h,color,*_ in cls.parts
                     for i in range(x,x+w) for j in range(y,y+d) for k in range(z,z+h)}

    def test_scale_bar_and_plan(self):
        # Original PNG 1309 × 1611. Ten metres at 1:50 span 25 studs.
        rows = list(measure.readout(self.parts, "kemper"))
        self.assertEqual(len(rows),5)
        for row in rows:
            with self.subTest(feature=row['feature']):
                width = int(row['px1'])-int(row['px0'])
                target = width*25/(1223-1031)
                self.assertAlmostEqual(row['reference'],target)
                self.assertEqual(row['measured'],round(target))
        # Fireplace bench, x=537..574 at y=803 in the ground floor scan.
        hearth = [x for x in range(30,45) if self.cells.get((x,36,5)) == build.SLATE]
        self.assertEqual(len(hearth),round((574-537)*25/192))
        # Reference the adjacent east wall (x=627), shared with the entry.
        self.assertEqual(46-min(hearth),round((627-537)*25/192))
        self.assertEqual(46-(max(hearth)+1),round((627-574)*25/192))

    def test_storey_heights(self):
        # At open interior positions, find only the tops of the two-course
        # floors/roofs. Exclude water, parapets and chimney above them.
        for point,heights in [((36,45),(3.24,)), ((44,18),(2.88,2.73)),
                              ((67,42),(2.70,2.73))]:
            with self.subTest(point=point):
                def white(z):
                    return self.cells.get((*point,z)) == build.WHITE
                levels = [3]+[z for z in range(5,45) if white(z-1) and white(z-2) and not white(z)]
                self.assertEqual(len(levels),len(heights)+1)
                for bottom,top,metres in zip(levels,levels[1:],heights):
                    self.assertAlmostEqual((top-bottom)*0.16,metres,delta=0.08)

    def test_garden_and_pergola(self):
        c = self.cells
        run = [c[x,49,30] for x in range(46,74)]
        self.assertEqual([len(list(g)) for colour,g in groupby(run) if colour==build.GLASS],
                         [1,4,4,4,4,4])
        self.assertTrue(all(c[x,49,34]==build.WOOD for x in range(46,78)))
        self.assertNotIn((77,49,30),c)
        for x in range(6,18,2):
            for y in range(44,52):
                self.assertEqual(c[x,y,21],build.WOOD)
                self.assertNotIn((x+1,y,21),c)

    def test_pool_and_header(self):
        c = self.cells
        for x in range(6,16):
            for y in range(10,30):
                self.assertEqual(c[x,y,3],build.WATER)
                self.assertNotIn((x,y,4),c)
        for x,y in build.region((5,9,17,31))-build.region((6,10,16,30)):
            self.assertEqual(c[x,y,4],build.WHITE)
        for y in range(7,33):
            self.assertEqual(c[17,y,18],build.SLATE)
            self.assertIn(c[17,y,17], (build.SLATE,build.GLASS))
