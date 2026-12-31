import unittest

from audit import check, lift_interface


HEADER = "id,color,count\n"
ONE = HEADER + "3024,15,1\n"
TWO = HEADER + "3024,15,2\n"


def plate(x, z, **changes):
    p = dict(id="3024", color=15, group="test", x=x, y=0, z=z,
             w=1, d=1, h=1, top=True)
    return {**p, **changes}


class AuditTest(unittest.TestCase):
    def test_fuge_und_bruecke_in_beiden_richtungen(self):
        parts = [plate(x, z) for x in (-1, 0) for z in (0, 1)]
        parts.append(plate(-1, 2, id="3023", w=2))
        for _ in range(2):
            report = check(parts, HEADER + "3023,15,1\n3024,15,4\n")
            self.assertEqual(report, dict(parts=5, bom_lines=2, components=1,
                                          connections=4, contacts=4, hanging=0,
                                          single_stud=2, single_stud_below=2,
                                          bridged_joints=1, coincident_joints=1))
            for p in parts:
                p["x"], p["y"] = p["y"], p["x"]
                p["w"], p["d"] = p["d"], p["w"]

    def test_auskragung_mit_aufgehaengtem_teil(self):
        parts = [plate(1, 1), plate(0, 2, id="3023", w=2), plate(0, 0), plate(0, 1)]
        report = check(parts, HEADER + "3024,15,3\n3023,15,1\n")
        self.assertEqual(report["hanging"], 1)
        self.assertEqual(report["contacts"], 3)

    def test_mehrere_noppen_pro_verbindung(self):
        parts = [plate(0, z, id="3023", w=2) for z in (0, 1)]
        report = check(parts, HEADER + "3023,15,2\n")
        self.assertEqual(report["contacts"], 2)
        self.assertEqual(report["connections"], 1)
        self.assertEqual(report["single_stud"], 0)

    def test_kollision_im_steininneren(self):
        with self.assertRaisesRegex(ValueError, "Kollision"):
            check([plate(0, 0, id="3001", w=4, d=2, h=3), plate(2, 1, y=1)],
                  ONE + "3001,15,1\n")

    def test_getrennte_sockel_luftspalt_und_fliese(self):
        for parts in ([plate(0, 0), plate(1, 0)], [plate(0, 0), plate(0, 2)],
                      [plate(0, 0, top=False), plate(0, 1)]):
            with self.subTest(parts=parts), self.assertRaisesRegex(ValueError, "Verbund"):
                check(parts, TWO)
        with self.assertRaisesRegex(ValueError, "z=0"):
            check([plate(0, 1), plate(0, 2)], TWO)

    def test_ungueltige_geometrie(self):
        for change in (dict(z=-1), dict(w=0), dict(d=1.5), dict(h=True), dict(top=1)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check([{**plate(0, 0), **change}], ONE)
        with self.assertRaises(ValueError):
            check([], HEADER)

    def test_fehlerhafte_bestelllisten(self):
        for csv_text in (ONE, ONE+"3024,15,1\n", TWO+"3023,15,1\n", HEADER,
                         HEADER+"3024,0,2\n", HEADER+"3024,15,-2\n", HEADER+'3024,15,"2',
                         TWO.replace("count", "qty"), TWO.rstrip()+",x\n"):
            with self.subTest(csv_text=csv_text), self.assertRaises(ValueError):
                check([plate(0, 0), plate(0, 1)], csv_text)


class LiftTest(unittest.TestCase):
    def setUp(self):
        self.fixed = [plate(0, 0), plate(1, 0, top=False)]
        self.roof = [plate(0, 1, id='3023', w=2)]
        self.pads = {(0, 0)}

    def test_hubweg_und_randabstand(self):
        # Hindernis über dem Dach, direkt daneben, diagonal und außer Reichweite.
        for x,y in [(0,0), (2,0), (2,1)]:
            with self.subTest(x=x,y=y), self.assertRaisesRegex(ValueError, "Hubweg"):
                lift_interface(self.fixed+[plate(x, 3, y=y)], self.roof, 1, self.pads)
        report = lift_interface(self.fixed+[plate(3, 3)], self.roof, 1, self.pads)
        self.assertEqual((report['studs'], report['bearing_cells']), (1, 2))

    def test_falsche_trennebene_und_zu_wenig_auflage(self):
        with self.assertRaisesRegex(ValueError, "Trennebene"):
            lift_interface(self.fixed, self.roof, 2, self.pads)
        with self.assertRaisesRegex(ValueError, "Auflagefelder"):
            lift_interface(self.fixed[:1], self.roof, 1, self.pads)

    def test_fehlende_zusaetzliche_und_versetzte_haltepunkte(self):
        for pads in [set(), {(0,0),(1,0)}, {(1,0)}]:
            with self.subTest(pads=pads), self.assertRaisesRegex(ValueError, "Haltepunkte"):
                lift_interface(self.fixed, self.roof, 1, pads)


if __name__ == "__main__":
    unittest.main()
