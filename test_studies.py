"""Acceptance tests for site, recorded design decisions and part availability."""
from functools import lru_cache
import unittest

from studies import build, validation


@lru_cache(None)
def geometry(name):
    parts = getattr(build,name)()
    return parts,{(i,j,k):color for x,y,z,w,d,h,color,*_ in parts
                  for i in range(x,x+w) for j in range(y,y+d) for k in range(z,z+h)}


class Studies(unittest.TestCase):
    def test_published(self):
        self.assertTrue((build.HERE/'index.html').read_bytes() == build.render().encode(),
                        'Run python3 studies/build.py')

    def test_catalog(self):
        for name in ('kemper','lovell'):
            for pid,color in {(str(p[7]),p[6]) for p in geometry(name)[0]}:
                row=build.CATALOG[pid,color]
                self.assertEqual(row['bl_known'],'yes')
                self.assertGreater(int(row['set_count']),0)
                for key in ('example_set','rb_part','rb_color','bl_part','bl_color'):
                    self.assertTrue(row[key],(pid,color,key))

    def test_support(self):
        for name in ('kemper','lovell'):
            parts,cells=geometry(name)
            for x,y,z in cells:
                if x<0 or y<0 or (x,y,0) not in cells:
                    self.fail(f'Outside plinth {(x,y,z)}')
            for roof in [True,False]:
                subassembly=[p for p in parts if roof or not p[8]]
                report=validation.analyze(subassembly)
                with self.subTest(name=name,roof=roof):
                    self.assertEqual(report['components'],1)
                    self.assertEqual(report['overlaps'],0)
                    self.assertEqual(report['unsupported'],0,report['unsupported_indices'])
                    self.assertEqual(report['floating'],0)

    def test_kemper(self):
        parts,cells=geometry('kemper')
        for x,y,z in ((22,26,3),(8,17,3),(29,47,23)):
            self.assertEqual(cells[x,y,z],build.WATER)
        for y in range(34,50):
            self.assertNotIn((69,y,10),cells)
        self.assertEqual(cells[69,34,32],build.SLATE)
        self.assertEqual(cells[69,49,32],build.GLASS)
        self.assertEqual(cells[55,17,29],build.GLASS)
        self.assertEqual(cells[55,17,11],build.GLASS)
        self.assertEqual(cells[83,44,22],build.WOOD)
        self.assertNotIn((80,45,33),cells)
        self.assertEqual([max(k for i,j,k in cells if (i,j)==pt)
                          for pt in ((10,14),(36,45),(44,18),(67,42))],[20,23,37,36])
        self.assertEqual([max(k for i,j,k in cells if (i,j)==(x,17))
                          for x in range(18,30)],[2+3*i//2 for i in range(1,13)])

    def test_lovell(self):
        parts,cells=geometry('lovell')
        def at(x,y,z):
            return cells.get((16+x,4+y,3+z))
        for feet,plates in [(781+5/12,24),(792,44),(804,67)]:
            self.assertLessEqual(abs((feet-769)*.3048/.16-plates),.5)
            self.assertEqual(at(5,0,plates-1),build.WHITE)
        self.assertEqual(at(2,6,43),build.WHITE)
        self.assertIsNone(at(2,6,23))
        self.assertEqual(at(2,20,0),build.WATER)
        self.assertEqual(at(13,20,0),build.WATER)
        self.assertIsNone(at(38,25,43))
        self.assertIsNone(at(35,25,23))
        self.assertIsNone(at(32,28,8))
        self.assertTrue(all(at(45,31,k)==build.GLASS for k in range(36,60)))
        self.assertEqual(at(45,31,35),build.WHITE)
        self.assertEqual(at(72,16,43),build.WHITE)
        self.assertEqual(at(27,27,71),build.WHITE)
        self.assertEqual(at(20,31,45),build.WHITE)
        self.assertEqual(at(21,31,55),build.GLASS)
        self.assertEqual(at(59,25,62),build.WHITE)
        self.assertIsNone(at(57,25,62))

    def test_registered_spans(self):
        from studies.measure import readout
        for name,count in (('kemper',5),('lovell',9)):
            rows=list(readout(geometry(name)[0],name))
            self.assertEqual(len(rows),count)
            for record in rows:
                with self.subTest(feature=record['feature']):
                    self.assertEqual(record['measured'],int(record['model_studs']))
                    self.assertLessEqual(abs(record['residual']),float(record['tolerance_studs']))
