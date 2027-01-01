"""Independent geometry and digital export checks for the two studies."""
import unittest

from studies import build
from studies.validation import DIMENSIONS, analyze, inventory, ldraw, verify_exports


class Contacts(unittest.TestCase):
    def test_only_vertical_contacts_join(self):
        parts = [
            [0, 0, 0, 1, 1, 1, 15, 3024, 0],
            [1, 0, 0, 1, 1, 1, 15, 3024, 0],
            [0, 0, 1, 2, 1, 1, 15, 3023, 0],
        ]
        self.assertEqual(analyze(parts[:2])['components'], 2)
        report = analyze(parts[::-1])
        self.assertEqual(report['components'], 1)
        self.assertEqual(report['contacts'], 2)
        self.assertEqual(report['floating'], 0)
        self.assertEqual(report['unsupported'], 0)

    def test_hanging_piece_and_detached_stack(self):
        parts = [
            [0, 0, 0, 1, 1, 3, 15, 3005, 0],
            [0, 0, 3, 2, 1, 1, 15, 3023, 0],
            [1, 0, 2, 1, 1, 1, 15, 3024, 0],
            [2, 0, 2, 1, 1, 1, 15, 3024, 0],
            [2, 0, 3, 1, 1, 1, 15, 3024, 0],
        ]
        report = analyze(parts)
        self.assertEqual(report['component_sizes'], [3, 2])
        self.assertEqual(report['unsupported_indices'], [2, 3])
        self.assertEqual(report['floating_indices'], [3, 4])
        self.assertEqual(report['detached_indices'], [3, 4])
        self.assertEqual(report['overlaps'], 0)

    def test_smooth_top_has_no_studs(self):
        parts = [
            [0, 0, 0, 2, 2, 1, 15, 3022, 0],
            [0, 0, 1, 2, 2, 1, 15, '3068b', 0],
            [0, 0, 2, 2, 2, 1, 15, 3022, 0],
        ]
        self.assertEqual(analyze(parts)['floating_indices'], [2])
        self.assertEqual(analyze(parts)['contacts'], 1)

    def test_three_interpenetrating_bricks(self):
        block = [0, 0, 0, 2, 4, 3, 15, 3001, 0]
        self.assertEqual(analyze([block] * 3)['overlap_pairs'], [[0, 1], [0, 2], [1, 2]])

    def test_reject_incorrect_dimensions(self):
        for pid, h in [(3004, 3), (3001, 1), (999999, 3)]:
            with self.assertRaises(ValueError):
                analyze([[0, 0, 0, 2, 4, h, 15, pid, 0]])


class Exports(unittest.TestCase):
    def test_all_reference_parts_both_axes(self):
        parts = []
        for i, (pid, (w, d, h)) in enumerate(DIMENSIONS.items()):
            parts.extend([[20*i, 0, 0, w, d, h, 15, pid, 0],
                          [20*i, 20, 0, d, w, h, 15, pid, 0]])
        verify_exports(parts, ldraw(parts, 'reference'), inventory(parts))

    def test_placements_steps_and_counts(self):
        parts = [
            [1, 2, 1, 2, 4, 3, 71, 3001, 0],
            [1, 2, 0, 4, 2, 1, 15, 3020, 0],
        ]
        ldr, csv = ldraw(parts, 'study'), inventory(parts)
        self.assertEqual(ldr.splitlines()[3:], [
            '1 15 60 -8 60 1 0 0 0 1 0 0 0 1 3020.dat',
            '0 STEP',
            '1 71 40 -32 80 0 0 1 0 1 0 -1 0 0 3001.dat',
        ])
        self.assertEqual(csv.splitlines()[1:], ['3001,71,1', '3020,15,1'])
        for old, new in [('40 -32', '41 -32'), ('40 -32', '40 -40'),
                         ('-1 0 0', '1 0 0'), ('0 STEP\r\n', ''), ('71', '15')]:
            with self.assertRaises(ValueError):
                verify_exports(parts, ldr.replace(old, new), csv)
        for bad in [csv.replace('71,1', '71,2'), csv + '3001,71,1\r\n']:
            with self.assertRaises(ValueError):
                verify_exports(parts, ldr, bad)

    def test_studies(self):
        for generate in (build.kemper, build.lovell):
            with self.subTest(house=generate.__name__):
                parts = generate()
                report = analyze(parts)
                self.assertGreater(report['parts'], 0)
                self.assertEqual(report['overlaps'], 0)
                self.assertEqual(sum(report['component_sizes']), len(parts))
                verify_exports(parts, ldraw(parts, generate.__name__), inventory(parts))
