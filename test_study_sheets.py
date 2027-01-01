"""Plan, section, dimensions and bilingual consistency checks."""
import re
import unittest
from xml.etree import ElementTree as ET

from studies import build, sheets


class SheetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.houses = {'kemper': build.kemper(), 'lovell': build.lovell()}

    def test_sheets_and_translations(self):
        for name, parts in self.houses.items():
            for kind in range(6):
                with self.subTest(house=name, kind=kind):
                    images = [sheets.draw(parts, name, kind, en) for en in (False, True)]
                    self.assertNotEqual(*images)
                    geometry = []
                    for svg in images:
                        self.assertTrue(svg.startswith('<svg '))
                        self.assertNotIn('href=', svg)
                        root = ET.fromstring(svg)
                        self.assertEqual(root.get('viewBox'), '0 0 1200 800')
                        self.assertEqual((root.get('width'), root.get('height')), ('1200', '800'))
                        self.assertTrue(root.find('{*}title').text)
                        self.assertEqual(len(root.findall('.//{*}circle')),
                                         2 * len(sheets.MARKS[name][kind]))
                        geometry.append([(tag.tag, tag.attrib) for tag in root.iter()])
                    self.assertEqual(*geometry)

    def test_scale_and_lattice(self):
        for name, parts in self.houses.items():
            w, d, h = [max(p[i]+p[i+3] for p in parts) for i in range(3)]
            for kind in range(6):
                with self.subTest(house=name, kind=kind):
                    svg = sheets.draw(parts, name, kind, True)
                    width = w if kind < 4 else d
                    length = d if kind < 3 else h
                    ratio = 1 if kind < 3 else .4
                    self.assertIn(f'{width} studs  ·  {width*.4:g} m', svg)
                    self.assertIn(f'{length*ratio*.4:g} m', svg)
                    u, v = map(float, re.search(r'scale\(([\d.]+) ([\d.]+)\)', svg).groups())
                    self.assertAlmostEqual(v/u, ratio, places=6)
                    bars = ET.fromstring(svg).findall('.//{*}rect[@height="9"]')
                    self.assertAlmostEqual(sum(float(bar.get('width')) for bar in bars),
                                           u*25, places=2)
                    for a, b, _ in sheets.MARKS[name][kind]:
                        self.assertTrue(0 <= a < width and 0 <= b < length)

    def test_visible_faces_and_section_clipping(self):
        # The west elevation selects the nearest face. The section removes the
        # foreground and darkens only the material intercepted by the cut.
        west, cut = sheets.CUT['kemper']-1, sheets.CUT['kemper']
        parts = [[west, 0, 0, 1, 1, 3, 70, 3005, 0],
                 [cut, 0, 0, 1, 1, 3, 15, 3005, 0],
                 [cut+1, 1, 0, 1, 1, 3, 47, 3005, 0]]
        for order in [parts, parts[::-1]]:
            facade = sheets._project(order, 'kemper', 4)[0]
            section = sheets._project(order, 'kemper', 5)[0]
            self.assertEqual(facade[0, 1], (sheets.TINT[70], west))
            self.assertEqual(section[0, 1], (sheets.INK, cut))
            self.assertEqual(section[1, 1], (sheets.TINT[47], cut+1))

    def test_water_at_each_plan_height(self):
        parts = self.houses['kemper']
        ground = sheets._project(parts, 'kemper', 0)[0]
        roof = sheets._project(parts, 'kemper', 2)[0]
        water = sheets.TINT[build.WATER]
        self.assertEqual(ground[9, 18][0], water)
        self.assertNotEqual(roof[9, 18][0], water)
        self.assertNotEqual(ground[33, 47][0], water)
        self.assertEqual(roof[33, 47][0], water)

    def test_living_floor(self):
        parts = self.houses['lovell']
        ground = sheets._project(parts, 'lovell', 0)[0]
        living = sheets._project(parts, 'lovell', 1)[0]
        self.assertEqual(ground[28, 26][0], sheets.TINT[build.WATER])
        self.assertEqual(living[28, 26][0], sheets.TINT[build.WHITE])
        self.assertEqual(living[54, 35][0], sheets.TINT[build.GLASS])
