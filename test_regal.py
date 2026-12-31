"""Einbau am Ostfenster. Vergleich mit Bild 03 und unabhängiger Probebau."""
import unittest
from collections import Counter
import json

from audit import check
from test_cytron import read
from test_modules import quantities


class Einbau(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads(read('cytron.json'))
        cls.parts = doc['parts']
        cls.subset = [p for p in cls.parts if p['group']=='shelf']
        cls.report = doc['report']['shelf']
        cls.photo = json.loads(read('fotopunkte.json'))['interior']

    def test_fachteilung_aus_bild_03(self):
        edges = self.photo['shelf_edges_y']
        _, top, base = self.photo['top_sill_base']
        self.assertEqual((edges[0],edges[-1]), (top,base))
        for y,n in zip(edges,(8,6,4,2,0),strict=True):
            self.assertLessEqual(abs(y - (base-n*(base-top)/8)), self.photo['sensitivity_px'])
        x0,x1 = self.photo['lower_bay_x']
        # With the assumed 1.28 m height both 5 and 6 studs are plausible.
        width = (x1-x0)/(base-top)*1.28/.4
        self.assertAlmostEqual(width,5.49,places=2)

    def test_vier_reihen_und_anschluss(self):
        cells = {(x,y,z):p for p in self.subset
                 for x in range(p['x'], p['x']+p['w'])
                 for y in range(p['y'], p['y']+p['d'])
                 for z in range(p['z'], p['z']+p['h'])}
        self.assertEqual((min(c[0] for c in cells),max(c[0] for c in cells)), (12,25))
        self.assertEqual((min(c[1] for c in cells),max(c[1] for c in cells)), (27,29))
        self.assertEqual((min(c[2] for c in cells),max(c[2] for c in cells)), (4,11))
        for x in range(12,26):
            for z in range(4,12):
                p=cells[x,29,z]
                books=z==10 or (14<=x<19 and z in (4,6,8))
                if books:
                    self.assertIn(p['color'],{1,15,19,72,288,320,378})
                    self.assertEqual((p['d'],p['h'],p['top']),(1,1,True))
                elif 19<=x<26 and 6<=z<9:
                    self.assertEqual(p['color'],308)
                else:
                    self.assertEqual(p['color'],70)
                if z==11:
                    self.assertFalse(p['top'])
            # First glass at z=12, one stud behind the case.
            self.assertTrue(any(p['id']=='87552' and p['y']==30 and p['z']==12
                                and p['x']<=x<p['x']+p['w'] for p in self.parts))
        for x in range(19,26):
            for y in (27,28):
                self.assertEqual(cells[x,y,6]['color'],308)
                self.assertFalse(cells[x,y,6]['top'])
            self.assertNotIn((x,27,4),cells)  # Seat overhang.

    def test_verbund_ohne_haus(self):
        local = [dict(p,x=p['x']-12,y=p['y']-27,z=p['z']-4) for p in self.subset]
        result = check(local,read('cytron-regal.csv'))
        self.assertEqual(result,self.report)
        self.assertEqual((result['parts'],result['components'],result['hanging'],
                          result['single_stud']),(46,1,0,0))
        self.assertLessEqual(result['coincident_joints'],12)
        # No tile beneath a connection and no part waits for a later step.
        studs=set()
        for p in local:
            footprint={(x,y) for x in range(p['x'],p['x']+p['w'])
                       for y in range(p['y'],p['y']+p['d'])}
            if p['z']:
                self.assertTrue(any((x,y,p['z']) in studs for x,y in footprint),p)
            if p['top']:
                studs.update((x,y,p['z']+p['h']) for x,y in footprint)

    def test_teilliste_und_leder(self):
        bill = quantities('cytron-regal.csv')
        self.assertEqual(bill,Counter((p['id'],p['color']) for p in self.subset))
        self.assertFalse(bill-quantities('cytron-haus.csv'))
        self.assertEqual({i:n for (i,c),n in bill.items() if c==308},
                         {'3004':3,'3005':1,'3068b':2,'63864':2})

    def test_acht_schritte_ldraw(self):
        # Translate actual export lines back to house coordinates.
        lines = read('cytron-regal.ldr').split('0 STEP\n')
        whole = [s for s in read('cytron.ldr').splitlines() if s.startswith('1 ')]
        self.assertEqual(len(lines),8)
        for k,(step,n) in enumerate(zip(lines,(5,6,14,2,4,2,11,2),strict=True)):
            expected=[s for p,s in zip(self.parts,whole,strict=True)
                      if p['group']=='shelf' and p['z']==4+k]
            actual=[]
            for row in step.splitlines():
                if row.startswith('1 '):
                    t=row.split()
                    t[2:5]=[str(int(v)+offset) for v,offset in zip(t[2:5],(240,-32,540))]
                    actual.append(' '.join(t))
            self.assertEqual(len(actual),n)
            self.assertCountEqual(expected,actual)

    def test_angebot(self):
        for file in ('index.html','README.md'):
            html=read(file)
            for target in ('?ansicht=regal','cytron-regal.ldr','cytron-regal.csv','regal.md',
                           'regal.svg','cytron-a05.svg'):
                self.assertIn(target,html)
