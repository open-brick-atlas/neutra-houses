"""Small CSVs exercise the joins without any access to a catalogue server."""
import csv
import gzip
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from catalog import recheck


class Recheck(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.manifest = self.root / 'rebrickable.sha256'
        self.input = self.root / 'input.csv'
        (self.root / 'parts.csv').write_text(
            'ldraw,rebrickable,bricklink,ldraw_name\n1,1,1,\n2454b,,2454,Blocked\n')
        (self.root / 'colors.csv').write_text('ldraw,rebrickable,bricklink,name\n47,47,12,Clear\n')
        self.rows = {
            'parts': ['1,Plate,4,Plastic', '2454b,Hollow studs,4,Plastic'],
            'colors': ['47,Clear,ffffff,True,2,2,2010,2020'],
            'sets': ['20-1,ordinary,2020,1,1,', '10-1,spare,2010,1,1,',
                     'SPECIAL-1,special,2010,746,1,'],
            'inventories': ['A,1,20-1', 'B,2,20-1', 'C,1,10-1',
                            'D,1,SPECIAL-1', 'E,1,fig-014'],
            'elements': ['21,1,47,', '2,1,47,', '5,2454b,47,'],
            'inventory_parts': ['A,1,47,4,False,', 'A,1,47,1,True,',
                                'B,1,47,2,False,', 'C,1,47,2,True,',
                                'D,1,47,2,False,', 'E,1,47,2,False,',
                                'B,2454b,47,1,False,'],
        }
        with self.input.open('w', newline='', encoding='utf-8') as out:
            writer = csv.writer(out)
            writer.writerow(recheck.FIELDS)
            writer.writerow('1,47,Plate,Clear,1,47,1,12,1,20-1,,,no'.split(','))
            writer.writerow('2454b,47,Blocked,Clear,,47,2454,12,0,,,,yes'.split(','))

    def export(self):
        hashes = []
        for name, rows in self.rows.items():
            body = '\n'.join([recheck.SCHEMA[name].replace(' ', ','), *rows])
            data = gzip.compress(body.encode(), mtime=100)
            path = self.root / (name + '.csv.gz')
            path.write_bytes(data)
            hashes.append(sha256(data).hexdigest() + '  ' + path.name)
        self.manifest.write_text('\n'.join(hashes) + '\n', encoding='ascii')

    def test_set_semantics_and_unmapped_mould(self):
        self.export()
        (plate, unmapped), changes, info = recheck.audit(self.root, self.input, self.manifest, self.root)
        self.assertEqual((plate['set_count'], plate['example_set'], plate['special']),
                         ('2', '10-1', 'SPECIAL-1'))
        self.assertEqual((plate['elements'], plate['bl_known']), ('2|21', 'no'))
        self.assertEqual((unmapped['name'], unmapped['set_count'], unmapped['elements']),
                         ('Blocked', '0', ''))
        self.assertEqual(info['external_minifigure_inventories'], 1)
        self.assertEqual(info['changed_rows'], 1)
        self.assertEqual({row[2] for row in changes},
                         {'set_count', 'example_set', 'elements', 'special'})

    def test_constraints_outside_requested_pairs(self):
        for table, line in [('inventory_parts', 'X,2454b,47,1,False,'),
                            ('inventory_parts', 'A,1,47,1,True,'),
                            ('inventory_parts', 'E,1,47,0,True,'),
                            ('elements', '310,nonexistent,47,'),
                            ('elements', '311,2454b,99,'),
                            ('inventories', 'X,1,nonexistent'),
                            ('colors', self.rows['colors'][0])]:
            with self.subTest(table=table, line=line):
                self.rows[table].append(line)
                self.export()
                self.rows[table].pop()
                with self.assertRaises(ValueError):
                    recheck.audit(self.root, self.input, self.manifest, self.root)

    def test_manifest(self):
        self.export()
        (self.root / 'colors.csv.gz').write_bytes(b'wrong')
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            recheck.audit(self.root, self.input, self.manifest, self.root)
        for text in ('', 'a'*64 + '  ../colors.csv.gz', self.manifest.read_text()*2):
            self.manifest.write_text(text)
            with self.assertRaises(ValueError):
                recheck.verify_files(self.root, self.manifest)
