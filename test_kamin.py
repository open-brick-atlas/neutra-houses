"""Rekonstruktion der Kaminecke. Bild 02, freier Überstand und Baufolge."""
from collections import Counter
import json
import unittest

from audit import check
from cytron import inventory
from test_cytron import read
from test_modules import quantities


class Kamin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads(read('cytron.json'))
        cls.parts = doc['parts']
        cls.subset = [p for p in cls.parts if p['group'] == 'hearth']
        cls.local = [dict(p, x=p['x']-12, y=p['y']-21, z=p['z']-4) for p in cls.subset]
        cls.report = doc['report']['hearth']
        cls.cells = {(x, y, z): p for p in cls.parts
                     for x in range(p['x'], p['x']+p['w'])
                     for y in range(p['y'], p['y']+p['d'])
                     for z in range(p['z'], p['z']+p['h'])}

    def test_bild_02(self):
        photo = json.loads(read('fotopunkte.json'))['fireplace']
        self.assertIn(photo['source'], read('kamin.md'))
        edges = photo['cabinet_hood_x']
        ceiling, hood, ledge, floor = photo['ceiling_hood_ledge_floor_y']
        for x, n in zip(edges, (0, 2, 4, 8), strict=True):
            self.assertLessEqual(abs(x - (edges[0]+n*(edges[-1]-edges[0])/8)), photo['horizontal_tolerance_px'])
        for y, n in [(hood, 6), (ledge, 2)]:
            self.assertLessEqual(abs(y - (floor-n*(floor-ceiling)/15)), photo['sensitivity_px'])

    def test_auskragung_und_fronten(self):
        c = self.cells
        # The plinth ends one stud back. Neither the floor nor a hidden brick
        # may support the outer half of the two smooth tiles.
        for y in range(21, 29):
            for x in (12, 13):
                self.assertEqual(c[x,y,4]['id'], '3034')
                self.assertTrue(c[x,y,3]['top'])
            self.assertFalse(c[14,y,3]['top'])
            self.assertNotIn((14,y,4), c)
            tile = c[13,y,5]
            self.assertIs(tile, c[14,y,5])
            self.assertEqual((tile['id'], tile['color'], tile['top']), ('87079', 72, False))
            for z in range(6, 10):
                self.assertNotIn((13,y,z), c)
                p = c[12,y,z]
                if y < 25:
                    self.assertEqual(p['color'], 72 if y < 24 else 71)
                elif z < 9:
                    self.assertEqual((p['id'],p['color'],p['y']), ('3004',19,25 if y < 27 else 27))
                else:
                    self.assertEqual((p['id'],p['top']), ('2431',False))
        for z in range(4, 10):
            self.assertEqual(c[12,29,z]['group'], 'shelf')
            self.assertEqual(c[12,28,z]['group'], 'hearth')

    def test_haube_und_dachanschluss(self):
        c = self.cells
        for x in (12, 13):
            for y in range(21, 25):
                for z in range(10, 19):
                    self.assertEqual((c[x,y,z]['id'],c[x,y,z]['color']), ('3001',15))
            for y in range(21, 26):
                self.assertEqual(c[x,y,19]['id'], '3021' if y < 24 else '3022')
                self.assertEqual(c[x,y,20]['top'], y == 22)
            self.assertNotIn((x,25,18), c)
            self.assertEqual(c[x,22,20]['id'], '3023')
            self.assertIs(c[x,23,20], c[x,24,20])
            self.assertEqual(c[x,23,20]['id'], '3068b')

    def test_verbund_und_stueckliste(self):
        bill = quantities('cytron-kamin.csv')
        self.assertEqual(bill, Counter((p['id'],p['color']) for p in self.subset))
        self.assertFalse(bill-quantities('cytron-haus.csv'))
        report = check(self.local, read('cytron-kamin.csv'))
        self.assertEqual(report, self.report)
        self.assertEqual((report['parts'],report['bom_lines'],report['contacts'],
                          report['single_stud'],report['single_stud_below']), (18,11,58,0,4))
        for n, contacts in [(1,0),(4,16),(9,24),(10,27),(12,30),(15,38),(16,42),(17,50),(18,58)]:
            stage = self.local[:n]
            result = check(stage, inventory(stage))
            self.assertEqual((result['components'], result['hanging'], result['contacts']),
                             (1, 0, contacts), n)

    def test_neun_schritte_ldraw(self):
        steps = read('cytron-kamin.ldr').split('0 STEP\n')
        whole = [s for s in read('cytron.ldr').splitlines() if s.startswith('1 ')]
        heights = (4,5,6,7,8,9,10,13,16)
        counts = (1,3,5,1,2,3,1,1,1)
        for step, z, n in zip(steps, heights, counts, strict=True):
            expected = [s for p,s in zip(self.parts,whole,strict=True)
                        if p['group']=='hearth' and p['z']==z]
            actual = []
            for row in step.splitlines():
                if row.startswith('1 '):
                    t = row.split()
                    t[2:5] = [str(int(v)+offset) for v,offset in zip(t[2:5], (240,-32,420))]
                    actual.append(' '.join(t))
            self.assertEqual(len(actual), n)
            self.assertCountEqual(expected, actual)

    def test_angebot(self):
        for file in ('index.html','README.md'):
            html = read(file)
            for target in ('?ansicht=wohnecke','?ansicht=kamin','cytron-kamin.ldr',
                           'cytron-kamin.csv','kamin.svg','cytron-a06.svg','kamin.md'):
                self.assertIn(target, html)
