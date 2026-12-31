"""Planprüfungen mit der Standardbibliothek, auch ohne PDF-Renderer."""
import json
import re
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

import plaene
from ansichten import sichtflaechen

SVG = '{http://www.w3.org/2000/svg}'
PHOTO = 'https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-{}.jpg'
SOURCES = ((47, 48, 49), (47, 39, plaene.INSTITUTE),
           (3, plaene.INSTITUTE, plaene.GETTY), (48, 49, 54), (PHOTO.format(3), 35, 47),
           (PHOTO.format(2), PHOTO.format(3), 35))


def links(i):
    return [plaene.DOSSIER + str(v) if isinstance(v, int) else v for v in SOURCES[i]]


class Plaene(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = json.loads((plaene.ROOT/'cytron.json').read_bytes())['parts']
        cls.drawings = list(plaene.sheets())

    def test_svg_blattmass_und_quellen(self):
        self.assertEqual(len(self.drawings), 6)
        for i, (sheet, scale) in enumerate(zip(self.drawings, (100, 100, 100, 50, 25, 25), strict=True)):
            name = f'cytron-a0{i+1}.svg'
            with self.subTest(blatt=name):
                data = (plaene.ROOT/name).read_bytes()
                self.assertEqual(sheet.svg().encode(), data, f'{name} mit plaene.py neu erzeugen')
                page = ET.fromstring(data)
                self.assertEqual([page.get(k) for k in ('width', 'height', 'viewBox')],
                                 ['420mm', '297mm', '0 0 420 297'])
                title = page.findtext(SVG+'title')
                self.assertIn(f'Cytron House · A–0{i+1}', title)
                self.assertIn(plaene.TITLES[i], title)
                labels = [el.text for el in page.iter(SVG+'text')]
                self.assertIn(f'1 : {scale}', labels)
                self.assertIn(f'{scale/10:g} m'.replace('.',','), labels)
                self.assertEqual([a.get('href') for a in page.iter(SVG+'a')], links(i))
                bar = [(float(r.get('x')), float(r.get('width'))) for r in page.iter(SVG+'rect')
                       if r.get('y') == '277' and r.get('height') == '2.1']
                self.assertEqual(bar, [(18+10*j, 10) for j in range(10)])

    def test_web_und_readme(self):
        html = (plaene.ROOT/'index.html').read_text(encoding="utf-8")
        readme = (plaene.ROOT/'README.md').read_text(encoding="utf-8")
        for name in [*plaene.NAMES, plaene.PDF, "perspektive.svg", "perspektive.webp"]:
            self.assertIn(name, html)
            self.assertIn(name, readme)
        ids = re.findall(r' id="([^"]+)"', html)
        self.assertEqual(len(set(ids)), len(ids))
        for url in re.findall(r'(?:href|src)="([^"]+)"', html):
            if url.startswith("#"):
                self.assertIn(url[1:], ids)
            elif url.startswith("?"):
                self.assertIn(url, ("?ansicht=ost", "?ansicht=west", "?ansicht=regal",
                                    "?ansicht=kamin", "?ansicht=wohnecke"))
            elif not url.startswith("https://"):
                self.assertTrue((plaene.ROOT/urlsplit(url).path).exists(), url)
        for page in [3, 34, 47, 48, 49, 54, 56, 79]:
            self.assertIn(plaene.DOSSIER+str(page), html)
            self.assertIn(plaene.DOSSIER+str(page), readme)

    def test_pdf_passt_zum_plansatz(self):
        # ReportLab legt diese Einträge außerhalb der komprimierten Seiteninhalte ab.
        data = (plaene.ROOT/plaene.PDF).read_bytes()
        self.assertTrue(data.startswith(b'%PDF-') and data.rstrip().endswith(b'%%EOF'))
        self.assertIn(b'/Keywords (' + plaene.fingerprint(self.drawings).encode() + b')', data)
        self.assertEqual(len(re.findall(rb'/Type\s*/Page\b', data)), 6)
        boxes = re.findall(rb'/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)\s*\]', data)
        self.assertEqual(len(boxes), 6)
        for box in boxes:
            self.assertEqual([round(float(n)*25.4/72, 2) for n in box], [420, 297])
        self.assertEqual(re.findall(rb'/URI\s*\((https:[^)]+)\)', data),
                         [url.encode() for i in range(6) for url in links(i)])

    def test_innenstudie(self):
        for name, generator, i in [('regal.svg', plaene.study_svg, 4), ('kamin.svg', plaene.kamin_svg, 5)]:
            with self.subTest(datei=name):
                data = (plaene.ROOT/name).read_bytes()
                self.assertEqual(data, generator().encode())
                study = ET.fromstring(data)
                self.assertEqual(study.get('viewBox'), '22 34 252 112')
                self.assertFalse(list(study.iter(SVG+'image')))
                self.assertFalse(list(study.iter(SVG+'text')))
                self.assertIn(name, (plaene.ROOT/'index.html').read_text(encoding='utf-8'))
                # Dasselbe Linienbild steht über den bemaßten Ansichten.
                self.assertIn('\n'.join(data.decode().splitlines()[3:-1]), self.drawings[i].svg())

    def test_kaminquerschnitt(self):
        drawing = ET.fromstring(self.drawings[5].svg())
        # Bei 1:25 ist eine Noppe 16 mm und eine Lage 6,4 mm. In C–C
        # liegt die Vorderkante der Platte 16 mm vor der Haubenkante.
        blocks = [(float(r.get('x')),float(r.get('y')),float(r.get('width')),float(r.get('height')))
                  for r in drawing.iter(SVG+'rect') if 160<=float(r.get('y'))<256]
        section = [(x,y,w,h) for x,y,w,h in blocks if 210<=x<258]
        self.assertCountEqual(section,[(210,249.6,32,6.4),(210,243.2,16,6.4),(226,243.2,32,6.4)]
            + [(210,y,16,6.4) for y in (217.6,224,230.4,236.8)]
            + [(210,y,32,19.2) for y in (160,179.2,198.4)])
        # In der Vorderansicht stehen die beiden Schränke links vom Kamin.
        self.assertEqual(sorted(x for x,y,w,h in blocks if y==224 and (w,h)==(32,19.2)),[36,68])
        self.assertEqual(sorted(x for x,y,w,h in blocks if y==243.2 and w==64),[36,100])
        self.assertIn('A–06', self.drawings[0].svg())

    def test_regalprojektion(self):
        drawing = ET.fromstring(self.drawings[4].svg())
        # Die hellen Rechtecke in der unteren Ansicht zeigen nur Buchgruppen.
        # In 1:25 entsprechen 16 mm genau einer Noppe, Norden liegt links.
        blocks = [(float(r.get('x')),float(r.get('y')),float(r.get('width')))
                  for r in drawing.iter(SVG+'rect')
                  if r.get('height')=='6.4' and r.get('fill')==plaene.BLUE['soft']]
        actual = [(x+16*i,y) for x,y,w in blocks for i in range(round(w/16))]
        expected = [(36+16*i,179.2) for i in range(14)]
        expected += [(148+16*i,y) for i in range(5) for y in (192,204.8,217.6)]
        self.assertCountEqual(actual, expected)

    def test_vorderste_flaechen(self):
        for west in (True, False):
            with self.subTest(west=west):
                grid = {}
                for a,b,lo,hi,face in sichtflaechen(self.parts, west):
                    for x in range(a,b):
                        for z in range(lo,hi):
                            self.assertNotIn((x,z), grid)
                            grid[x,z] = face[:3]
                self.assertEqual(len(grid), 879)
                self.assertEqual(grid[1,5], (0,'walls',47) if west else (-37,'walls',70))
                self.assertEqual(grid[42,5], (19,'walls',15) if west else (-50,'walls',72))
                self.assertEqual({x for x,z in grid if z == 24 and grid[x,z][1] == 'lights'},
                                 {3,4,36,37})  # Beide Badoberlichter liegen hintereinander.

    def test_schnitte_wohnraum_und_baeder(self):
        def cut(x, start, end):
            return {(y,z): p['color'] for p,a,b in plaene.section_parts(self.parts, x, start, end)
                    for y in range(a,b) for z in range(p['z'], p['z']+p['h'])}

        a = cut(21.5, 10, 39)
        self.assertEqual({y for y,z in a if z == 23}, set(range(16,34)))
        self.assertEqual([a[19,4], a[30,4], a[30,11], a[30,12], a[30,18]], [47,70,70,47,15])
        b = cut(4.5, 9, 29)
        self.assertEqual({y for y in range(9,29) if (y,21) not in b}, {15,16,22,23})
        for y in (15,16,22,23):
            self.assertEqual([b[y,z] for z in (22,23,24)], [47,47,47])
