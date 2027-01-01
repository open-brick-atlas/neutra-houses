"""Pin the historical and current sources and compare the studies subset to the reviewed CSV."""
import csv
from hashlib import sha256
from pathlib import Path
import unittest
import json

from catalog import recheck

ROOT = Path(__file__).parent


def catalogue(path):
    lines = path.read_bytes().splitlines()
    rows = list(csv.DictReader(line.decode('utf-8') for line in lines))
    return lines[0], {(row['id'], row['color']): line
                      for row, line in zip(rows, lines[1:], strict=True)}


class CatalogueEvidence(unittest.TestCase):
    def test_pinned_sources(self):
        for name, digest in (
            ('baseline-36be371/evidence.csv', 'fa7e175076cb5067a136da41f67e2c25cd58b5811fde8c0270f3bde8a138e78d'),
            ('baseline-36be371/rebrickable.sha256', '5c53bfa08137a975dded16e92670793900edc6f5cdcbc1f1d988393bdf3d32f2'),
            ('evidence.csv', 'ef02dbbb212fbf71c99bc74cde2e6858604ce880b0d86391e1eac55a6acefdb2'),
            ('rebrickable.sha256', 'f48bf4fbcb3a054efef0d12c95517a21e7e114473bbc396a5ab2a87aa8af5dcf'),
            ('parts.csv', '5aa5672a4f67c1f63d49d6ce6f50eb6358f36fbe8e0280cc81748adcf9dde166'),
            ('colors.csv', '07b3483add07b3d57404cddac34d2d0845303d8eff8316e5d714c76505ee72d2'),
            ('downloads.csv', 'd49d984ad1d0b689d5ad37a1002715500bae5aba94176719bcdeaa3a956f3410'),
        ):
            with self.subTest(name=name):
                data = (ROOT / 'catalog' / name).read_bytes().replace(b'\r\n', b'\n')
                self.assertEqual(sha256(data).hexdigest(), digest)

    def test_study_rows_match_complete_evidence(self):
        evidence = ROOT / 'catalog' / 'evidence.csv'
        study = ROOT / 'studies' / 'catalog.csv'
        header, verified = catalogue(evidence)
        columns, subset = catalogue(study)
        self.assertEqual(header, columns)
        for path, data, expected in ((evidence, verified, 217), (study, subset, 97)):
            self.assertEqual(len(path.read_bytes().splitlines()), expected + 1)
            self.assertEqual(len(data), expected)
        for key, row in subset.items():
            with self.subTest(part=key):
                self.assertEqual(verified[key], row)

    def test_change_log_and_assignments(self):
        folder = ROOT / 'catalog'

        def read(name):
            with (folder / name).open(encoding='utf-8', newline='') as stream:
                return list(csv.DictReader(stream))

        old = read('baseline-36be371/evidence.csv')
        new = read('evidence.csv')
        report = json.loads((folder / 'recheck.json').read_bytes())
        self.assertEqual(recheck.check_mappings(new, folder), report['historical_bricklink_pairs'])
        self.assertEqual(len(new), report['evidence_rows'])
        self.assertEqual(sum(bool(r['rb_part']) for r in new), 216)
        self.assertEqual(sum(int(r['set_count']) > 0 for r in new), 207)
        self.assertEqual([r['id'] for r in new if not r['rb_part']], ['2454b'])
        changes = []
        increases = 0
        for before, after in zip(old, new, strict=True):
            for field in recheck.FIELDS:
                if before[field] == after[field]:
                    continue
                self.assertIn(field, ('set_count', 'example_set'))
                if field == 'set_count':
                    self.assertGreater(int(after[field]), int(before[field]))
                    self.assertGreater(int(before[field]), 0)
                    increases += 1
                else:
                    self.assertEqual((after['id'], after['color'], before[field], after[field]),
                                     ('4032a', '330', '31222-1', '11519-1'))
                changes.append(dict(id=before['id'], color=before['color'], field=field,
                                    before=before[field], after=after[field]))
        self.assertEqual(changes, read('recheck-diff.csv'))
        self.assertEqual((len(changes), increases), (167, 166))
        self.assertEqual((report['changed_fields'], report['set_count_increases']),
                         (len(changes), increases))
        self.assertEqual(report['changed_rows'], len({(r['id'], r['color']) for r in changes}))
        self.assertEqual(report['status_changes'], 0)
        self.assertEqual(report['missing_previous_examples'], [])

    def test_download_metadata(self):
        folder = ROOT / 'catalog'
        report = json.loads((folder / 'recheck.json').read_bytes())
        with (folder / 'downloads.csv').open(encoding='utf-8', newline='') as stream:
            meta = list(csv.DictReader(stream))
        manifest = (folder / 'rebrickable.sha256').read_text().splitlines()
        self.assertEqual([r['filename'] for r in meta], [line.split()[1] for line in manifest])
        self.assertEqual({name + '.csv.gz' for name in recheck.SCHEMA}, {r['filename'] for r in meta})
        for row in meta:
            name = row['filename'].split('.')[0]
            self.assertEqual(int(row['records']), report['rows'][name])
            self.assertEqual(row['gzip_utc'], report['gzip_utc'][name].replace('+00:00', 'Z'))
            self.assertLessEqual(row['gzip_utc'], row['last_modified_utc'])
            self.assertLessEqual(row['last_modified_utc'], row['response_utc'])
