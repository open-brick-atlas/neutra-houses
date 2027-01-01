"""Decode the MPD structure independently of the downloader and viewer."""
from collections import Counter
import csv
import unittest

from studies import build, exports, validation


def parse_file(source):
    """Decode type 1 rows to (x, y, z, width, depth, height, colour, ID)."""
    blocks = [[]]
    for line in source:
        if line == '0 STEP':
            blocks.append([])
        elif line.startswith('1 '):
            fields = line.split()
            pid = fields[-1][:-4]
            pid = int(pid) if pid.isdigit() else pid
            w, d, h = validation.DIMENSIONS[pid]
            rotation = ' '.join(fields[5:-1])
            if rotation == '0 0 1 0 1 0 -1 0 0':
                w, d = d, w
            elif rotation != '1 0 0 0 1 0 0 0 1':
                raise ValueError('Unexpected part rotation')
            c, x, y, z = map(int, fields[1:5])
            blocks[-1].append(((x-10*w)/20, (z-10*d)/20, -y/8-h, w, d, h, c, pid))
    return blocks


class Downloads(unittest.TestCase):
    def test_house_and_detail_downloads(self):
        for name in ('kemper', 'lovell'):
            with self.subTest(house=name):
                details, terrain = [], []
                parts = getattr(build, name)(details, terrain=terrain)
                self.assertTrue(terrain)
                full = exports.outputs(name, parts, details, terrain=terrain)
                blocks = self.check_downloads(name, parts, details, full, terrain)
                del blocks['terrain.ldr']

                # Removing the relief must leave every other module at the same origin.
                land = {tuple(p) for p in terrain}
                house = [p for p in parts if tuple(p) not in land]
                bare = exports.outputs(name, house, details)
                self.assertEqual(blocks, self.check_downloads(name, house, details, bare))

                # The optional split never changes the complete LDraw or bill of materials.
                legacy = exports.outputs(name, parts, details)
                for ext in ('.ldr', '.csv'):
                    self.assertEqual(full[name+ext], legacy[name+ext])

    def check_downloads(self, name, parts, details, files, terrain=()):
        self.assertEqual(len(files), 3 + 2 * len(details) + (2 if terrain else 0))
        for data in files.values():
            self.assertTrue(data.endswith(b'\r\n'))
            self.assertNotIn(b'\n', data.replace(b'\r\n', b''))
        validation.verify_exports(parts, files[name+'.ldr'].decode(),
                                  files[name+'.csv'].decode())
        lines = files[name+'.mpd'].decode().splitlines()
        self.assertEqual(lines[0], f'0 FILE {name}-main.ldr')
        self.assertEqual(lines[-1], '0 NOFILE')
        blocks = {}
        for line in lines[:-1]:
            if line.startswith('0 FILE '):
                filename = line[7:]
                self.assertNotIn(filename, blocks)
                blocks[filename] = []
            else:
                blocks[filename].append(line)
        main = blocks.pop(name+'-main.ldr')
        references = [s for s in main if s.startswith('1 ')]
        self.assertEqual(references,
            ['1 16 0 0 0 1 0 0 0 1 0 0 0 1 '+key for key in blocks])
        self.assertEqual(main.count('0 STEP'), len(blocks)-1)
        expected = {name+'-shell.ldr', name+'-roof.ldr', *(d['id']+'.ldr' for d in details)}
        if terrain:
            expected.add('terrain.ldr')
            self.assertEqual(blocks['terrain.ldr'], files['terrain.ldr'].decode().splitlines())
            validation.verify_exports(terrain, files['terrain.ldr'].decode(),
                                      files['terrain.csv'].decode())
        self.assertEqual(set(blocks), expected)
        flat = Counter()
        for key, body in blocks.items():
            self.assertIn('0 Name: '+key, body)
            for step in parse_file(body):
                self.assertTrue(step)
                flat.update(step)
        self.assertEqual(flat, Counter(tuple(p[:8]) for p in parts))
        roof = parse_file(blocks[name+'-roof.ldr'])
        self.assertEqual(Counter(row for step in roof for row in step),
                         Counter(tuple(p[:8]) for p in parts if p[8]))
        for d in details:
            slug = d['id']
            body = files[slug+'.ldr'].decode().splitlines()
            self.assertEqual(blocks[slug+'.ldr'], body)
            self.assertEqual(parse_file(body),
                [[tuple(p[:8]) for p in step] for step in d['steps']])
            records = csv.DictReader(files[slug+'.csv'].decode().splitlines())
            actual = {(r['part_ldraw'], int(r['color_ldraw'])): int(r['quantity'])
                      for r in records}
            self.assertEqual(actual, Counter((str(p[7]), p[6])
                                             for step in d['steps'] for p in step))

        return blocks

    def test_malformed_details(self):
        parts = [[2, 0, 0, 1, 1, 3, 15, 3005, 0], [1, 2, 1, 1, 1, 1, 15, 3024, 1]]
        for slug, steps in [('bad/path', [[parts[0]]]), ('house', [[parts[0]]]),
                            ('empty', [[]]), ('duplicate', [[parts[0]], [parts[0]]]),
                            ('roof', [[parts[1]]])]:
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                exports.outputs('house', parts, [{'id': slug, 'steps': steps}])

    def test_invalid_terrain(self):
        base = [1, 2, 0, 1, 1, 1, 15, 3024, 0]
        bank = [1, 2, 1, 1, 1, 3, 378, 3005, 0]
        roof = [1, 2, 4, 1, 1, 1, 15, 3024, 1]
        parts = [base, bank, roof]
        for label, land, details in (
            ('repeated', [bank, bank], []),
            ('missing', [[2, *bank[1:]]], []),
            ('roof', [roof], []),
            ('overlapping detail', [bank], [{'id': 'seat', 'steps': [[bank]]}]),
            ('duplicate name', [bank], [{'id': 'terrain', 'steps': [[base]]}]),
        ):
            with self.subTest(case=label), self.assertRaises(ValueError):
                exports.outputs('house', parts, details, terrain=land)
        for duplicate in (base, bank, roof, [*bank[:8], 1]):
            with self.subTest(duplicate=duplicate), self.assertRaises(ValueError):
                exports.outputs('house', parts+[duplicate], [], terrain=[bank])
