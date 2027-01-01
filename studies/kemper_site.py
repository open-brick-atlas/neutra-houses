"""Kemper garden. Localised Geobasis NRW DGM1 (2020) heights, see kemper-site.md."""
from bisect import bisect_right

EARTH, ASPHALT, LAWN = 28, 72, 378
# Relative cm at selected model-grid nodes, referenced to the forecourt.
# Only exterior cells get relief. The house itself has a flat base.
X = (0, 12, 18, 24, 28, 36, 48, 56, 60, 64, 68, 72, 80, 91)
Y = (0, 4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 52, 56, 60, 63)
CM = (
    (206, 232, 249, 269, 263, 268, 247, 208, 186, 170, 39, 34, 32, 23),
    (182, 201, 120,  46, 104, 222, 236, 208, 191, 171, 35, 31, 23, 18),
    (144, 129,  45,  44,  63, 143, 159, 194, 163, 171, 29, 23, 17, 15),
    ( 88, 105,  45,  42,  54, 104, 111,  59,  41,  19, 18, 20, 15, 10),
    ( 44,  61,  43,  42,  47,  82,  63,  42,  34,  17, 16, 14, 16,  8),
    (  2,  44,  46,  40,  47,  67,  50,  34,  27,  15, 13, 12, 11,  7),
    ( 23,  44,  44,  41,  42,  69,  44,  26,  18,  13, 10,  8,  3,  6),
    ( 33,  45,  45,  44,  43,  66,  40,  24,  15,   5,  1, -2,  2,  5),
    ( 43,  45,  42,  43,  43,  61,  40,  23,  11,   5,  1,  1,  2,  1),
    ( 34,  34,  35,  46,  45,  51,  35,  17,   5,   0, -1, -2,  1,  3),
    ( 40,  42,  43,  46,  48,  44,  29,  12,   4,  -1, -2, -4,  2,  1),
    ( 37,  42,  42,  43,  41,  40,  27,   5,   0,  -7, -8, -3, -3, -1),
    ( 31,  36,  38,  40,  41,  38,  22,  -4, -12, -17,-15, -5, -5, -2),
    ( 29,  31,  36,  36,  35,  32,  18, -15, -17, -19,-15,-11, -4, -2),
    ( 22,  29,  32,  29,  27,  27,  32, -15, -22, -20,-17,-15, -5, -7),
)


def relative_cm(x, y):
    """Bilinear interpolation, before any adaptation to the model's floors."""
    i = min(len(X)-2, bisect_right(X,x)-1)
    j = min(len(Y)-2, bisect_right(Y,y)-1)
    u = (x-X[i])/(X[i+1]-X[i])
    v = (y-Y[j])/(Y[j+1]-Y[j])
    def row(k):
        return (1-u)*CM[k][i] + u*CM[k][i+1]
    return (1-v)*row(j) + v*row(j+1)


def surface(x,y):
    """Height in courses above the base and visible material, or no fill."""
    if (3<=x<18 and 6<=y<34 or 29<=x<56 and 6<=y<34 or
        18<=x<29 and 16<=y<34 or 18<=x<62 and 34<=y<50):
        return None

    # Level forecourt, parking and a level pedestrian strip near the kitchen.
    if 62<=x<84 and 26<=y<50:
        return 1,ASPHALT
    if 56<=x<62 and 18<=y<34:
        return 1,EARTH
    # Keep the drive level in cross-section and flare into the courtyard.
    flare = max(0,y-20)
    if y<26 and 68-flare<=x<78+flare:
        return 1+round(relative_cm(72,y)/16),ASPHALT

    # The common subfloor omits the split level. Keep the terrace flush with
    # the pool surround and leave a low open meadow in front of the glazing.
    if 6<=x<18 and 42<=y<53 or 18<=x<62 and 50<=y<54:
        return 1,EARTH
    if y>=34 and x<62 or y>=50:
        # Compress the meadow to low contours at the glass and pergola.
        return 1+max(0,round(relative_cm(x,y)/32)),LAWN
    # Paving at the foot of the stairs and the gallery support.
    if 18<=x<29 and y>=12 or 27<=x<29 and y==10:
        return 1,EARTH

    # Tie the west bank and the court edge back to the flat garden and keep
    # the edge of the slope low beside the swimming hall and kitchen glass.
    height = 1+round(relative_cm(x,y)/16)
    if y>=6 and x<29:
        height = min(height,1+max(0,16-y),1+2*min(abs(x-2),abs(x-18),abs(x-28)))
    if 56<=x<68 and 6<=y<18:
        height = min(height,1+2*(x-56),1+2*(18-y))
    return max(1,height),LAWN


def add(model):
    occupied = {(i,j) for x,y,z,w,d,*_ in model.parts if z==3
                for i in range(x,x+w) for j in range(y,y+d)}
    cells = {(x,y):sample for x in range(92) for y in range(64)
             if (x,y) not in occupied and (sample:=surface(x,y))}
    for layer in range(1,1+max(h for h,_ in cells.values())):
        for colour in (EARTH,ASPHALT,LAWN):
            mask = {p for p,(h,c) in cells.items() if h>=layer and
                    (c if h==layer else EARTH)==colour}
            if mask:
                model.slab(mask,2+layer,colour,course=3*(layer%2))
