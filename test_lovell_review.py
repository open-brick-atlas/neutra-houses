"""Lovell survey cross-checks, in the local HABS grid above the pool walk."""
import unittest

from studies import build


class LovellReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study = []
        cls.parts = build.lovell(study_seat=cls.study,terrain=False)
        cls.cells = {(i-16, j-4, k-3): c
                     for x, y, z, w, d, h, c, *_ in cls.parts
                     for i in range(x, x+w) for j in range(y, y+d) for k in range(z, z+h)}

    def test_survey_dimensions(self):
        # HABS report pp. 2–5. Measure the envelope above the plinth.
        xs = [x for x, y, z in self.cells if z >= 0]
        self.assertEqual((min(xs), max(xs)+1), (-14, 85))
        self.assertAlmostEqual((max(xs)+1-min(xs))*.4 - 130*.3048, -.024)
        north, south = (max(z+1 for x, y, z in self.cells if x == 6 and y == edge)
                        for edge in (0, 31))
        self.assertEqual((north, south), (67, 63))
        self.assertAlmostEqual((north-south)*.16 - 2.25*.3048, -.0458)
        stack = {(x, y) for x, y, z in self.cells if z == 71}
        self.assertEqual(stack, build.region((27, 27, 31, 29)))
        self.assertEqual(48-max(x+1 for x, y in stack), round(22.5*.3048/.4))
        self.assertEqual(32-max(y+1 for x, y in stack), round(3.5*.3048/.4))
        self.assertEqual(max(z+1 for x, y, z in self.cells)-south, round((4+7/12)*.3048/.16))

    def test_glazing_step(self):
        # UCLA 4 / HABS 6 south and east. Probe inside each pane, clear of posts.
        def sill(x, y):
            return min(z for i, j, z in self.cells if (i, j) == (x, y)
                       and z >= 24 and self.cells[i, j, z] == build.GLASS)
        self.assertEqual([sill(x, 31) for x in (33, 37, 41, 45)], [28, 28, 36, 36])
        self.assertEqual([sill(47, y) for y in (21, 25, 29)], [52, 52, 36])
        ratio = (sill(45, 31)-sill(33, 31))*.16/(16*.4)
        for observed in (49/243, 54/278):
            self.assertLess(abs(ratio-observed), .02)

    def test_master_bath_skylight(self):
        # Skylight dimensions are outside the curb. Check both deck layers
        # separately so opaque plates under transparent parts cannot pass.
        w, d = (round(feet*.3048/.4) for feet in (7+7/12, 8+10/12))
        x = round((13+9/12)*.3048/.4)
        y = 32-round((11+8/12)*.3048/.4)-d
        frame = build.region((x, y, x+w, y+d))
        clear = build.region((x+1, y+1, x+w-1, y+d-1))
        for k in (61, 62):
            self.assertEqual({p for p in frame if (*p, k) not in self.cells}, clear)
        for i, j in clear:
            self.assertEqual(self.cells[i, j, 70], build.GLASS)
        self.assertTrue(all(self.cells[i, 22, 66] == build.GLASS for i in range(11, 15)))

    def test_study_and_lighting(self):
        # HABS 5 and 8, UCLA photograph zz00294m9z.
        seat = {(i-16, j-4) for x, y, z, w, d, h, c, *_ in self.study
                if c == build.GREEN and z == 49
                for i in range(x, x+w) for j in range(y, y+d)}
        self.assertEqual(seat, build.region((21, 16, 29, 18), (21, 18, 23, 23)))
        self.assertTrue(all(part in self.parts for part in self.study))
        self.assertTrue(all(self.cells[i, 14, 39] == build.STONE for i in range(24, 59)))
