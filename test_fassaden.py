"""Fotopunkte, publizierte Schemata und reale Spalten des Teilemodells."""
import unittest
from xml.etree import ElementTree

import fassaden as f


class Fassaden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = f.read('fotopunkte.json')
        cls.parts = f.read('cytron.json')['parts']

    def test_ablesung(self):
        for key, centre, low, high in [('east',40/75,36/75,44/75),
                                       ('west',28/69,24/69,32/69),
                                       ('interior',134/233,126/233,142/233)]:
            photo = self.data[key]
            self.assertAlmostEqual(f.fraction(photo['top_sill_base']), centre)
            self.assertEqual(f.sensitivity(photo), (low,high))
        self.assertLess(f.sensitivity(self.data['west'])[1], f.sensitivity(self.data['east'])[0])
        with self.assertRaises(ValueError):
            f.fraction([10,22,22])

    def test_bruestungen(self):
        wall = {(x, p['y'], z):p['color'] for p in self.parts if p['group']=='walls'
                for x in range(p['x'],p['x']+p['w']) for z in range(p['z'],p['z']+p['h'])}
        for key, y, a, b, sill, glass, header in [('east',30,12,26,8,6,1),
                                                  ('west',19,30,42,6,9,0)]:
            lo, hi = f.sensitivity(self.data[key])
            for x in range(a,b):
                materials = [wall[x,y,z] for z in range(4,19)]
                self.assertEqual(materials,[70]*sill+[47]*glass+[15]*header)
                self.assertTrue(lo <= materials.index(47)/len(materials) <= hi)
        for x in range(26,28):
            self.assertTrue(all(wall[x,30,z]==47 for z in range(4,19)))
        self.assertEqual(f.window(self.parts,30,12,26),(8,6,list(range(0,15,2))))
        self.assertEqual(f.window(self.parts,36,0,12),(6,9,[0,4,8,12]))
        with self.assertRaises(ValueError):
            f.window([p for p in self.parts if not (p['x']==24 and p['id']=='87552')],30,12,26)

    def test_achsen(self):
        observed, model = f.beam_comparison(self.data['west'], self.parts)
        self.assertEqual(model, [0,.25,.5,.75,1])
        # Two pixels relative to the 259-pixel span, not a length tolerance.
        for u,v in zip(observed,model,strict=True):
            self.assertLess(abs(u-v),2/259)
        bays = self.data['east_bays']
        xs = bays['main_x']
        self.assertEqual(len(xs),4)
        for a,b,x in zip(xs[:-1],xs[1:],bays['secondary_x'],strict=True):
            self.assertTrue(.30 < (x-a)/(b-a) < .35)

    def test_vergleichsgrafiken(self):
        html = (f.ROOT/'index.html').read_text(encoding='utf-8')
        for key in ('foto','alt','neu'):
            path = f.ROOT / f'ost-{key}.svg'
            self.assertIn(path.name,html)
            self.assertEqual(path.read_bytes(),f.diagram(key,self.data,self.parts).encode())
            self.assertEqual(ElementTree.parse(path).getroot().get('viewBox'),'0 0 640 314')
        for key in ('east','west','interior','east_bays'):
            self.assertIn(self.data[key]['source'],html)
