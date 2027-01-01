"""Cross-check lettering, drawing geometry and PDF links without a PDF renderer."""
import json
import re
import unittest
from xml.etree import ElementTree as ET

import english_plans as en
import plaene


def title_block_width(text, size, style):
    """Conservative Helvetica / Helvetica Bold width bound in mm for CI.

    Group the wider letters separately. No ReportLab or system fonts are
    required on the test runner. Courier uses a fixed 0.6 em advance.
    """
    _, _, mono, _, spacing = style

    def advance(c):
        if mono:
            return .6
        if c in 'MWmw%@':
            return 1.02
        if c in ' .,/ilI·':
            return .28
        if c in ':jft':
            return .34
        if c == 'r':
            return .4
        if c in 'acesvxz':
            return .56
        if c.islower() or c.isdigit():
            return .62
        return .83

    return size * sum(map(advance, text)) + spacing * (len(text)-1)


class EnglishPlans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.originals = list(plaene.sheets())
        cls.drawings = en.sheets()

    def test_lettering_and_geometry(self):
        titles = ['Floor plan', 'Roof and garden', 'West and east', 'Sections A and B',
                  'Interior · Bookcase', 'Fireplace and cabinets', 'Cabinet divider']
        self.assertEqual([s.title for s in self.drawings], titles)
        for name, sheet, source in zip(en.NAMES, self.drawings, self.originals, strict=True):
            with self.subTest(sheet=name):
                actual = (en.ROOT/name).read_bytes()
                self.assertTrue(actual == sheet.svg().encode(), f'Rebuild {name} with english_plans.py')
                root = ET.fromstring(actual)
                self.assertEqual(root.get('lang'), 'en')
                self.assertIn(sheet.title, root.findtext(en.SVG+'title'))
                self.assertIn('Original drawing', root.findtext(en.SVG+'desc'))
                self.assertEqual([n.get('href') for n in root.iter(en.SVG+'a')],
                                 [link[-1] for link in source.links])
                for item, original in zip(sheet.items, source.items, strict=True):
                    if original[0] != 'text':
                        self.assertEqual(item, original)
                        continue
                    self.assertEqual(item[:3], original[:3])
                    self.assertNotRegex(item[3], r'[äöüÄÖÜß]|\d,\d')
                    if re.fullmatch(r'[±+]?\d+,\d+( m)?', original[3]):
                        self.assertEqual(item[3], original[3].replace(',', '.'))
        with self.assertRaises(KeyError):
            en.translate('Unübersetzter Hinweis')

    def test_shared_rooms(self):
        catalogue = json.loads((en.ROOT/'rooms.json').read_text(encoding='utf-8'))
        viewer = json.loads((en.ROOT/'cytron.json').read_text(encoding='utf-8'))['rooms']
        self.assertEqual(len(catalogue), 11)
        self.assertEqual(viewer, [dict(id=key, de=r['de'], en=r['en'], viewer=r['viewer'])
                                  for key, r in catalogue.items()])
        for language, names in [('de', plaene.NAMES), ('en', en.NAMES)]:
            for n, filename in enumerate(names, 1):
                with self.subTest(sheet=filename):
                    labels = ET.parse(en.ROOT/filename).findall('.//*[@data-room]')
                    if n == 1:
                        self.assertCountEqual([el.get('data-room') for el in labels], catalogue.keys())
                    for el in labels:
                        label = catalogue[el.get('data-room')][language]
                        self.assertEqual(el.text, label.upper() if n <= 2 else label)

    def test_translation_table(self):
        labels = {item[3] for page in self.originals for i, item in enumerate(page.items)
                  if item[0] == 'text' and i not in page.rooms}
        for key in ('alt', 'neu', 'foto'):
            original = ET.parse(en.ROOT/f'ost-{key}.svg')
            labels.update(n.text for n in original.iter(en.SVG+'text'))
        self.assertFalse(set(en.LABELS) - labels)
        for label in labels:
            self.assertTrue(en.translate(label).strip())

    def test_title_block_line_width(self):
        for sheet in self.originals + self.drawings:
            for tag, pos, _, text, size, style in sheet.items:
                if tag == 'text' and 293 <= pos[0] <= 295:
                    edge = 358 if pos[1] > 256 else 404
                    width = title_block_width(text, size, style)
                    self.assertLessEqual(pos[0] + width, edge, (sheet.index, text))

    def test_pdf_matches_english_sheets(self):
        data = (en.ROOT/en.PDF).read_bytes()
        self.assertTrue(b'/Keywords (' + plaene.fingerprint(self.drawings).encode() + b')' in data,
                        'Rebuild English PDF with english_plans.py --pdf')
        self.assertTrue(b'Cytron House | Model drawings' in data)
        self.assertTrue(b'A3 landscape' in data)
        self.assertEqual(len(re.findall(rb'/Type\s*/Page\b', data)), 7)
        self.assertEqual(re.findall(rb'/URI\s*\((https:[^)]+)\)', data),
                         [link[-1].encode() for s in self.originals for link in s.links])
        for sheet in self.drawings:
            outline = sheet.title.encode('latin1').replace(b'\xb7', b'\\267')
            self.assertTrue(outline in data, sheet.title)

    def test_window_comparison(self):
        diagrams = dict(en.comparisons())
        self.assertEqual(set(diagrams), {'ost-alt-en.svg', 'ost-neu-en.svg', 'ost-foto-en.svg'})
        for name, svg in diagrams.items():
            with self.subTest(diagram=name):
                self.assertEqual((en.ROOT/name).read_bytes(), svg.encode())
                original = ET.parse(en.ROOT/name.replace('-en.svg', '.svg')).getroot()
                root = ET.fromstring(svg)
                self.assertEqual(root.get('lang'), 'en')
                self.assertIn('East window', root.findtext(en.SVG+'title'))
                self.assertIn('sill', root.findtext(en.SVG+'desc'))
                self.assertIn('Door', svg)
                self.assertNotRegex(svg, r'[äöüÄÖÜß]|\d,\d')
                for item, source in zip(root.iter(), original.iter(), strict=True):
                    self.assertEqual(item.tag, source.tag)
                    if item is not root:
                        self.assertEqual(item.attrib, source.attrib)
