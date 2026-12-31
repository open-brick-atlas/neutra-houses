"""Reassemble the two Cytron modules independently of the export helpers."""
import csv
import json
import unittest
from collections import Counter

from audit import check, lift_interface
from cytron import inventory, region
from test_cytron import read


def quantities(name):
    rows = csv.DictReader(read(name).splitlines())
    return Counter({(r['id'], int(r['color'])): int(r['count']) for r in rows})


class Modules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads(read('cytron.json'))
        cls.stats = doc['report']['modules']
        cls.parts = doc['parts']
        moving = {'roof', 'chimney', 'lights'}
        cls.house = [p for p in cls.parts if p['group'] not in moving]
        cls.roof = [p for p in cls.parts if p['group'] in moving]
        cls.flat = [dict(p, z=p['z']-21) for p in cls.roof]

    def test_module_bills_and_connections(self):
        for key, items, path in [('house', self.house, 'cytron-haus.csv'),
                                 ('roof', self.flat, 'cytron-dach.csv')]:
            with self.subTest(module=key):
                result = check(items, read(path))
                self.assertEqual(result, self.stats[key])
                self.assertEqual((result['components'], result['hanging']), (1, 0))
        self.assertEqual(quantities('cytron-haus.csv') + quantities('cytron-dach.csv'),
                         quantities('cytron.csv'))
        self.assertEqual(self.stats['roof']['single_stud'], 0)
        self.assertEqual(self.stats['roof']['single_stud_below'], 0)

    def test_roof_connected_before_finishing(self):
        core = [p for p in self.flat if p['z'] < 2]
        self.assertTrue(all(p['top'] and p['h'] == 1 for p in core))
        result = check(core, inventory(core))
        self.assertEqual(result, self.stats['core'])
        self.assertEqual((result['components'], result['hanging'], result['single_stud']), (1, 0, 0))

    def test_separation_plane(self):
        pads = [[0,5,1,2], [0,29,1,2], [12,22,2,1], [42,23,1,2], [29,43,1,2], [42,49,1,2]]
        result = lift_interface(self.house, self.roof, 21, region(pads), clearance=1)
        self.assertEqual(dict(result, pads=pads), self.stats['interface'])
        self.assertEqual((result['studs'], result['resting_only'], result['lower_plates']), (12, 20, 26))
        self.assertGreaterEqual(result['min_bearing'], 2)
        self.assertGreaterEqual(result['bearing_cells'], 419)

    def test_mpd_placement_and_steps(self):
        lines = read('cytron.mpd').splitlines()
        self.assertEqual(lines[-1], '0 NOFILE')
        blocks = {}
        for line in lines[:-1]:
            if line.startswith('0 FILE '):
                name = line[7:]
                self.assertNotIn(name, blocks)
                blocks[name] = []
            elif line.startswith('1 ') or line == '0 STEP':
                blocks[name].append(line)
        self.assertEqual(list(blocks), ['cytron.mpd', 'haus.ldr', 'dach.ldr'])
        self.assertEqual(blocks['cytron.mpd'], [
            '1 16 0 0 0 1 0 0 0 1 0 0 0 1 haus.ldr', '0 STEP',
            '1 16 0 -168 0 1 0 0 0 1 0 0 0 1 dach.ldr'])

        # Compare each translated component to its exact single-file placements.
        original = [s for s in read('cytron.ldr').splitlines() if s.startswith('1 ')]
        by_part = {id(p): line for p,line in zip(self.parts, original, strict=True)}
        for name, items, lift in [('haus.ldr', self.house, 0), ('dach.ldr', self.roof, 168)]:
            expected = []
            last = None
            for p in items:
                if last is not None and last != p['z']:
                    self.assertGreater(p['z'], last)
                    expected.append('0 STEP')
                last = p['z']
                tokens = by_part[id(p)].split()
                tokens[3] = str(int(tokens[3]) + lift)
                expected.append(' '.join(tokens))
            self.assertEqual(blocks[name], expected)
