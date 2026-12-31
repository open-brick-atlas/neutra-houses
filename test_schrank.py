"""Schrankwand zwischen Esszimmer und Küche. Unabhängige Raster- und Exportprüfung."""
from collections import Counter
import json
import unittest

from audit import check
from cytron import inventory
from test_cytron import read
from test_modules import quantities


# Höchste neu belegte Startlage im Haus, kumulierte Teile und interne Noppenkontakte.
STAGES = [(4,1,0), (7,10,24), (8,14,36), (10,18,48),
          (11,19,54), (14,28,66), (17,37,78), (18,38,86)]


class Schrankwand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads(read('cytron.json'))
        cls.parts = doc['parts']
        cls.subset = [p for p in cls.parts if p['group']=='cabinet']
        cls.local = [dict(p, x=p['x']-35, y=p['y']-20, z=p['z']-4) for p in cls.subset]
        cls.report = doc['report']['cabinet']
        cls.cells = {(x,y,z):p for p in cls.parts
                     for x in range(p['x'], p['x']+p['w'])
                     for y in range(p['y'], p['y']+p['d'])
                     for z in range(p['z'], p['z']+p['h'])}

    def test_boden_und_dach(self):
        c = self.cells
        self.assertEqual([(min(p[a] for p in self.subset),max(p[a]+p[b] for p in self.subset))
                          for a,b in [('x','w'),('y','d'),('z','h')]], [(35,37),(20,26),(4,19)])
        base = c[35,20,4]
        self.assertEqual((base['id'],base['color']), ('3795',0))
        supports = set()
        for x in (35,36):
            for y in range(20,26):
                floor = c[x,y,3]
                supports.add((floor['x'],floor['y']))
                self.assertEqual((floor['group'],floor['top']), ('floor',True))
                self.assertIs(c[x,y,4], base)
                if y>=22:
                    self.assertEqual((c[x,y,18]['id'],c[x,y,18]['top']), ('87079',False))
                    for z in (19,20):
                        self.assertNotIn((x,y,z), c)
        self.assertEqual(len(supports), 4)

    def test_arbeitsplatte_und_freie_durchreiche(self):
        c = self.cells
        for x in (35,36):
            for y in range(20,26):
                p = c[x,y,8]
                self.assertEqual((p['group'],p['color'],p['top']), ('cabinet',0,y in (22,23,25)))
            # Freier Blick am Westfenster und freier Durchgang östlich der Wange.
            for y in (20,21):
                for z in range(9,19):
                    self.assertNotIn((x,y,z), c)
            for z in range(4,19):
                self.assertNotIn((x,26,z), c)
            for y in range(22,26):
                self.assertEqual(c[x,y,11]['id'], '3020')
                for z in (9,10):
                    if y!=24:
                        self.assertEqual((c[x,y,z]['group'],c[x,y,z]['color']), ('cabinet',19))
        # Auch vor und hinter dem Möbel darf kein anderes Teil den Durchblick verstellen.
        for x in range(34,38):
            for z in (9,10):
                self.assertNotIn((x,24,z), c)

    def test_esszimmer_und_kuechenseite(self):
        c = self.cells
        for z in (5,6,7):
            for y in range(20,26):
                door, drawer = c[35,y,z], c[36,y,z]
                self.assertEqual((door['id'],door['color'],door['d']), ('3004',19,2))
                self.assertEqual((drawer['id'],drawer['color'],drawer['d']), ('3623',19,3))
        for z in range(12,18):
            for y,d in [(22,1),(23,2),(24,2),(25,1)]:
                wood, kitchen = c[35,y,z], c[36,y,z]
                self.assertEqual((wood['color'],wood['d']), (19,d))
                if y>=24:
                    self.assertEqual((kitchen['id'],kitchen['color']), ('3004',15))
                elif z in (13,15):
                    self.assertEqual((kitchen['id'],kitchen['color']), ('3023',19))
                else:
                    self.assertEqual((kitchen['id'],kitchen['color']), ('4073',15))

    def test_verbund_je_schritt_und_stueckliste(self):
        bill = quantities('cytron-schrank.csv')
        self.assertEqual(bill, Counter((p['id'],p['color']) for p in self.subset))
        self.assertFalse(bill-quantities('cytron-haus.csv'))
        report = check(self.local, read('cytron-schrank.csv'))
        self.assertEqual({**report, 'step_ends':[z for z,_,_ in STAGES]}, self.report)
        self.assertEqual((report['bom_lines'],report['single_stud'],report['single_stud_below']),
                         (14,0,12))
        for z,n,contacts in STAGES:
            stage = [p for p in self.local if p['z']<=z-4]
            result = check(stage, inventory(stage))
            self.assertEqual((result['parts'], result['components'], result['hanging'],
                              result['contacts']), (n,1,0,contacts), z)

    def test_acht_schritte_ldraw(self):
        steps = read('cytron-schrank.ldr').split('0 STEP\n')
        whole = [s for s in read('cytron.ldr').splitlines() if s.startswith('1 ')]
        previous_z, previous_n = 3, 0
        for step,(z,n,_) in zip(steps, STAGES, strict=True):
            expected = [s for p,s in zip(self.parts,whole,strict=True)
                        if p['group']=='cabinet' and previous_z<p['z']<=z]
            actual = []
            for row in step.splitlines():
                if row.startswith('1 '):
                    t = row.split()
                    t[2:5] = [str(int(v)+offset) for v,offset in zip(t[2:5], (700,-32,400))]
                    actual.append(' '.join(t))
            self.assertEqual(len(actual), n-previous_n)
            # Auch innerhalb der Sammelschritte die Schichten von unten nach oben.
            self.assertEqual(expected, actual)
            previous_z, previous_n = z, n
