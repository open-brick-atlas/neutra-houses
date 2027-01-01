"""Reproduce the Kemper height samples from the original 2020 GeoTIFFs.

Run as python3 -m studies.sample_kemper --help. Only TIFF input needs Pillow.
The output contains model coordinates and heights, no map coordinates.
"""
import argparse
import csv
from hashlib import sha256
from math import cos, floor, radians, sin
from pathlib import Path
from struct import Struct
import sys

from .kemper_site import X, Y

SHA256 = {
    'dgm1': '7731b2e4b86f7ac646b20f7cbbf647ab2277f12b44c88ac011f3c6fc6e5c902a',
    'dom1': 'fbf1ec1e4f6fdc6fc0bbe4fd93c95f0cfb0dd83fe170be06823af37a8d866be6',
}
ANGLE = radians(36)
STUD = 0.4
WEST, NORTH = 372000, 5678000
DATUM = (64, 40)
# Half-open rectangles in model coordinates and target roof heights in metres.
ROOFS = ((32, 8, 56, 34, 302.84),
         (46, 34, 84, 52, 302.15),
         (18, 35, 46, 52, 300.40))


def load(path, kind):
    if sha256(path.read_bytes()).hexdigest() != SHA256[kind]:
        raise ValueError(f'Unexpected SHA-256 for {kind}')
    from PIL import Image
    with Image.open(path) as image:
        if (image.mode != 'F' or image.size != (1000, 1000)
                or image.tag_v2[33550][:2] != (1., 1.)
                or image.tag_v2[33922] != (0., 0., 0., WEST, NORTH, 0.)):
            raise ValueError('Expected the original metre grid')
        return image.copy()


def offset(x, y):
    """Easting, southing in metres relative to the model origin."""
    c, s = cos(ANGLE), sin(ANGLE)
    return STUD*(x*c-y*s), STUD*(x*s+y*c)


def cell(origin, x, y):
    east, north = origin
    dx, dy = offset(x, y)
    col, row = floor((east-WEST)+dx), floor((NORTH-north)+dy)
    if not (0 <= col < 1000 and 0 <= row < 1000):
        raise ValueError('Point outside the source tile')
    return col, row


def samples(image, origin):
    def height(x, y):
        return round(100 * image.getpixel(cell(origin, x, y)))
    datum_cm = height(*DATUM)
    for y in Y:
        for x in X:
            cm = height(x, y)
            yield x, y, cm, cm-datum_cm


def roof_counts(image, origin):
    """Replay the roof mask check at the rounded anchor used by the model."""
    east, north = origin
    dx, dy = offset(46, 34)
    centre = ((east-WEST)+dx, (NORTH-north)+dy)
    x0, y0 = (round(v) for v in centre)
    c, s = cos(ANGLE), sin(ANGLE)
    # The original NumPy fit operated on a Float32 raster. Preserve band
    # edge decisions by using the same precision for the target heights.
    f32 = Struct('f')
    for left, top, right, bottom, target in ROOFS:
        target = f32.unpack(f32.pack(target))[0]
        predicted = observed = shared = 0
        for row in range(y0-32, y0+22):
            for col in range(x0-33, x0+26):
                dx, dy = col+.5-centre[0], row+.5-centre[1]
                x, y = 46+(dx*c+dy*s)/STUD, 34+(dy*c-dx*s)/STUD
                inside = left <= x < right and top <= y < bottom
                matches = abs(image.getpixel((col, row))-target) < .22
                predicted += inside
                observed += matches
                shared += inside and matches
        yield predicted, observed, shared, predicted+observed-2*shared


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dgm1', type=Path)
    parser.add_argument('--origin', nargs=2, type=float, required=True,
                        metavar=('EAST', 'NORTH'), help='Model (0, 0) in EPSG:25832 metres')
    parser.add_argument('--dom1', type=Path, help='Print roof statistics to stderr')
    args = parser.parse_args()
    if args.dom1:
        counts = roof_counts(load(args.dom1, 'dom1'), args.origin)
        print('DOM1 (model, band, intersection, mismatch):', *counts, file=sys.stderr)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(('x', 'y', 'height_cm_nhn', 'relative_cm'))
    writer.writerows(samples(load(args.dgm1, 'dgm1'), args.origin))


if __name__ == '__main__':
    main()
