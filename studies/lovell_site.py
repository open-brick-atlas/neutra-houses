"""Lovell hillside in the local HABS grid. See lovell-site.md for datums and limits."""

from collections import defaultdict

STONE, SLATE, EARTH, GREEN = 28, 72, 70, 378


def add(model):
    """Build from the pool walk up. Each contour marks the start of one brick course."""
    caps = defaultdict(set)

    def fill(x, y, z, w, d, h, color=EARTH):
        model.box(x+16, y+4, z+3, w, d, h, color)

    def cap(x, y, z, w, d, color=GREEN):
        caps[z, color].update((i+16, j+4) for i in range(x, x+w) for j in range(y, y+d))

    def bank(y, depth, east, starts, base=0):
        # Exposed treads get a plate. The lawn and the approach end at
        # different datums, flush with the corresponding architectural slabs.
        for n, x in enumerate(starts):
            z = base + 3*n
            fill(x, y, z, east-x, depth, 2 if z == 21 else 3, EARTH if n < 4 else STONE)
            if n:
                cap(starts[n-1], y, z, x-starts[n-1], depth, STONE if z >= 45 else GREEN)
        x = starts[-1]
        if base:
            cap(x, y, 51, east-x, depth, SLATE)
        else:
            cap(x, y, 23, east-x, depth)

    # HABS 3, 6–8. Leave the pool and nursery walks clear. Clip the
    # downslope edge at the plinth. The south lawn meets the patio at 24.
    cap(-16, -4, 0, 2, 36)
    cap(-14, -4, 0, 42, 2)
    cap(-14, -2, 0, 6, 2)
    cap(24, -2, 0, 8, 2)
    cap(-16, 32, 0, 50, 2)
    cap(-16, 34, 0, 52, 2)
    bank(-4, 2, 64, (28, 32, 34, 36, 38, 40, 42, 44))
    bank(-2, 2, 64, (32, 34, 36, 38, 40, 42, 44, 46))
    bank(32, 2, 84, (34, 36, 38, 40, 42, 44, 46, 48))
    bank(34, 2, 84, (36, 38, 40, 42, 44, 46, 50, 54))

    # Unexcavated east end. Keep the two existing bridge piers clear.
    fill(64, -4, 0, 24, 17, 23)
    for x, width in ((64, 5), (70, 11)):
        fill(x, 13, 0, width, 7, 23)
        cap(x, 13, 23, width, 7)
    fill(85, 13, 0, 3, 7, 51)
    cap(85, 13, 51, 3, 7, SLATE)
    # The last stud of the abutment projects beyond the entry slab.
    fill(84, 13, 42, 1, 7, 10, STONE)

    # Dundee Drive curves away from the head of the stairs (HABS 5).
    for y, depth, starts in (
        (-4, 4, (66, 67, 68, 69, 70, 71, 72, 73, 74)),
        (0, 4,  (66, 68, 69, 70, 71, 72, 73, 74, 75)),
        (4, 3,  (68, 69, 70, 71, 72, 74, 75, 76, 77)),
        (7, 2,  (68, 70, 72, 73, 74, 76, 77, 78, 79)),
        (9, 2,  (70, 72, 73, 74, 76, 78, 79, 80, 81)),
        (11, 2, (70, 72, 74, 76, 78, 80, 81, 82, 83)),
    ):
        # Leave a level strip alongside the guest rooms.
        cap(64, y, 23, starts[0]-64, depth)
        cap(starts[0], y, 23, 88-starts[0], depth, STONE)
        bank(y, depth, 88, starts, 24)

    # The road leaves the model to the east. Return to lawn level around
    # the end of the patio wall rather than extending a road along its face.
    fill(84, 20, 0, 4, 16, 23)
    for x, lengths in ((84, (12, 10, 8, 7, 6, 5, 4, 2)),
                       (86, (14, 12, 10, 8, 7, 6, 5, 4, 2))):
        end = 16
        for n, length in enumerate(lengths):
            z = 23 + 3*n
            cap(x, 20+length, z, 2, end-length, STONE if z >= 44 else GREEN)
            fill(x, 20, z, 2, length, 3, EARTH if n < 4 else STONE)
            end = length
        cap(x, 20, z+3, 2, end, STONE)
    cap(86, 20, 51, 2, 2, SLATE)

    for (z, color), mask in sorted(caps.items()):
        model.slab(mask, z+3, color)
