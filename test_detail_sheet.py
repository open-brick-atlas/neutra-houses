"""Interior scale, depth order, stud exposure and bilingual vector checks."""
from collections import Counter
import unittest
from xml.etree import ElementTree as ET

from studies import detail_sheet as ds


class InteriorDrawing(unittest.TestCase):
    def setUp(self):
        # A smooth 2 × 2 tile covers half a 2 × 4 plate. A brick sits beside it.
        self.base = [21, 33, 6, 4, 2, 1, 15, 3020, 0]
        self.tile = [21, 33, 7, 2, 2, 1, 70, '3068b', 0]
        self.brick = [23, 33, 7, 1, 2, 3, 72, 3004, 0]
        self.parts = [self.base, self.tile, self.brick]
        self.detail = dict(title=['Bank & Regal', 'Bench & shelving'], credit='A < B',
                           steps=[[self.base], [self.tile, self.brick]])

    def test_scales_and_rotation(self):
        for front in ds.DIRECTIONS:
            self.detail['front'] = front
            with self.subTest(front=front):
                de, en = [ds.draw(self.detail,'kemper',1,lang) for lang in (False,True)]
                a,b = (4,2) if front in ('north','south') else (2,4)
                self.assertIn(f'{a} × {b} Noppen',de)
                self.assertIn(f'{a*8} × {b*8} × 12,8 mm',de)
                self.assertIn(f'{a*8} × {b*8} × 12.8 mm',en)
                self.assertIn('4 plates high',en)
                self.assertIn('3 Teile',de)
                self.assertIn('2 steps',en)
                self.assertIn('02 / I–01',de)
                self.assertIn('Bank &amp; Regal',de)
                self.assertIn('A &lt; B',en)
                roots = list(map(ET.fromstring,(de,en)))
                self.assertEqual(roots[0].get('viewBox'),'0 0 1200 800')
                self.assertNotEqual(de,en)
                self.assertEqual(*[[(el.tag,el.attrib) for el in root.iter()
                                     if not el.tag.endswith('text')] for root in roots])

    def test_exposed_studs_and_colours(self):
        svg = ds.draw(self.detail,'lovell',3)
        self.assertIn('03 / I–03',svg)
        root = ET.fromstring(svg)
        instances = root.findall('.//{*}g[@data-part]')
        self.assertEqual(Counter(el.get('data-part') for el in instances),
                         Counter(str(p[7]) for p in self.parts))
        caps = {el.get('data-part'):len(el.findall('{*}ellipse')) for el in instances}
        self.assertEqual(caps, {'3020':2, '3068b':0, '3004':2})
        for colour in (15,70,72):
            self.assertIn(ds.TINT[colour],svg)

    def test_projection_and_occlusion(self):
        boxes, sizes = ds._local(self.parts,'south')
        self.assertEqual(sizes,[4,2,4])
        self.assertEqual(ds._projection(boxes,True)[0,0][0],ds.TINT[70])
        self.assertEqual(ds._projection(boxes,True)[3,0][0],ds.TINT[15])
        self.assertEqual(ds._projection(boxes,False)[2,-4][0],ds.TINT[72])
        self.assertEqual(next(ds._back_to_front(boxes[::-1])),boxes[0])
        boxes, _ = ds._local(self.parts,'north')
        self.assertEqual(ds._projection(boxes,True)[0,0][0],ds.TINT[15])
        self.assertEqual(ds._projection(boxes,True)[3,0][0],ds.TINT[70])

    def test_translation_keeps_local_geometry(self):
        shifted = [[x+22,y-8,z+12,*rest] for x,y,z,*rest in self.parts]
        relocated = dict(self.detail,steps=[shifted[:1],shifted[1:]])
        self.assertEqual(ds.draw(self.detail,'lovell',2),ds.draw(relocated,'lovell',2))
