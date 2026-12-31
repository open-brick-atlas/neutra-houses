from fractions import Fraction as F
import unittest

from raster import projiziere


class RasterTest(unittest.TestCase):
    def test_ein_fuss_je_noppe(self):
        for achse in ("x", "y"):
            self.assertEqual(projiziere(12, F("38.1"), achse), (8, 1, 0))

    def test_zwei_fuss_je_fuenf_platten(self):
        self.assertEqual(projiziere(24, F("38.1"), "z"), (16, 5, 0))

    def test_halbe_schritte(self):
        self.assertEqual(projiziere(6, F("38.1"), "x"), (4, 1, 4))
        self.assertEqual(projiziere(-6, F("38.1"), "x"), (-4, -1, -4))

    def test_ungueltiger_massstab(self):
        for n in (0, -1):
            with self.assertRaises(ValueError):
                projiziere(12, n, "z")


    def test_cytron_1_50(self):
        for achse, zoll, n, fehler in [
            ("x", 804, 51, "-0.432"),
            ("y", 677, 43, "0.084"),
            ("z", 126, 20, "-0.008"),
        ]:
            with self.subTest(achse=achse):
                self.assertEqual(projiziere(zoll, 50, achse)[1:], (n, F(fehler)))

    def test_vdl_achsen(self):
        for nenner, schritte in [("41.275", 3), ("30.95625", 4)]:
            self.assertEqual(projiziere(39, F(nenner), "x")[1:], (schritte, 0))


if __name__ == "__main__":
    unittest.main()
