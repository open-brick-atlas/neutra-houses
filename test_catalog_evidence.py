"""Pin both source files and compare the studies subset to the reviewed CSV."""
import csv
from hashlib import sha256
from pathlib import Path
import unittest

ROOT = Path(__file__).parent


def catalogue(path):
    lines = path.read_bytes().splitlines()
    rows = list(csv.DictReader(line.decode('utf-8') for line in lines))
    return lines[0], {(row['id'], row['color']): line
                      for row, line in zip(rows, lines[1:], strict=True)}


class CatalogueEvidence(unittest.TestCase):
    def test_pinned_sources(self):
        for name, digest in (
            ('evidence.csv', 'fa7e175076cb5067a136da41f67e2c25cd58b5811fde8c0270f3bde8a138e78d'),
            ('rebrickable.sha256', '5c53bfa08137a975dded16e92670793900edc6f5cdcbc1f1d988393bdf3d32f2'),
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
