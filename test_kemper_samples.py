"""Offline cross-check against the height table exported from the NRW tile."""
import csv
from pathlib import Path
import unittest

from studies import kemper_site as site, sample_kemper as sample


class KemperSamples(unittest.TestCase):
    def test_grid_matches_archived_samples(self):
        path = Path(__file__).parent / 'studies' / 'kemper-samples.csv'
        with path.open(encoding='utf-8', newline='') as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 210)
        xy = [(int(r['x']), int(r['y'])) for r in rows]
        self.assertEqual(xy, [(x, y) for y in site.Y for x in site.X])
        self.assertEqual(len(set(xy)), len(xy))
        datum = int(rows[xy.index(sample.DATUM)]['height_cm_nhn'])
        self.assertEqual(datum, 29664)
        relative = [int(r['height_cm_nhn'])-datum for r in rows]
        self.assertEqual(relative, [int(r['relative_cm']) for r in rows])
        self.assertEqual(relative, [v for row in site.CM for v in row])

    def test_rotated_axes_and_floor(self):
        # Synthetic origin, in the centre of a metre cell.
        origin = sample.WEST+100.5, sample.NORTH-100.5
        self.assertEqual(sample.cell(origin, 0, 0), (100, 100))
        self.assertEqual(sample.cell(origin, 10, 0), (103, 102))
        self.assertEqual(sample.cell(origin, 0, 10), (98, 103))
        self.assertAlmostEqual(sample.offset(1, 0)[0], .323606798)
        self.assertAlmostEqual(sample.offset(0, 1)[0], -.235114101)
        with self.assertRaises(ValueError):
            sample.cell((sample.WEST, sample.NORTH), 0, 1)

    def test_rounding_before_differencing(self):
        origin = sample.WEST+100.5, sample.NORTH-100.5
        datum = sample.cell(origin, *sample.DATUM)

        class Grid:
            @staticmethod
            def getpixel(cell):
                return 296.644 if cell == datum else 296.656

        rows = list(sample.samples(Grid(), origin))
        self.assertEqual(rows[0], (0, 0, 29666, 2))
        self.assertIn((*sample.DATUM, 29664, 0), rows)
