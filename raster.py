"""Planachsen aus US-Maßen auf ein unverzerrtes Klemmbausteinraster legen."""
import argparse
from fractions import Fraction as F

INCH = F("25.4")
RASTER = {"x": F(8), "y": F(8), "z": F("3.2")}


def projiziere(zoll, nenner, achse):
    """Absolute Koordinate, Rasterindex und Abweichung im Modell in mm."""
    schritt = RASTER[achse]
    if nenner <= 0:
        raise ValueError("Maßstabsnenner muss positiv sein")
    soll = F(zoll) * INCH / F(nenner)
    n = (abs(soll) / schritt + F(1, 2)) // 1
    if soll < 0:
        n = -n
    return soll, n, n * schritt - soll


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("achse", choices=RASTER)
    parser.add_argument("nenner", type=F, help="N für den Maßstab 1:N")
    parser.add_argument("zoll", nargs="+", type=F, help="Absolute Positionen in Zoll ab gemeinsamem Nullpunkt")
    args = parser.parse_args()
    if args.nenner <= 0:
        parser.error("Maßstabsnenner muss positiv sein")
    print("Zoll\tSoll [mm]\t" + ("Platten" if args.achse == "z" else "Noppen") + "\tFehler [mm]")
    for x in args.zoll:
        soll, n, fehler = projiziere(x, args.nenner, args.achse)
        print(f"{x}\t{float(soll):.3f}\t{n}\t{float(fehler):+.3f}")


if __name__ == "__main__":
    main()
