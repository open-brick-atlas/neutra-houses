"""Offline checks picked up by the existing unittest workflow."""
import csv
import gzip
import json
import tempfile
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
from collections import Counter

from audit import check, read_inventory
from catalog_check import DATA, ROOT, changes, evidence, exports, status
from catalog_model import proposal, replace
from catalog_refresh import known_colors, rebrickable
from cytron import ldraw, modules


class Catalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bill = read_inventory((ROOT/'cytron.csv').read_text(encoding='utf-8'))
        cls.rules = changes(DATA/'changes.csv')
        cls.cat = evidence(DATA)
        cls.resolved = read_inventory((DATA/'resolved.csv').read_text(encoding='utf-8'))

    def test_complete_review(self):
        self.assertEqual((len(self.bill), self.bill.total()), (212, 1691))
        flagged = {k for k in self.bill if status(self.cat[k]) != 'confirmed'}
        self.assertEqual(flagged, set(self.rules))
        self.assertEqual((len(flagged), sum(self.bill[k] for k in flagged)), (10, 31))
        self.assertEqual(set(self.cat), self.bill.keys() | self.resolved.keys())
        self.assertEqual((len(self.resolved), self.resolved.total()), (207, 1720))
        for key in self.resolved:
            r = self.cat[key]
            self.assertTrue(r['example_set'] and int(r['set_count']) > 0)
            self.assertEqual(r['bl_known'], 'yes')
        for key in [('41539',378), ('3036',378), ('3034',378), ('4162',3)]:
            self.assertEqual(self.resolved[key], self.bill[key] + (14 if key[0]=='3034' else 0))
        self.assertEqual(status(self.cat['3035',378]), 'element-only')
        self.assertEqual(status(self.cat['14769',47]), 'special-only')
        self.assertEqual(status(self.cat['2454b',47]), 'mould-review')

    def test_frozen_exports(self):
        for name, body in exports(self.bill, self.cat, self.rules).items():
            with self.subTest(file=name):
                self.assertEqual((DATA/name).read_bytes(), body.encode(), f'Stale {name}')

    def test_import_round_trip(self):
        with (DATA/'rebrickable.csv').open(encoding='utf-8', newline='') as f:
            rows = csv.reader(f)
            self.assertEqual(next(rows), ['Part','Color','Quantity'])
            rb = [(p, int(c), int(q)) for p, c, q in rows]
        root = ET.parse(DATA/'bricklink.xml').getroot()
        self.assertEqual(root.tag, 'INVENTORY')
        bl = []
        for item in root:
            self.assertEqual(item.tag, 'ITEM')
            self.assertEqual([x.tag for x in item], ['ITEMTYPE','ITEMID','COLOR','MINQTY'])
            self.assertEqual(item[0].text, 'P')
            bl.append((item[1].text, int(item[2].text), int(item[3].text)))
        for site, lines in [('bl', bl), ('rb', rb)]:
            lots = {(p,c): q for p,c,q in lines}
            self.assertEqual(len(lines), len(lots))
            expected = Counter()
            for key, n in self.resolved.items():
                r = self.cat[key]
                expected[r[site+'_part'], int(r[site+'_color'])] += n
            self.assertEqual(lots, expected)
            self.assertEqual(sum(lots.values()), 1720)
        self.assertIn(('4032',155,63), bl)
        self.assertIn(('4032a',326,63), rb)
        self.assertIn(('2454',12,3), bl)
        self.assertIn(('46212',47,3), rb)
        self.assertIn(('6141',326,29), rb)
        self.assertIn(('4073',155,29), bl)
        self.assertIn(('4162',39,15), bl)

    def test_unresolved_changes_fail(self):
        for key in [('3035',378), ('2454b',47), ('unknown',15), ('3001',999)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                exports(Counter({key:1}), self.cat, {})
        for change in [dict(bl_known='no'), dict(set_count='0')]:
            key = '3034',378
            broken = {**self.cat, key: dict(self.cat[key], **change)}
            with self.assertRaisesRegex(ValueError, 'unconfirmed'):
                exports(Counter({('3035',378):1}), broken, self.rules)

    def test_other_bill_and_aggregation(self):
        bill = Counter({('3034',378):2, ('3035',378):3})
        result = exports(bill, self.cat, self.rules)
        self.assertEqual(result['rebrickable.csv'], 'Part,Color,Quantity\n3034,378,8\n')
        self.assertIn('<MINQTY>8</MINQTY>', result['bricklink.xml'])

    def test_known_not_all(self):
        page = ('<title>Tile : Part 3069 | BrickLink</title>'
                '<div data-tab="All" data-color="48" data-name="Sand Green">'
                '<div data-tab="Known" data-color="12" data-name="Trans-Clear">')
        self.assertEqual(known_colors(page, '3069'), {'12':'Trans-Clear'})
        for bad in [page.replace('Known','All'), 'Access denied', page.replace('3069','3068')]:
            with self.assertRaises(ValueError):
                known_colors(bad, '3069')

    def test_set_evidence_deduplicates_versions_and_excludes_specials(self):
        tables = {
            'parts': 'part_num,name\n3035,Plate',
            'colors': 'id,name\n378,Sand Green',
            'sets': 'set_num,theme_id\nS-1,5\nDATABASE-1,746',
            'inventories': 'id,set_num\n1,S-1\n2,S-1\n3,DATABASE-1',
            'elements': 'part_num,color_id,element_id\n3035,378,123',
            'inventory_parts': ('inventory_id,part_num,color_id,quantity\n'
                                '1,3035,378,1\n2,3035,378,2\n3,3035,378,1'),
        }
        key = '3035', '378'
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in tables.items():
                (Path(tmp)/f'{name}.csv.gz').write_bytes(gzip.compress(body.encode()))
            _, _, elements, sets, special = rebrickable(Path(tmp), {key})
            self.assertEqual(elements[key], {'123'})
            self.assertEqual(sets[key], {'S-1'})
            self.assertEqual(special[key], {'DATABASE-1'})

    def test_geometry_and_roof(self):
        items = proposal()
        report = check(items, (DATA/'resolved.csv').read_text(encoding='utf-8'))
        old = json.loads((ROOT/'cytron.json').read_text(encoding='utf-8'))['report']
        self.assertEqual(report['components'], 1)
        for key in ('single_stud', 'single_stud_below', 'hanging'):
            self.assertLessEqual(report[key], old[key])
        self.assertLessEqual(report['coincident_joints'], old['coincident_joints'] + 2)
        stats = modules(items)[2]
        for key in ('house','roof'):
            self.assertEqual(stats[key]['hanging'], 0)
        self.assertEqual(json.loads(json.dumps(stats['interface'])), old['modules']['interface'])
        self.assertEqual((DATA/'proposal.ldr').read_bytes(),
                         ldraw(items, 'proposal.ldr', steps=True).encode())
        bad = dict(id='3035', color=378, w=8, d=4, h=1, top=True, rotation=0)
        with self.assertRaisesRegex(ValueError, 'Incompatible'):
            replace(bad, {('3035',378): ('3034',1,'strips')})
