#!/usr/bin/env python3
"""Builds the Steve Jobs Theater: build/SteveJobsTheater.json.

Its measures come from a survey of the building, and how it looks from what was filmed
there. README.md says what to run after this:

    ./SteveJobsTheater.py

Meters, x to the right, y up, z toward the back. All of it goes round one of two
middles: the rows of the theater round FAN, and the exhibit hall, its stairs and the
lobby over it round HUB. A way round is 0 toward z and grows toward x. The hall's floor
is at 0, the theater falls away from it to FRONT, and the lobby is at UP.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import kit
from kit import *

OUT = Path(__file__).resolve().parent / "build/SteveJobsTheater.json"
OUT.parent.mkdir(exist_ok=True)
FAN, HUB = (0.0, -55.9), (0.0, 24.55)
FRONT, UP = -5.19, 9.14
TAU = 2 * math.pi
deg = math.radians
dice = random.Random(14)

shapes, things, floors, rails, seats = [], {}, [], [], []


# ---- Tools ----


def put(*all_):
    for a in all_:
        shapes.extend(a if isinstance(a, list) else [a])


def at(c, far, a, y=0.0):
    return [c[0] + far * math.sin(a), y, c[1] + far * math.cos(a)]


def sharp(line):
    """The same line, with an edge at each place between its ends."""
    return [line[0]] + [p for p in line[1:-1] for _ in (0, 1)] + [line[-1]]


def swept(of, c, line, a0, a1, n, face, both=False):
    """What a line of places, each so far from a middle and so high, becomes when it goes
    round that. `face` is where the first of its sides that has any size is seen from:
    outward and up."""
    rows = [[at(c, far, mix(a0, a1, k / n), y) for k in range(n + 1)] for far, y in line]
    # In the very middle a row has no length.
    j = next(j for j in range(len(line) - 1) if math.dist(line[j], line[j + 1]) > 1e-6 and max(line[j][0], line[j + 1][0]) > 0)
    mid = mix(a0, a1, 0.5 / n)
    toward = [face[0] * math.sin(mid), face[1], face[0] * math.cos(mid)]
    along = max((minus(row[1], row[0]) for row in rows[j : j + 2]), key=lambda v: dot(v, v))
    if dot(cross(minus(rows[j + 1][0], rows[j][0]), along), toward) < 0:
        rows = rows[::-1]
    out = dict(shape="cloth", of=of, rows=[[[round(x, 3) for x in p] for p in row] for row in rows])
    if both:
        out["both"] = True
    return out


def plate(of, c, r0, r1, a0, a1, y, n, up=1):
    """A flat piece of a ring."""
    return swept(of, c, [(r0, y), (r1, y)], a0, a1, n, (0, up))


def drum(of, c, far, y0, y1, a0, a1, n, out=1):
    """A wall that goes round, seen from outside or, with -1, from the middle."""
    return swept(of, c, [(far, y1), (far, y0)], a0, a1, n, (out, 0))


def cut(of, c, r0, r1, a, y0, y1, side):
    """The end of something that goes round, which faces on (1) or back (-1)."""
    return cloth(of, [[at(c, r0, a, y1), at(c, r1, a, y1)], [at(c, r0, a, y0), at(c, r1, a, y0)]], [side * math.cos(a), 0, -side * math.sin(a)])


def ring_block(of, c, r0, r1, a0, a1, y0, y1, n, lip=0.0, top=None, ends=True):
    """A block that goes round, whose upper edges are cut off by `lip`."""
    line = [(r0, y0), (r0, y1 - lip), (r0 + lip, y1), (r1 - lip, y1), (r1, y1 - lip), (r1, y0)] if lip else [(r0, y0), (r0, y1), (r1, y1), (r1, y0)]
    out = [swept(of, c, sharp(line), a0, a1, n, (-1, 0))]
    if ends:
        out += [cut(of, c, r0, r1, a0, y0, y1 - lip, -1), cut(of, c, r0, r1, a1, y0, y1 - lip, 1)]
    return out


def bend(c, r0, r1, a0, a1):
    return dict(middle=list(c), r=[r0, r1], turn=[a0, a1])


def rail(c, r0, r1, a0, a1, eyes=None):
    rails.append(dict(bend=bend(c, r0, r1, a0, a1), **(dict(eyes=eyes) if eyes else {})))


def dot_lamp(of, p, wide, down=True, frame="black", deep=0.0):
    """A lamp let into a ceiling, with its rim."""
    x, y, z = p
    s = -1 if down else 1
    lens = [[wide, s * 0.004], [0, s * 0.005]]
    rim = [[wide * 1.35, 0], [wide * 1.35, s * 0.008], [wide, s * 0.008], [wide, 0]]
    # What is lathed is seen from outside as it goes up.
    return [lathe(of, [x, y, z], lens[::s], 10), lathe(frame, [x, y, z], rim[::s], 12)]


# ---- What it is made of ----

# A light brown, as it came from Poltrona Frau.
LEATHER = [0.570, 0.255, 0.100]
materials = {
    **{k: kit.materials[k] for k in ("black", "steel", "leaf", "leaf-light", "leaf-dark", "lantern", "cream")},
    # The theater.
    "leather": dict(layer="Leather", tint=LEATHER, tile=0.24, rough=1.05, sheen=0.05),
    "leather-far": dict(layer="Leather", tint=LEATHER, tile=0.24, rough=1.05, sheen=0.05, fine=0.55),
    "leather-lit": dict(layer="Leather", tint=[0.58, 0.265, 0.108], tile=0.3, rough=1.1),
    "stitch": plain([0.200, 0.080, 0.030]),
    "plinth": dict(kind="Dull", tint=[0.018, 0.016, 0.015], tile=0.8, fine=0.5),
    "oak": wood([0.98, 0.79, 0.54], tile=1.5, rough=0.85),
    "oak-riser": wood([0.80, 0.62, 0.41], tile=1.5, dull=True, fine=0.6),
    "rib": wood([0.52, 0.335, 0.205], tile=1.9, dull=True, fine=0.55),
    "rib-back": wood([0.105, 0.062, 0.036], tile=1.9, dull=True, fine=0.4),
    "rib-plain": wood([0.60, 0.405, 0.255], tile=1.9, dull=True, fine=0.6),
    "night": dict(kind="Dull", tint=[0.012, 0.012, 0.013], tile=1.2, fine=0.35),
    "soot": dict(kind="Dull", tint=[0.026, 0.026, 0.028], tile=1.4, fine=0.4),
    "drape": dict(kind="Dull", layer="Velvet", tint=[0.016, 0.016, 0.018], tile=0.6, sheen=0.1, fine=0.4),
    "stage": dict(kind="Dull", layer="Teddy", tint=[0.115, 0.115, 0.122], tile=1.1, grain="Floor", fine=0.8),
    "reflector": plain([0.52, 0.49, 0.42], fine=0.5),
    "iron": dict(layer="Metal", tint=[0.030, 0.030, 0.032], tile=0.5, metal=0.6, rough=1.3),
    # The hall and the lobby.
    "stone": print_(0, tile=2.9, grain="Level", rough=1.1),
    # What is cut into it lies in its own shade.
    "cut-name": plain([0.25, 0.24, 0.22]),
    "stone-floor": print_(1, 0.150, tile=2.2, grain="Floor", rough=1.0),
    # The same under the lamps of the hall, which would have it all white.
    "hall-floor": print_(1, 0.108, tile=2.2, grain="Floor", rough=1.0),
    "stone-step": print_(1, 0.145, tile=2.2, grain="Floor", rough=1.6),
    "terrace": print_(1, [0.112, 0.105, 0.094], tile=2.2, grain="Floor", rough=3.0, kind="Dull", fine=0.3),
    "joint": plain([0.36, 0.35, 0.33]),
    "joint-pale": plain([0.60, 0.585, 0.55]),
    "ceiling": plain([0.90, 0.89, 0.87]),
    "white": plain([0.92, 0.915, 0.90], False, rough=1.3),
    "slot": dict(kind="Dull", tint=[0.030, 0.030, 0.031], tile=1.0, fine=0.6),
    "puck": dict(layer="Metal", tint=[0.30, 0.30, 0.29], tile=0.4, metal=0.6, rough=1.1),
    "roof": dict(layer="Metal", tint=[0.56, 0.56, 0.55], tile=2.6, metal=0.15, rough=1.5, fine=0.4),
    "roof-rib": dict(kind="Dull", tint=[0.028, 0.029, 0.031], tile=1, fine=0.3),
    # Where two pieces of it meet: a shade darker, as one sees it from below.
    "roof-seam": dict(kind="Dull", tint=[0.36, 0.36, 0.352], tile=1, fine=0.3),
    "seal": dict(kind="Dull", tint=[0.030, 0.034, 0.036], tile=1, fine=0.5),
    "cab-steel": dict(layer="Metal", tint=[0.60, 0.61, 0.62], tile=0.5, metal=0.45, rough=1.1),
    "cab-seal": plain([0.06, 0.075, 0.08]),
    "cab-floor": glow("Guide", [0.60, 0.59, 0.56], 1.0),
    "cab-light": glow("Guide", [0.70, 0.70, 0.70], 1.0),
    "pane-edge": plain([0.22, 0.36, 0.33], False, rough=0.4),
    # Glass: what Veron draws last, over what is behind it.
    "pane": dict(kind="Glass", tint=[0.50, 0.61, 0.59]),
    # Light. Lamps go down with the film, and guides stay.
    "down": glow("Lamp", [1, 0.90, 0.76], 34.0),
    "spot": glow("Lamp", [1, 0.93, 0.84], 60.0),
    "side": glow("Lamp", [0.78, 0.92, 1.0], 10.0),
    "wash": glow("Lamp", [1, 0.62, 0.34], 5.0),
    "cove": glow("Guide", [1, 0.93, 0.84], 1.5),
    "rim": glow("Guide", [1, 0.95, 0.89], 4.5),
    "star": glow("Guide", [1, 0.93, 0.84], 95.0),
    "beam": glow("Guide", [1, 0.95, 0.88], 300.0),
    "pin": glow("Guide", [1, 0.95, 0.89], 46.0),
    "step": glow("Guide", [1, 0.72, 0.42], 1.6),
    "exit": glow("Guide", [0.12, 0.75, 0.30], 0.7),
    # Outside.
    "mulch": dict(kind="Dull", layer="Teddy", tint=[0.105, 0.068, 0.043], tile=1.1, fine=0.2),
    "meadow": dict(kind="Dull", layer="Teddy", tint=[0.270, 0.230, 0.098], tile=1.7, fine=0.16),
    "lawn": dict(kind="Dull", layer="Teddy", tint=[0.130, 0.190, 0.048], tile=2.0, fine=0.12),
    "straw": dict(kind="Dull", tint=[0.52, 0.40, 0.17], tile=0.5, fine=0.16, thin=True),
    "straw-b": dict(kind="Dull", tint=[0.36, 0.33, 0.11], tile=0.5, fine=0.16, thin=True),
    "sage": dict(kind="Dull", tint=[0.290, 0.320, 0.180], tile=0.5, fine=0.2, thin=True),
    "toyon": dict(kind="Dull", tint=[0.140, 0.190, 0.065], tile=0.5, fine=0.2, thin=True),
    # Light comes through them, or they would be black from below.
    "crown": print_(2, [0.078, 0.108, 0.034], tile=2.4, kind="Dull", fine=0.5, thin=True),
    "crown-b": print_(2, [0.125, 0.128, 0.040], tile=2.4, kind="Dull", fine=0.5, thin=True),
    "crown-leaf": dict(kind="Dull", tint=[0.200, 0.235, 0.072], tile=0.5, fine=0.25, thin=True),
    "needles": print_(2, [0.026, 0.043, 0.020], tile=3.2, kind="Dull", fine=0.4),
    "bench-wood": wood([0.50, 0.27, 0.13], tile=1.2, rough=1.2, fine=0.4),
    "bark": dict(kind="Dull", layer="Concrete", tint=[0.20, 0.155, 0.115], tile=0.6, fine=0.2),
    "wood": print_(2, [0.034, 0.055, 0.021], tile=5.0, kind="Dull", fine=0.4),
    "hill": plain([0.215, 0.180, 0.155], fine=0.05),
    "fin": plain([0.80, 0.80, 0.78], fine=0.12),
    "far-glass": plain([0.050, 0.072, 0.082], False, rough=0.3, fine=0.12),
}

# ---- The rows of the theater ----

ROWS = [17.7 + 1.2 * k for k in range(10)] + [30.95 + 1.2 * k for k in range(12)]
LEVEL = [-5.19, -5.12, -5.00, -4.86, -4.70, -4.51, -4.31, -4.10, -3.87, -3.63, -3.38, -3.12, -2.85, -2.56, -2.27, -1.97, -1.66, -1.35, -1.02, -0.69, -0.35, 0.0]
EDGE = [far + 0.56 for far in ROWS]
SPAN, AISLE, WALL_AT = deg(27), deg(9.4), deg(30)
BACK = 47.0
# Where the wood begins and ends along the side walls, and the black between.
PANELS = [(19.7, 22.7), (24.5, 28.7), (30.7, BACK)]
CEILING = 6.54
STAGE, LIP = FRONT + 0.55, 15.9
SCREEN = dict(center=[0, 0.19, -45.40], half=[7.3, 4.106], angles=[0, 0, 0])
PLACE = 0.617


def bench_line(d0=0.0):
    """The side of a bench: outward from its row, and up."""
    return [(-0.285, 0.05), (-0.308, 0.07), (-0.310, 0.34), (-0.304, 0.405), (-0.278, 0.440), (-0.20, 0.456), (0.00, 0.445), (0.115, 0.430), (0.150, 0.440)]


def back_line():
    return [(0.150, 0.415), (0.160, 0.47), (0.180, 0.62), (0.203, 0.765), (0.218, 0.826), (0.243, 0.868), (0.278, 0.890), (0.312, 0.893), (0.342, 0.876), (0.360, 0.842), (0.366, 0.79), (0.362, 0.60), (0.358, 0.05)]


def chair():
    """One place of a bench, as it is seen from near: the seat and the back are stuffed,
    and have a seam to both sides."""
    out, half, n = [], PLACE / 2, 10
    share = [-1, -0.985, -0.955, -0.80, -0.4, 0, 0.4, 0.80, 0.955, 0.985, 1]
    # In at its seams.
    tuck = [0.008, 0.002, 0, 0, 0, 0, 0, 0, 0, 0.002, 0.008]
    seat, rest = bench_line(), back_line()
    for line, middle in ((seat, (-0.06, 0.25)), (rest, (0.26, 0.5))):
        rows = []
        for d, y in line:
            way = unit([d - middle[0], y - middle[1], 0])
            swell = 0.008 if line is seat and y > 0.43 else 0.005 if line is rest and d < 0.24 and 0.5 < y else 0
            row = []
            for s, t in zip(share, tuck):
                by = swell * (1 - s * s) - t
                row.append([half * s, y + way[1] * by, d + way[0] * by])
            rows.append(row)
        out.append(faced(cloth("leather", rows), [0, middle[1], middle[0]], 3 if line is seat else 2))
    # What it stands on.
    out += sides("plinth", [0, 0.03, 0.02], [PLACE, 0.06, 0.52], "zZ")
    return out


def faced(c, inside, j):
    """Turned so that it is seen from outside of a place in it."""
    rows = c["rows"]
    i = len(rows[0]) // 2
    n = cross(minus(rows[j + 1][i], rows[j][i]), minus(rows[j][i + 1], rows[j][i]))
    if dot(n, minus(rows[j][i], inside)) < 0:
        c["rows"] = rows[::-1]
    return c


def bench_end():
    """What a bench ends with: an arm as wide as a hand, and its back, which goes on
    behind that as it is."""
    line = back_line()
    half, top = 0.060, 7
    before, behind = line[: top + 1], line[top:][::-1]
    # As many places along its back as along its front.
    behind = [behind[0]] + [[mix(p, q, 0.5) for p, q in zip(behind[0], behind[1])]] + behind[1:] + [behind[-1]] * (len(before) - len(behind) - 1)
    caps = [cloth("leather", [[[s * half, y, d] for d, y in before], [[s * half, y, d] for d, y in behind]], [s, 0, 0]) for s in (-1, 1)]
    return [
        block("leather", [0, 0.325, -0.070], [0.120, 0.550, 0.480], 0.022),
        faced(cloth("leather", [[[s * half, y, d] for s in (-1, 0, 1)] for d, y in line]), [0, 0.5, 0.26], 2),
        *caps,
        *sides("plinth", [0, 0.03, 0.02], [0.10, 0.06, 0.48], "xXzZ"),
        # Which row it is.
        *sides("steel", [0, 0.480, -0.311], [0.040, 0.022, 0.002], "z"),
    ]


things["chair"] = chair()
things["bench-end"] = bench_end()


def bench(of, far, y, a0, a1, taken=()):
    """Places of three between seams, from one way round to another. Those that can be
    sat in are chairs, and `taken` has where they are."""
    many = round((a1 - a0) * far / PLACE)
    step = (a1 - a0) / many
    out = []
    line = bench_line()
    rest = back_line()
    k = 0
    while k < many:
        if k in taken:
            k += 1
            continue
        to = k + 1
        while to < many and to % 3 and to not in taken:
            to += 1
        b0, b1 = a0 + step * k + 0.0025 / far, a0 + step * to - 0.0025 / far
        n = to - k
        out += [
            swept(of, FAN, [(far + d, y + h) for d, h in line], b0, b1, n, (-1, 0)),
            swept(of, FAN, [(far + d, y + h) for d, h in rest], b0, b1, n, (-1, 0)),
        ]
        # The flap over the plugs, in the seam of every three.
        if k % 3 == 0 and k:
            p = at(FAN, far + 0.300, a0 + step * k, y + 0.892)
            out.append(thing("flap", p, -a0 - step * k))
        k = to
    out += [
        drum("plinth", FAN, far - 0.25, y, y + 0.06, a0, a1, max(2, many // 3), -1),
        drum("plinth", FAN, far + 0.30, y, y + 0.06, a0, a1, max(2, many // 3), 1),
        # What shows between two of them.
        swept("stitch", FAN, [(far - 0.300, y + 0.07), (far - 0.299, y + 0.40), (far - 0.20, y + 0.446), (far + 0.13, y + 0.415), (far + 0.175, y + 0.47), (far + 0.195, y + 0.62), (far + 0.226, y + 0.81), (far + 0.255, y + 0.862), (far + 0.300, y + 0.882), (far + 0.335, y + 0.866), (far + 0.355, y + 0.80), (far + 0.350, y + 0.07)], a0, a1, many, (-1, 0)),
    ]
    for a, s in ((a0, -1), (a1, 1)):
        b = a + s * 0.062 / far
        out.append(thing("bench-end", at(FAN, far, b, y), -b))
    return out, [a0 + step * (k + 0.5) for k in range(many)]


things["flap"] = [block("stitch", [0, 0, 0], [0.122, 0.006, 0.060]), block("leather", [0, 0.003, 0], [0.112, 0.008, 0.050], 0.003)]

SITS = {k: chr(ord("A") + i) for i, k in enumerate((3, 5, 7, 9, 11, 13, 15, 17))}
for k, (far, y) in enumerate(zip(ROWS, LEVEL)):
    gap = 0.68 / far
    for part, (a0, a1) in enumerate(((-SPAN, -AISLE - gap), (-AISLE + gap, AISLE - gap), (AISLE + gap, SPAN))):
        many = round((a1 - a0) * far / PLACE)
        taken = []
        if k in SITS:
            if part == 1:
                # Every second one, the same to both sides.
                taken = [i for i in range(many) if (i - (many - 1) // 2) % 2 == 0]
            else:
                near = [1, 3] if part == 2 else [many - 4, many - 2]
                taken = near
        made, places = bench("leather" if k < 19 else "leather-far", far, y, a0, a1, taken)
        put(made)
        if taken:
            where = [places[i] for i in taken]
            seats.append(dict(chair="bench", row=SITS[k], at=[[at(FAN, far, a)[0], at(FAN, far, a)[2]] for a in where], turns=[-a for a in where], part=0, side=part))
        rail(FAN, far - 0.25, far + 0.35, a0 - 0.12 / far, a1 + 0.12 / far)
# In one row for each letter, from left to right.
joined = {}
for s in seats:
    side = s.pop("side")
    row = joined.setdefault(s["row"], dict(chair="bench", row=s["row"], at=[], turns=[]))
    row["at"] += s["at"]
    row["turns"] += s["turns"]
seats = list(joined.values())
HOME = sum(len(s["at"]) for s in seats[:3]) + min(range(len(seats[3]["at"])), key=lambda i: abs(seats[3]["at"][i][0]))

# What the rows stand on. Between two levels the aisles have a step more.
floors.append(dict(area=[[-9.5, -60], [9.5, 60]], height=0, tread="Tile"))
floors.append(dict(area=[[-30, -60], [30, -8.8]], height=0, tread="Wood"))
AISLES = [(-WALL_AT, -SPAN - 0.0), (-AISLE, None), (AISLE, None), (SPAN, WALL_AT)]
for k in range(len(ROWS) - 1, -1, -1):
    y, low = LEVEL[k], EDGE[k - 1] if k else 12.0
    high = EDGE[k] if k < len(ROWS) - 1 else BACK
    n = 26
    if k < len(ROWS) - 1:
        up = LEVEL[k + 1] - y
        half = y + up / 2
        floors.append(dict(area=[[-30, -56], [30, -8.8]], round=[list(FAN), EDGE[k]], height=round(half, 3)))
        floors.append(dict(area=[[-30, -56], [30, -8.8]], round=[list(FAN), EDGE[k] - 0.32], height=y))
        # The front of the next one, and in each aisle the step between.
        put(drum("oak-riser", FAN, high, y, LEVEL[k + 1], -WALL_AT, WALL_AT, n, -1))
        for i, (a0, a1) in enumerate(AISLES):
            if a1 is None:
                a0, a1 = a0 - 0.545 / high, a0 + 0.545 / high
            else:
                a0, a1 = (a0, a1 - 0.14 / high) if i == 0 else (a0 + 0.14 / high, a1)
            r0 = high - 0.32
            put(swept("oak", FAN, sharp([(r0, y), (r0, half), (high, half)]), a0, a1, 2, (-1, 0)))
            if i in (1, 2):
                for a, s in ((a0, -1), (a1, 1)):
                    put(cut("oak-riser", FAN, r0, high, a, y, half, s))
            if up > 0.1:
                # Light under its edge, and under the next one's.
                put(swept("step", FAN, [(r0 - 0.003, half - 0.012), (r0 - 0.003, half - 0.022)], a0 + 0.10 / high, a1 - 0.10 / high, 1, (-1, 0)))
    put(plate("oak" if k else "stage", FAN, low, high, -WALL_AT, WALL_AT, y, n))

# ---- The stage ----

EDGE_AT = math.asin(8.3 / LIP)
n = 24
put(plate("stage", FAN, 9.0, LIP - 0.03, -EDGE_AT, EDGE_AT, STAGE, n))
put(swept("iron", FAN, sharp([(LIP - 0.03, STAGE + 0.004), (LIP, STAGE + 0.004), (LIP, STAGE - 0.045), (LIP - 0.04, STAGE - 0.045)]), -EDGE_AT, EDGE_AT, n, (0, 1)))
put(drum("soot", FAN, LIP - 0.04, FRONT, STAGE - 0.04, -EDGE_AT, EDGE_AT, n, 1))
for s in (-1, 1):
    put(sheet("stage", [s * 8.3, STAGE, -46.0], [s * 12.4, STAGE, -46.0], [s * 8.3, STAGE, -42.4], [0, 1, 0]))
    put(sheet("stage", [s * 4.0, STAGE - 0.003, -46.0], [s * 8.4, STAGE - 0.003, -46.0], [s * 4.0, STAGE - 0.003, -42.3], [0, 1, 0]))
    put(sheet("soot", [s * 8.3, STAGE, -42.4], [s * 12.4, STAGE, -42.4], [s * 8.3, FRONT, -42.4], [0, 0, 1]))
    # Two steps up to it, in the dark at its side.
    a0, a1 = sorted((s * deg(23), s * deg(29)))
    put(ring_block("soot", FAN, LIP - 0.1, LIP + 0.34, a0, a1, FRONT, FRONT + 0.275, 3))
    put(plate("stage", FAN, LIP, LIP + 0.31, a0, a1, FRONT + 0.279, 3))
    floors.append(dict(area=[[-30, -56], [30, -30]], bend=bend(FAN, LIP, LIP + 0.34, a0, a1), height=FRONT + 0.275, tread="Carpet"))
put(plate("stage", FAN, 9.0, 12.1, -EDGE_AT, EDGE_AT, FRONT + 0.001, 6))
floors.append(dict(area=[[-8.3, -46.0], [8.3, -38]], round=[list(FAN), LIP], height=STAGE, tread="Carpet"))
floors.append(dict(area=[[-12.4, -46.0], [12.4, -42.4]], height=STAGE, tread="Carpet"))
# Black all round the screen, and cloth in folds beside it.
cx, cy, cz = SCREEN["center"]
hw, hh = SCREEN["half"]
Z = cz - 0.06
# Its frame leaves the picture whole for who sits far to the side.
hw, hh = hw + 0.02, hh + 0.02
put(
    sheet("night", [-12.4, CEILING, Z], [12.4, CEILING, Z], [-12.4, STAGE, Z], [0, 0, 1]),
    box("night", [-hw - 0.14, cy + hh, Z], [hw + 0.14, cy + hh + 0.14, cz + 0.05]),
    box("night", [-hw - 0.14, cy - hh - 0.14, Z], [hw + 0.14, cy - hh, cz + 0.05]),
    box("night", [-hw - 0.14, cy - hh, Z], [-hw, cy + hh, cz + 0.05]),
    box("night", [hw, cy - hh, Z], [hw + 0.14, cy + hh, cz + 0.05]),
)
for s in (-1, 1):
    m = 26
    fold = [[s * mix(7.75, 12.3, k / m), Z + 0.16 + (0.11 if k % 2 else 0.0) + 0.03 * math.sin(2.3 * k)] for k in range(m + 1)]
    put(cloth("drape", [[[x, y, z + (0.02 * math.sin(3 * x) if y < 0 else 0)] for x, z in fold] for y in (CEILING, 1.0, STAGE + 0.02)], [0, 0, 1]))
    # The wings, which nobody is meant to see into.
    edge = at(FAN, PANELS[0][0] - 1.7, s * WALL_AT)
    put(sheet("night", [s * 12.4, CEILING, Z], [s * 12.4, CEILING, edge[2]], [s * 12.4, FRONT, Z], [-s, 0, 0]))
    for way in (-1, 1):
        put(sheet("night", [s * 12.4, CEILING, edge[2]], [edge[0], CEILING, edge[2]], [s * 12.4, FRONT, edge[2]], [0, 0, way]))
    put(sheet("night", [s * 8.0, FRONT + 0.001, -42.4], [s * 12.4, FRONT + 0.001, -42.4], [s * 8.0, FRONT + 0.001, edge[2]], [0, 1, 0]))
# Nobody gets behind the screen.
walls = [[[-12.9, Z - 0.6], [12.9, Z + 0.32]]]
for s in (-1, 1):
    x = at(FAN, PANELS[0][0] - 1.7, s * WALL_AT)
    walls.append([[min(s * 12.4, s * 13.0), Z], [max(s * 12.4, s * 13.0), x[2] + 0.05]])
    walls.append([[min(s * 12.4, x[0]), x[2]], [max(s * 12.4, x[0]), x[2] + 0.05]])


# ---- The side walls ----

RIB, WIDE, DEEP = 0.150, 0.088, 0.055


def beside(s, far, d, y):
    """A place along a side wall, so far out from the wall's line into the room."""
    a = s * WALL_AT
    x, _, z = at(FAN, far, a)
    return [x - s * d * math.cos(WALL_AT), y, z + d * math.sin(WALL_AT)]


def foot(far):
    """The floor there."""
    for edge, y in zip(EDGE, LEVEL):
        if far < edge:
            return y
    return 0.0


for s in (-1, 1):
    inward = [-s * math.cos(WALL_AT), 0, math.sin(WALL_AT)]
    along = [s * math.sin(WALL_AT), 0, math.cos(WALL_AT)]
    away = [-v for v in along]
    flat = lambda of, f0, f1, d, y0, y1, toward=inward: put(cloth(of, [[beside(s, f0, d, y1), beside(s, f1, d, y1)], [beside(s, f0, d, y0), beside(s, f1, d, y0)]], toward))
    # Black behind it all.
    for f0, f1 in ((18.0, 24.6), (24.4, 30.8)):
        flat("night", f0, f1, -0.55, foot(f0) - 0.1, CEILING)
    for f0, f1 in PANELS:
        low = foot(f0) - 0.06
        flat("rib-back", f0, f1, 0.17, low, CEILING)
        for f, way in ((f0, away), (f1, along)):
            put(cloth("rib-plain", [[beside(s, f, 0.23, CEILING), beside(s, f, -0.55, CEILING)], [beside(s, f, 0.23, low), beside(s, f, -0.55, low)]], way))
        # Panels of ribs, each with a smooth board down its middle.
        many = max(1, round((f1 - f0) / 3.1))
        for p in range(many):
            g0, g1 = mix(f0, f1, p / many), mix(f0, f1, (p + 1) / many)
            mid = (g0 + g1) / 2
            ribs = math.floor((mid - 0.24 - g0) / RIB)
            lefts = [g0 + 0.02 + RIB * q for q in range(ribs)] + [mid + 0.24 + RIB * q for q in range(ribs)]
            for g, w in [(q, WIDE) for q in lefts] + [(mid - 0.20, 0.40)]:
                y0 = foot(g) - 0.02
                out_ = 0.17 + DEEP
                line = sharp([(g, 0.17), (g, out_), (g + w, out_), (g + w, 0.17)])
                put(cloth("rib" if w < 0.2 else "rib-plain", [[beside(s, f, d, CEILING), beside(s, f, d, y0)] for f, d in line], inward))
    # Lamps in the black between: five times three, and two nearest the stage.
    for f0, across, wide in ((23.6, 3, 0.30), (29.7, 3, 0.30), (18.7, 2, 0.30)):
        for j in range(5):
            y = -1.9 + 1.55 * j
            for i in range(across):
                f = f0 + (i - (across - 1) / 2) * wide
                put(thing("can", beside(s, f, -0.42, y), -s * math.pi * 2 / 3))
            put(cloth("iron", [[beside(s, f0 - 0.62, -0.46, y + 0.03), beside(s, f0 + 0.62, -0.46, y + 0.03)], [beside(s, f0 - 0.62, -0.46, y - 0.03), beside(s, f0 + 0.62, -0.46, y - 0.03)]], inward))
    # One can stand between the panels, but not in the lamps there.
    ends = [PANELS[0][0] - 1.7] + [f for panel in PANELS for f in panel]
    ends[-1:] = [36.0, 41.5, BACK]
    for k, (f0, f1) in enumerate(zip(ends, ends[1:])):
        d = 0.27 if k > 4 else 0.235 if k % 2 else -0.42
        rail(FAN, f0, f1 + (0.3 if f1 == ends[-1] else 0), *sorted((s * (WALL_AT - d / f0), s * (WALL_AT + (0.09 if k else 0.035)))))
    # What the hand is on beside the steps there.
    hand = [beside(s, f, 0.33, mix(foot(f), foot(f + 1.2), 0.5) + 0.93) for f in [31.2 + 1.18 * q for q in range(13)]]
    put(pipe("iron", hand, 0.021, 8))
    for q in range(0, 13, 3):
        f = 31.2 + 1.18 * q
        p = hand[q]
        put(pipe("iron", [[p[0], p[1] - 0.02, p[2]], beside(s, f, 0.30, p[1] - 0.075), beside(s, f, 0.225, p[1] - 0.075)], 0.009, 6))

# A lamp in its can. It looks along -z.
things["can"] = [
    pipe("iron", [[0, 0, 0.10], [0, 0, -0.05]], 0.085, 14),
    cloth("side", [[[0.068 * f * math.sin(TAU * k / 12), 0.068 * f * math.cos(TAU * k / 12), -0.035] for k in range(13)] for f in (1.0, 0.0)], [0, 0, -1]),
]

# Railings along both aisles, from the way across up to the back.
for a in (-AISLE, AISLE):
    line = []
    for k in range(10, 21):
        far = ROWS[k] - 0.05
        y = LEVEL[k]
        p, q = at(FAN, far, a, y), at(FAN, far, a, y + 0.90)
        line.append(q)
        put(pipe("iron", [p, q], 0.017, 8))
        put(lathe("iron", p, [[0.042, 0], [0.042, 0.010], [0.017, 0.014]], 12))
        rail(FAN, far - 0.02, far + 0.02, a - 0.02 / far, a + 0.02 / far)
    put(pipe("iron", line, 0.022, 8))
    put(pipe("iron", [[p[0], p[1] - 0.32, p[2]] for p in line], 0.012, 6))
    rail(FAN, ROWS[10] - 0.05, ROWS[20] - 0.05, a - 0.02 / 38, a + 0.02 / 38)

# ---- What is behind the last row ----

GATE = math.asin(8.7 / BACK)
for a0, a1, n in ((-SPAN, -AISLE - 0.95 / 45, 14), (-AISLE + 0.75 / 45, AISLE - 0.75 / 45, 14), (AISLE + 0.95 / 45, SPAN, 14)):
    # Leather in panels, with light on it from below.
    y1 = 1.08
    many = round((a1 - a0) * 45 / 1.05)
    for q in range(many):
        b0, b1 = mix(a0, a1, q / many) + 0.006 / 45, mix(a0, a1, (q + 1) / many) - 0.006 / 45
        put(swept("leather-lit", FAN, [(45.22, 0.13), (45.245, 0.15), (45.25, 0.6), (45.245, y1 - 0.05), (45.22, y1 - 0.03)], b0, b1, 2, (1, 0)))
        put(swept("leather", FAN, [(44.60, 0.2), (44.60, y1 - 0.03)], b0, b1, 1, (-1, 0)))
    put(ring_block("stitch", FAN, 44.61, 45.225, a0, a1, 0.0, y1 - 0.03, n))
    put(ring_block("oak", FAN, 44.57, 45.29, a0 - 0.02 / 45, a1 + 0.02 / 45, y1 - 0.03, y1, n, 0.008))
    put(plate("oak", FAN, 44.57, 45.29, a0, a1, y1 - 0.03, n, -1))
    put(swept("wash", FAN, [(45.262, 0.045), (45.262, 0.015)], a0 + 0.004, a1 - 0.004, n, (1, 0)))
    put(ring_block("iron", FAN, 45.22, 45.258, a0, a1, 0.0, 0.06, n, ends=False))
    rail(FAN, 44.4, 45.29, a0, a1)
n = 16
for s in (-1, 1):
    a0, a1 = sorted((s * GATE, s * WALL_AT))
    put(drum("rib-back", FAN, BACK, 0, CEILING, a0, a1, n, -1))
    for q in range(1, 48):
        b = mix(a0, a1, q / 48)
        put(swept("rib", FAN, sharp([(BACK, CEILING), (BACK - 0.05, CEILING), (BACK - 0.05, 0.0), (BACK, 0.0)])[2:6], b - 0.05 / BACK, b + 0.05 / BACK, 1, (-1, 0)))
    put(ring_block("plinth", FAN, BACK - 0.065, BACK, a0, a1, 0.0, 0.12, n, ends=False))
    rail(FAN, BACK - 0.05, BACK + 0.4, a0, a1)
    # A way out, with its sign.
    b = s * deg(21)
    p = at(FAN, BACK - 0.09, b, 2.35)
    put(thing("way-out", p, -b))
things["way-out"] = [
    block("iron", [0, 0, 0.0], [0.42, 0.17, 0.05]),
    *sides("exit", [0, 0, -0.002], [0.36, 0.11, 0.05], "z"),
]
# Over the way in it is dark.
put(drum("soot", FAN, BACK, 3.48, CEILING, -GATE, GATE, 12, -1))

# ---- The ceiling of the theater ----

put(plate("soot", FAN, 9.0, BACK, -WALL_AT - 0.02, WALL_AT + 0.02, CEILING, 20, -1))
for s in (-1, 1):
    put(sheet("night", [0, CEILING, -46], [s * 12.4, CEILING, -46], [0, CEILING, -37], [0, -1, 0]))
for q, far in enumerate((21.0, 24.6, 28.2, 31.8, 35.4, 39.0, 42.6)):
    # Beams that hang down, with lamps before and behind them.
    put(swept("night", FAN, sharp([(far - 0.16, CEILING), (far - 0.16, CEILING - 0.34), (far + 0.16, CEILING - 0.34), (far + 0.16, CEILING)]), -WALL_AT, WALL_AT, 18, (-1, 0)))
    many = 5 + q
    for k in range(many):
        a = mix(-WALL_AT * 0.88, WALL_AT * 0.88, k / (many - 1))
        put(dot_lamp("down", at(FAN, far + 1.75, a, CEILING), 0.058))
        if k < many - 1:
            a += WALL_AT * 0.88 / (many - 1)
            put(dot_lamp("down", at(FAN, far + 0.75, a, CEILING), 0.040))
# Pale boards that throw the sound back, over the front of the stage.
for s in (-1, 1):
    for x0, x1, far in ((1.0, 3.8, 0.0), (4.1, 7.0, 0.35)):
        z = -38.2 + far
        y = CEILING - 0.75
        a, b, c, d = [s * x0, y + 0.10, z - 1.0], [s * x1, y + 0.25, z - 1.0], [s * x0, y + 0.42, z + 1.0], [s * x1, y + 0.55, z + 1.0]
        m = [(p + q) / 2 for p, q in zip(a, d)]
        m[1] -= 0.10
        for tri in ((a, b), (b, d), (d, c), (c, a)):
            put(cloth("reflector", [[tri[0], tri[1]], [m, m]], [0, -1, 0]))
        put(pipe("iron", [a, b, d, c, a], 0.018, 4))
        for p in (a, b, c, d):
            put(pipe("iron", [p, [p[0], CEILING, p[2]]], 0.006, 3))
# The lamps that are on whoever is on the stage.
things["three"] = [
    block("iron", [0, 0.24, 0.02], [1.42, 0.05, 0.06]),
    *[q for i in (-1, 0, 1) for q in (
        lathe("iron", [0.46 * i, 0, 0], [[0.165, -0.10], [0.175, -0.10], [0.175, 0.06], [0.11, 0.20], [0, 0.21]], 16),
        lathe("spot", [0.46 * i, -0.075, 0], [[0.150, 0.0], [0, -0.004]], 16),
    )],
]
for x in (-3.6, 3.6):
    put(thing("three", [x, CEILING - 0.62, -36.2], tilt=0.5))
    for i in (-0.6, 0.6):
        put(pipe("iron", [[x + i, CEILING - 0.42, -36.1], [x + i, CEILING, -36.1]], 0.012, 5))
# ---- The way in, and the exhibit hall ----

HALL, DISC, LOW, TOP = 20.5, 14.28, 6.6, 8.55
MOUTH = math.pi - math.asin(8.7 / HALL)
Z0, Z1 = FAN[1] + BACK * math.cos(GATE), HUB[1] + HALL * math.cos(MOUTH)
OVERHEAD = 3.48
put(floor("stone-floor", -8.75, -11.2, 8.75, Z1 + 0.02, 0.004))
for s in (-1, 1):
    x = s * 8.7
    put(cloth("stone", [[[x, OVERHEAD, Z0 + 3.2], [x, OVERHEAD, Z1]], [[x, 0, Z0 + 3.2], [x, 0, Z1]]], [-s, 0, 0]))
    # Next to the theater it is dark, behind a post of steel.
    put(cloth("soot", [[[x, OVERHEAD, Z0 - 0.3], [x, OVERHEAD, Z0 + 3.2]], [[x, 0, Z0 - 0.3], [x, 0, Z0 + 3.2]]], [-s, 0, 0]))
    put(box("steel", [x - s * 0.05, 0, Z0 + 3.17], [x + s * 0.01, OVERHEAD, Z0 + 3.23]))
    put(box("plinth", [x - s * 0.012, 0.0, Z0 + 3.3], [x, 0.05, Z1 - 0.02]))
    walls.append([[min(x, x + s * 0.4), Z0 - 0.3], [max(x, x + s * 0.4), Z1]])
# Its ceiling is in broad pieces that bend as the rows do, with black and small lamps between.
slots = [47.1, 49.5, 51.9, 54.3, 56.7, 59.1, 61.4]
for a, b in zip(slots, slots[1:]):
    g = math.asin(8.7 / a)
    dark = a < 49.0
    # Straight at its sides: wide enough to go into the walls.
    put(plate("soot" if dark else "ceiling", FAN, a + (0.07 if a > 47.2 else 0), b - 0.07, -g, g, OVERHEAD, 10, -1))
    if b < 61:
        g = math.asin(8.7 / b)
        put(plate("slot", FAN, b - 0.075, b + 0.075, -g, g, OVERHEAD + 0.06, 10, -1))
        put(drum("slot", FAN, b - 0.07, OVERHEAD, OVERHEAD + 0.06, -g, g, 10, 1), drum("slot", FAN, b + 0.07, OVERHEAD, OVERHEAD + 0.06, -g, g, 10, -1))
        for k in range(7):
            put(dot_lamp("pin", at(FAN, b, mix(-g * 0.9, g * 0.9, k / 6), OVERHEAD + 0.055), 0.034, frame="iron"))

# The wall of the hall bends the other way, and leaves a corner to either side of the last.
last = [at(FAN, slots[-1] - 0.07, mix(-1, 1, k / 24) * math.asin(8.7 / slots[-1]), OVERHEAD) for k in range(25)]
for side in (1, -1):
    # A hair over the piece beside it, and into the walls.
    some = [([1.0025 * p[0], p[1] + 0.002, p[2] - 0.03], [1.0025 * p[0], p[1] + 0.002, max(p[2], HUB[1] - math.sqrt((HALL - 0.008) ** 2 - p[0] ** 2))]) for p in last if p[0] * side > 5.7]
    put(cloth("ceiling", [[p for p, _ in some], [q for _, q in some]], [0, -1, 0]))


def line_on(far0, far1, a, y, wide=0.012, n=1):
    """A joint in a floor or a ceiling, out from the middle."""
    d = wide / 2
    s, c = math.sin(a), math.cos(a)
    p = lambda far, q: [HUB[0] + far * s + q * c, y, HUB[1] + far * c - q * s]
    return [[p(far0, -d), p(far0, d)], [p(far1, -d), p(far1, d)]]


# The floor: ground so smooth that everything shows in it. Its joints go round and out.
WHOLE = math.pi
for k in range(4):
    a0 = -WHOLE + k * WHOLE / 2
    put(plate("hall-floor", HUB, 0.0, 10.0, a0, a0 + WHOLE / 2, 0.0, 16))
    put(plate("hall-floor", HUB, 10.0, HALL, a0, a0 + WHOLE / 2, 0.0, 24))
for far in (5.0, 10.0, 15.0):
    put(plate("joint", HUB, far - 0.006, far + 0.006, -WHOLE, WHOLE, 0.0012, 72))
for k in range(16):
    put(cloth("joint", line_on(5.0 if k % 2 == 0 else 10.0, 16.4, TAU * k / 16, 0.0012), [0, 1, 0]))
for far, many, by in ((3.2, 6, 0.2), (7.5, 12, 0.0), (12.4, 18, 0.1)):
    for k in range(many):
        p = at(HUB, far, TAU * k / many + by)
        put(lathe("puck", p, [[0.068, 0], [0.066, 0.003], [0.052, 0.003], [0.050, 0.0022], [0, 0.0022]], 20))

# The ceiling hangs in it as one white disc, cut by rings of black with lamps in them.
RINGS = [(2.8, 20), (5.8, 24), (9.0, 36), (12.3, 48)]
G = 0.10
edges = [0.0] + [v for far, _ in RINGS for v in (far - G, far + G)] + [DISC]
for a, b in zip(edges[::2], edges[1::2]):
    for k in range(4):
        put(plate("ceiling", HUB, a, b, -WHOLE + k * WHOLE / 2, -WHOLE + (k + 1) * WHOLE / 2, LOW, 18, -1))
for far, many in RINGS:
    put(plate("slot", HUB, far - G, far + G, -WHOLE, WHOLE, LOW + 0.09, 72, -1))
    put(drum("slot", HUB, far - G, LOW, LOW + 0.09, -WHOLE, WHOLE, 72, 1), drum("slot", HUB, far + G, LOW, LOW + 0.09, -WHOLE, WHOLE, 72, -1))
    for k in range(many):
        put(dot_lamp("pin", at(HUB, far, TAU * (k + 0.5) / many, LOW + 0.075), 0.036, frame="iron"))
for k in range(16):
    a = TAU * k / 16
    for (f0, f1) in ((2.9, 5.7), (5.9, 8.9), (9.1, 12.2), (12.4, DISC)):
        if f0 > 6 or k % 2 == 0:
            put(cloth("joint", line_on(f0, f1, a, LOW - 0.0012, 0.010), [0, -1, 0]))
# Its rim, in steps.
SLAB = 14.70
# How far out the wall ends that Craig stands before.
BACK_AT = 13.60
put(swept("slot", HUB, sharp([(DISC, LOW), (DISC, LOW + 0.10), (DISC + 0.16, LOW + 0.10), (DISC + 0.16, LOW + 0.03), (DISC + 0.30, LOW + 0.03), (DISC + 0.30, LOW + 0.16), (SLAB, LOW + 0.16)]), -WHOLE, WHOLE, 96, (1, 0)))
# Light out of it, down the walls that stand under it.
for k in range(4):
    put(swept("rim", HUB, [(DISC + 0.03, LOW + 0.094), (DISC + 0.13, LOW + 0.094)], -WHOLE + k * WHOLE / 2, -WHOLE + (k + 1) * WHOLE / 2, 24, (0, -1)))

# The stairs go round with the wall, from the lobby down to where the hall meets the way in.
# Between the lobby's floor and the wall of the stairs it is open, and there the lift stands.
TOP_AT, END_AT, OPEN_AT = deg(42), deg(139), deg(46)
WALL, IN = 17.70, 17.90
FLIGHTS, STEPS = 4, 15
RISE = UP / (FLIGHTS * STEPS)
FLIGHT, LANDING = deg(18.9), (END_AT - TOP_AT - FLIGHTS * deg(18.9)) / (FLIGHTS - 1)


def stair(t):
    """How high the stairs are, so far round from their top."""
    y = UP
    for f in range(FLIGHTS):
        a = f * (FLIGHT + LANDING)
        if t < a:
            return y
        if t < a + FLIGHT:
            return y - (t - a) / FLIGHT * RISE * STEPS
        y -= RISE * STEPS
    return max(y, 0.0)


for s in (-1, 1):
    for f in range(FLIGHTS):
        a = TOP_AT + f * (FLIGHT + LANDING)
        y = UP - f * STEPS * RISE
        for k in range(STEPS):
            b0, b1 = a + FLIGHT * k / STEPS, a + FLIGHT * (k + 1) / STEPS
            if s < 0:
                b0, b1 = -b1, -b0
            top = y - RISE * (k + 1)
            if top > 0.01:
                put(plate("stone-step", HUB, IN, HALL, b0, b1, top, 2))
            face = b0 if s > 0 else b1
            put(cut("stone-step", HUB, IN, HALL, face, top, top + RISE, s))
            # A line that shows where each one ends.
            d = 0.035 / 19.2
            e0, e1 = sorted((face - s * 0.012 / 19.2, face - s * d))
            put(plate("joint", HUB, IN + 0.1, HALL - 0.1, e0, e1, top + RISE + 0.0015, 1))
        y0 = y - STEPS * RISE
        if s > 0:
            floors.append(dict(area=[[-21, 0], [21, 50]], bend=bend(HUB, IN, HALL + 0.3, a, a + FLIGHT), height=y, rise=y0 - y, tread="Tile"))
        else:
            floors.append(dict(area=[[-21, 0], [21, 50]], bend=bend(HUB, IN, HALL + 0.3, -a - FLIGHT, -a), height=y0, rise=y - y0, tread="Tile"))
        if f < FLIGHTS - 1:
            b0, b1 = sorted((s * (a + FLIGHT), s * (a + FLIGHT + LANDING)))
            put(plate("stone-step", HUB, IN, HALL, b0, b1, y0, 5))
            floors.append(dict(area=[[-21, 0], [21, 50]], bend=bend(HUB, IN, HALL + 0.3, b0, b1), height=y0, tread="Tile"))
    # What is between them and the hall: a wall of stone whose top goes down with them, in
    # one soft line.
    n = 168
    smooth_ = lambda t: sum(stair(t + d * deg(0.22)) for d in range(-3, 4)) / 7
    line = [(TOP_AT + (END_AT - TOP_AT) * k / n) for k in range(n + 1)]
    top = [smooth_(t - TOP_AT) + 1.02 for t in line]
    order = 1 if s > 0 else -1
    row = lambda far, lift: [at(HUB, far, s * t, y + lift) for t, y in zip(line, top)][::order]
    ground = lambda far: [at(HUB, far, s * t, 0.0) for t in line][::order]
    under = lambda far: [at(HUB, far, s * t, max(0.0, stair(t - TOP_AT) - 0.2)) for t in line][::order]
    m = len(line) // 2
    put(
        cloth("stone", [row(WALL, -0.02), ground(WALL)], [-s * math.sin(line[m]), 0, -math.cos(line[m])]),
        cloth("stone", [row(IN, -0.02), under(IN)], [s * math.sin(line[m]), 0, math.cos(line[m])]),
        cloth("stone-step", [row(WALL, -0.02), row(WALL + 0.015, 0.0), row(IN - 0.015, 0.0), row(IN, -0.02)], [0, 1, 0]),
        cut("stone", HUB, WALL, IN, s * END_AT, 0.0, top[-1] - 0.02, s),
        # The lobby's floor ends over the back of the hall, and so do the stairs there.
        cut("stone", HUB, WALL, HALL, s * TOP_AT, 0.0, UP, -s),
    )
    ends = sorted((s * TOP_AT, s * END_AT))
    rail(HUB, WALL - 0.05, IN + 0.03, *ends, eyes=[-1e4, UP])
    rail(HUB, WALL - 0.05, IN + 0.03, *ends, eyes=[UP, 1e4])
    rail(HUB, SLAB - 0.07, SLAB + 0.05, *sorted((s * OPEN_AT, s * END_AT)), eyes=[UP, 1e4])
    rail(HUB, IN - 0.02, IN + 0.09, *sorted((s * (TOP_AT - deg(0.8)), s * TOP_AT)), eyes=[8.0, 1e4])
    rail(HUB, IN - 0.02, IN + 0.09, *sorted((s * END_AT, s * (END_AT + deg(1.2)))), eyes=[-1e4, 4.0])
    # With what one holds on to there.
    rail(HUB, HALL - 0.07, HALL + 0.6, *sorted((s * TOP_AT, s * (END_AT + deg(1.2)))))
        # Something to hold on to, along the wall and along the top of the inner one.
    for f in range(FLIGHTS):
        # A rail for each flight, level for a hand's breadth at both ends.
        a = f * (FLIGHT + LANDING)
        for far, many in ((HALL - 0.085, 3), (IN + 0.075, 0)):
            ends = (a + deg(0.2), a + FLIGHT)
            way = [a - deg(0.9)] + [mix(*ends, k / 8) for k in range(9)] + [a + FLIGHT + deg(1.0)]
            high = [stair(way[1])] + [stair(t) for t in way[1:-1]] + [stair(way[-2])]
            line_ = [at(HUB, far, s * (TOP_AT + t), y + 0.90) for t, y in zip(way, high)]
            put(pipe("iron", line_, 0.021, 8))
            for q in range(1, 10, 4) if many else ():
                p, t = line_[q], s * (TOP_AT + way[q])
                put(pipe("iron", [[p[0], p[1] - 0.02, p[2]], at(HUB, far, t, p[1] - 0.07), at(HUB, HALL, t, p[1] - 0.07)], 0.008, 5))
    # The wall of the hall, which goes all the way up to the lobby there.
    pieces = 6
    for q in range(pieces):
        b0, b1 = sorted((s * mix(TOP_AT, MOUTH, q / pieces), s * mix(TOP_AT, MOUTH, (q + 1) / pieces)))
        put(drum("stone", HUB, HALL, 0.0, UP, b0, b1, 8, -1))
    # The edge of the lobby's floor over them, and its underside behind the hall's ceiling.
    b0, b1 = sorted((s * TOP_AT, s * END_AT))
    put(drum("white", HUB, SLAB, LOW + 0.16, UP - 0.05, *sorted((s * OPEN_AT, s * END_AT)), 28, 1))
    # What closes the ring behind the lift: smooth boards, one of them a door.
    a = s * OPEN_AT
    put(cut("white", HUB, BACK_AT, WALL, a, 0.0, UP - 0.05, s))
    rail(HUB, BACK_AT, WALL, *sorted((a - s * 0.02, a)), eyes=[-1e4, 4.0])
    for f0, f1, y0, y1 in ((14.10, 14.112, 0, LOW), (15.30, 15.312, 0, UP - 0.1), (16.50, 16.512, 0, UP - 0.1), (15.30, 16.512, 2.40, 2.412), (BACK_AT, 15.3, 2.40, 2.412), (16.5, WALL, 2.40, 2.412)):
        put(cut("joint", HUB, f0, f1, a + s * 0.0003, y0, y1, s))
rail(HUB, HALL - 0.01, HALL + 0.6, -MOUTH, MOUTH)
# Over the way to the theater, up to the lobby, with its name.
A0, A1 = MOUTH, TAU - MOUTH
put(drum("stone", HUB, HALL, OVERHEAD, 7.0, A0, A1, 64, -1))


def letters(text, high, baseline):
    """What is cut into the wall, in SF Pro as there. The font is not ours to hand out: it
    is read here, from developer.apple.com/fonts, and only the shapes of these letters are
    kept. Each is made of bands from top to bottom."""
    big = 1400
    files = [f for f in Path.home().glob(".local/share/fonts/**/SF-Pro-Display-Light.otf")] + [f for f in Path("/usr/share/fonts").glob("**/SF-Pro-Display-Light.otf")]
    if not files:
        raise SystemExit("The name on the wall needs SF Pro: https://developer.apple.com/fonts")
    font = ImageFont.truetype(str(files[0]), big)
    cap = -font.getbbox("T", anchor="ls")[1]
    size, apart = high / cap, 0.018 * big
    wide = sum(font.getlength(c) + apart for c in text) - apart
    pen = -wide / 2
    for c in text:
        x0, y0, x1, y1 = font.getbbox(c, anchor="ls")
        box = [math.floor(x0), math.floor(y0), math.ceil(x1), math.ceil(y1)]
        if c != " ":
            mask = Image.new("L", (box[2] - box[0] + 2, box[3] - box[1]), 0)
            ImageDraw.Draw(mask).text((1 - box[0], -box[1]), c, 255, font, anchor="ls")
            w, h = mask.size
            pixels = mask.load()
            rows = []
            for y in sorted({*range(0, h, 9), h - 1}):
                line = [False] + [pixels[x, y] > 127 for x in range(w)] + [False]
                turns = [x for x in range(1, w + 2) if line[x] != line[x - 1]]
                rows.append((y, list(zip(turns[::2], turns[1::2]))))
            open_ = []
            done = []
            for y, runs in rows:
                left, after = list(runs), []
                for strand in open_:
                    _, a, b = strand[-1]
                    met = [r for r in runs if r[0] < b and r[1] > a]
                    others = [s for s in open_ if s is not strand and len(met) == 1 and s[-1][1] < met[0][1] and s[-1][2] > met[0][0]]
                    if len(met) == 1 and not others:
                        strand.append((y, *met[0]))
                        after.append(strand)
                        left.remove(met[0])
                    else:
                        # It ends or parts here, and what goes on begins on this line.
                        lo, hi = (min(r[0] for r in met), max(r[1] for r in met)) if met else (a, b)
                        strand.append((y, max(a, lo), min(b, hi)) if met else (y - 4, a, b))
                        done.append(strand)
                open_ = after + [[(y, *r)] for r in left]
            for strand in done + open_:
                if len(strand) < 2:
                    continue
                kept = [strand[0]]
                for k in range(1, len(strand) - 1):
                    (y0, a0, b0), (y1, a1, b1), (y2, a2, b2) = kept[-1], strand[k], strand[k + 1]
                    t = (y1 - y0) / (y2 - y0)
                    if abs(mix(a0, a2, t) - a1) + abs(mix(b0, b2, t) - b1) > 1.5:
                        kept.append(strand[k])
                kept.append(strand[-1])
                place = lambda x, y: at(HUB, HALL - 0.004, math.pi - (pen + box[0] + x) * size / HALL, baseline - (box[1] + y) * size)
                put(cloth("cut-name", [[place(a, y), place(b, y)] for y, a, b in kept], [0, 0, 1]))
        pen += font.getlength(c) + apart


letters("Steve Jobs Theater", 0.27, 4.795)
put(plate("ceiling", HUB, SLAB, HALL + 0.1, END_AT, TAU - END_AT, 7.0, 16, -1))
for s in (-1, 1):
    b0, b1 = sorted((s * END_AT, s * MOUTH))
    # Between the end of the stairs and the way in the ceiling is as low.
    put(cut("white", HUB, SLAB, HALL, s * END_AT, 7.0, UP, -s))
put(drum("white", HUB, SLAB, LOW + 0.16, 7.0, END_AT, TAU - END_AT, 16, 1))
put(swept("cove", HUB, [(HALL - 0.55, 6.98), (HALL - 0.42, 6.98)], END_AT + 0.02, TAU - END_AT - 0.02, 16, (0, -1)))

# ---- The wall that Craig stands before, and his screen ----

HIS = deg(54)
for k in range(4):
    b0, b1 = mix(-HIS, HIS, k / 4), mix(-HIS, HIS, (k + 1) / 4)
    put(swept("white", HUB, [(13.10, LOW + 0.02), (13.10, 0.0)], b0, b1, 14, (-1, 0)))
    put(swept("white", HUB, [(BACK_AT, LOW + 0.02), (BACK_AT, 0.0)], b0, b1, 14, (1, 0)))
for k in range(1, 8):
    a = mix(-HIS, HIS, k / 8)
    put(swept("joint", HUB, [(13.097, LOW), (13.097, 0.0)], a - 0.0005, a + 0.0005, 1, (-1, 0)))
for s in (-1, 1):
    put(cut("white", HUB, 13.10, BACK_AT, s * HIS, 0.0, LOW + 0.02, s))
rail(HUB, 13.10, BACK_AT, -HIS, HIS, eyes=[-1e4, 4.0])
CRAIG = dict(center=[0, 1.86, 37.08], half=[3.2, 1.8], angles=[math.pi, 0, 0])
put(
    box("black", [-3.25, 0.0, 37.09], [3.25, 3.71, 37.40]),
    sheet("night", [-3.25, 3.71, 37.085], [3.25, 3.71, 37.085], [-3.25, 0.0, 37.085], [0, 0, -1]),
)
rail((0, 37.13 + 200), 199.96, 200.08, math.pi - 3.25 / 200, math.pi + 3.25 / 200, eyes=[-1e4, 4.0])

# Nothing stands on the floor of the hall, as whenever Craig is there.

# ---- The lift: glass, round, and turning by half on its way. There is one ----

LIFT, TURN = 16.20, -deg(52.6)
CAB, WIDE, SPIN, HIGH = 1.17, 0.46, deg(171), 2.46
SHAFT = 1.32


def frame_(of, far, a0, a1, low, high, r=0.011):
    """The edges of a bent pane of glass."""
    o = (0.0, 0.0)
    arc = lambda y: [at(o, far, mix(a0, a1, k / 6), y) for k in range(7)]
    return [pipe(of, arc(low), r, 5), pipe(of, arc(high), r, 5), *[pipe(of, [at(o, far, a, low), at(o, far, a, high)], r, 6) for a in (a0, a1)]]


O = (0.0, 0.0)
# What goes up and down. It has no roof, and stands on a disc with a dark edge.
things["cab"] = [
    lathe("cab-floor", [0, 0, 0], [[1.235, -0.006], [1.23, 0.004], [1.20, 0.006], [0, 0.006]], 48),
    lathe("black", [0, 0, 0], [[0, -0.170], [1.17, -0.170], [1.235, -0.150], [1.235, -0.006]], 48),
    lathe("cab-steel", [0, HIGH, 0], [[1.185, 0], [1.250, 0], [1.250, 0.085], [1.185, 0.085], [1.185, 0]], 48),
    *ring_block("cab-steel", O, 1.200, 1.235, WIDE, TAU - WIDE, 0.0, 0.050, 40),
    *[pipe("cab-steel", [at(O, 1.217, a, 0.0), at(O, 1.217, a, HIGH)], 0.019, 8) for a in (WIDE + 0.02, TAU - WIDE - 0.02)],
    *[pipe("cab-seal", [at(O, 1.217, a, 0.05), at(O, 1.217, a, HIGH)], 0.007, 5) for a in (1.75, math.pi, TAU - 1.75)],
    drum("pane", O, 1.217, 0.05, HIGH, WIDE + 0.02, TAU - WIDE - 0.02, 40),
    pipe("cab-steel", [at(O, 1.135, mix(1.05, TAU - 0.80, k / 30), 0.93) for k in range(31)], 0.017, 8),
    *[pipe("cab-steel", [at(O, 1.135, a, 0.93), at(O, 1.217, a, 0.93)], 0.008, 5) for a in (1.12, 1.9, 2.75, 3.6, 4.4, TAU - 0.87)],
    # Its buttons.
*ring_block("cab-steel", O, 1.135, 1.165, WIDE + 0.265, WIDE + 0.375, 1.015, 1.385, 3, 0.004),
    *[pipe("cab-light", [at(O, 1.136, WIDE + 0.32, y), at(O, 1.128, WIDE + 0.32, y)], 0.023, 14) for y in (1.13, 1.27)],
]
things["cab"] = [q for v in things["cab"] for q in (v if isinstance(v, list) else [v])]
grip = lambda far: pipe("cab-steel", [at(O, far - 0.045, 0.07, 0.80), at(O, far - 0.045, 0.07, 1.45)], 0.012, 8)
things["cab-door"] = [*frame_("cab-steel", 1.210, 0.004, WIDE, 0.035, HIGH - 0.03, 0.010), drum("pane", O, 1.210, 0.035, HIGH - 0.03, 0.004, WIDE, 8)]
things["shaft-door"] = [*frame_("cab-seal", SHAFT - 0.012, 0.004, WIDE, 0.035, HIGH + 0.10, 0.012), drum("pane", O, SHAFT - 0.012, 0.035, HIGH + 0.10, 0.004, WIDE, 8)]
# All panes that stay where they are.
things["glass"] = []
glaze = things["glass"].append
m = at(HUB, LIFT, TURN)
m = (m[0], m[2])
# Up there one gets out onto the floor behind it, and down here toward the theater.
upper = math.pi / 2 + TURN
lower = upper + SPIN
lifts = [dict(middle=list(m), floors=[0.0, UP], door=lower, turn=-SPIN)]
top_ = UP + 3.66
# The three rails it winds down along, each on its studs.
for by in (-TAU / 3, 0.0, TAU / 3):
    a_of = lambda y: lower + math.pi + by * 0.92 - SPIN * y / UP
    put(pipe("cab-steel", [at(m, SHAFT - 0.040, a_of(y), y) for y in (0.05 + (UP + 2.6) * k / 60 for k in range(61))], 0.026, 7))
    for k in range(13):
        y = 0.5 + 0.90 * k
        put(pipe("iron", [at(m, SHAFT - 0.05, a_of(y), y), at(m, SHAFT + 0.035, a_of(y), y)], 0.026, 7))
# Three broad rings hold the glass, and thin ones are over its doors.
for y, h, of in ((HIGH + 0.13, 0.06, "cab-steel"), (4.45, 0.32, "cab-steel"), (UP - 0.30, 0.34, "cab-steel"), (UP + HIGH + 0.13, 0.06, "cab-steel"), (top_ - 0.16, 0.16, "cab-steel")):
    out_ = 0.07 if h > 0.1 else 0.05
    put(lathe(of, [m[0], y, m[1]], [[SHAFT - 0.01, 0], [SHAFT + out_, 0], [SHAFT + out_, h], [SHAFT - 0.01, h], [SHAFT - 0.01, 0]], 48))
for y0, y1, door in ((0.0, HIGH + 0.13, lower), (UP + 0.04, UP + HIGH + 0.13, upper)):
    # A curb round the glass, and its edges beside the door.
    put(ring_block("cab-steel", m, SHAFT, SHAFT + 0.045, door + WIDE + 0.02, door + TAU - WIDE - 0.02, y0, y0 + 0.10, 40, 0.004))
    glaze(drum("pane", m, SHAFT + 0.02, y0 + 0.10, y1, door + WIDE + 0.02, door + TAU - WIDE - 0.02, 40))
    for a in (door + WIDE + 0.02, door - WIDE - 0.02):
        put(pipe("cab-steel", [at(m, SHAFT + 0.02, a, y0), at(m, SHAFT + 0.02, a, y1)], 0.024, 8))
    for a in (1.55, 2.62, TAU - 2.62, TAU - 1.55):
        put(pipe("seal", [at(m, SHAFT + 0.02, door + a, y0 + 0.1), at(m, SHAFT + 0.02, door + a, y1)], 0.008, 5))
for y0, y1 in ((HIGH + 0.19, 4.45), (4.77, UP - 0.30), (UP + HIGH + 0.19, top_ - 0.16)):
    glaze(drum("pane", m, SHAFT + 0.02, y0, y1, 0.0, TAU, 48))
    for k in range(6):
        a = lower + TAU * (k + 0.5) / 6
        put(pipe("seal", [at(m, SHAFT + 0.02, a, y0), at(m, SHAFT + 0.02, a, y1)], 0.008, 5))
# What it goes down into.
put(lathe("black", [m[0], 0.0015, m[1]], [[SHAFT, 0], [0, 0.0]], 48))
# Up there the floor reaches out to its door.
reach = [mix(-0.85, 0.85, k / 16) for k in range(17)]
near = lambda y: [at(m, SHAFT + 0.075, upper + w, y) for w in reach]
ledge = [math.hypot(p[0] - HUB[0], p[2] - HUB[1]) for p in near(0.0)]
edge = lambda y: [at(HUB, far, -OPEN_AT, y) for far in ledge]
put(
    cloth("stone-floor", [edge(UP), near(UP)], [0, 1, 0]),
    cloth("white", [edge(UP - 0.28), near(UP - 0.28)], [0, -1, 0]),
    cloth("steel", [near(UP), near(UP - 0.28)], [-math.sin(upper), 0, -math.cos(upper)]),
    *[cloth("steel", [[edge(UP)[k], near(UP)[k]], [edge(UP - 0.28)[k], near(UP - 0.28)[k]]], at((0, 0), 1.0, TURN + w * math.pi)) for k, w in ((0, 0 if ledge[0] > ledge[-1] else 1), (-1, 1 if ledge[0] > ledge[-1] else 0))],
)


# ---- The lobby ----

put(plate("stone-floor", HUB, SLAB, WALL + 0.02, -OPEN_AT, OPEN_AT, UP, 22))
put(plate("stone-floor", HUB, WALL, HALL + 0.1, -TOP_AT, TOP_AT, UP, 22))
put(plate("stone-floor", HUB, SLAB, HALL + 0.1, END_AT, TAU - END_AT, UP, 20))
for k in range(4):
    a0 = -WHOLE + k * WHOLE / 2
    put(plate("stone-floor", HUB, 0.0, 10.0, a0, a0 + WHOLE / 2, UP, 16))
    put(plate("stone-floor", HUB, 10.0, SLAB, a0, a0 + WHOLE / 2, UP, 24))
for far in (5.0, 10.0):
    put(plate("joint-pale", HUB, far - 0.006, far + 0.006, -WHOLE, WHOLE, UP + 0.0012, 72))
for k in range(16):
    put(cloth("joint-pale", line_on(5.0 if k % 2 == 0 else 10.0, SLAB, TAU * k / 16, UP + 0.0012), [0, 1, 0]))
# As far as the door of the lift.
TURN_END = -TURN - 0.5 / LIFT
high = dict(over=5.0, height=UP, tread="Tile")
floors += [
    dict(area=[[-21, 3], [21, 46]], round=[list(HUB), SLAB + 0.05], **high),
    dict(area=[[-21, 3], [21, 46]], bend=bend(HUB, SLAB, IN, -TURN_END, OPEN_AT), **high),
    dict(area=[[-21, 3], [21, 46]], bend=bend(HUB, IN - 0.05, HALL + 0.3, -TOP_AT, TOP_AT), **high),
    dict(area=[[-21, 3], [21, 46]], bend=bend(HUB, SLAB, HALL + 0.3, END_AT, TAU - END_AT), **high),
]
for s in (-1, 1):
    # Glass round where the floor is open, its edges, and what holds it.
    b0, b1 = sorted((s * OPEN_AT, s * END_AT))
    put(pipe("pane-edge", [at(HUB, SLAB - 0.03, mix(b0, b1, k / 40), UP + 1.08) for k in range(41)], 0.012, 6))
    glaze(drum("pane", HUB, SLAB - 0.03, UP + 0.04, UP + 1.08, b0, b1, 40))
    put(ring_block("steel", HUB, SLAB - 0.06, SLAB, b0, b1, UP - 0.05, UP + 0.045, 40, 0.004))
    # At the lower end of them it goes across.
    a = s * END_AT
    put(pipe("pane-edge", [at(HUB, SLAB, a, UP + 1.08), at(HUB, HALL, a, UP + 1.08)], 0.012, 6))
    glaze(cut("pane", HUB, SLAB, HALL, a, UP + 0.04, UP + 1.08, 1))
    put(ring_block("steel", HUB, SLAB, HALL, *sorted((a, a + s * 0.0026)), UP - 0.05, UP + 0.045, 1))
    rail(HUB, SLAB - 0.05, HALL, *sorted((a - s * 0.001, a + s * 0.002)), eyes=[8.0, 1e4])
    # At its other end too, but for the way to the lift.
    a = s * OPEN_AT
    for f0, f1 in ((SLAB, WALL),) if s > 0 else ((SLAB, LIFT - 0.68), (LIFT + 0.68, WALL)):
        put(pipe("pane-edge", [at(HUB, f0, a, UP + 1.08), at(HUB, f1, a, UP + 1.08)], 0.012, 6))
        glaze(cut("pane", HUB, f0, f1, a, UP + 0.04, UP + 1.08, 1))
        put(ring_block("steel", HUB, f0, f1, *sorted((a, a + s * 0.0026)), UP - 0.05, UP + 0.045, 1))
        rail(HUB, f0 - 0.05, f1, *sorted((a - s * 0.001, a + s * 0.004)), eyes=[8.0, 1e4])
    # And beside the stairs from there to their top.
    put(cut("stone", HUB, WALL, IN, s * TOP_AT, UP, UP + 1.0, -s))
rail(HUB, HALL - 0.02, HALL + 0.6, MOUTH - 0.1, TAU - MOUTH + 0.1, eyes=[5.0, 1e4])
ROOF = UP + 6.6
# Glass all round, in 44 pieces.
glaze(drum("pane", HUB, HALL, UP + 0.05, ROOF - 0.05, -WHOLE, WHOLE, 88))
for k in range(44):
    a = TAU * (k + 0.5) / 44
    put(pipe("seal", [at(HUB, HALL, a, UP), at(HUB, HALL, a, ROOF)], 0.017, 5))
put(ring_block("steel", HUB, HALL - 0.05, HALL + 0.05, -WHOLE, WHOLE, UP, UP + 0.05, 88, 0.006, ends=False))
put(ring_block("seal", HUB, HALL - 0.04, HALL + 0.04, -WHOLE, WHOLE, ROOF - 0.05, ROOF, 88, ends=False))
# Doors to four sides.
things["doors"] = [
    *[pipe("seal", [[x, 0, 0], [x, 2.65, 0]], 0.022, 5) for x in (-1.05, -0.01, 0.01, 1.05)],
    pipe("seal", [[-1.05, 2.65, 0], [1.05, 2.65, 0]], 0.022, 5),
    *[pipe("steel", [[x, 0.70, z], [x, 1.55, z]], 0.014, 8) for x in (-0.10, 0.10) for z in (-0.06, 0.06)],
    *[pipe("steel", [[x, y, -0.06], [x, y, 0.06]], 0.008, 5) for x in (-0.10, 0.10) for y in (0.80, 1.45)],
]
for a in (0.0, deg(178.0), deg(171), deg(-171)):
    put(thing("doors", at(HUB, HALL, a, UP), -a))
# Nothing stands in there: one sees across it from any side.
# The roof is one lens that nothing but the glass holds up.
RIM = 23.62
for a, b in ((0.0, 3.0), (3.0, 6.4), (6.4, 10.0), (10.0, 13.8), (13.8, 17.4), (17.4, 20.6), (20.6, 22.9)):
    put(plate("roof", HUB, a + (0.05 if a else 0), b - 0.05, -WHOLE, WHOLE, ROOF, 72, -1))
    # A groove, closed to its sides: from far off one looks along it, and past them.
    put(plate("roof-rib", HUB, b - 0.05, b + 0.05, -WHOLE, WHOLE, ROOF + 0.04, 72, -1))
    put(drum("roof-rib", HUB, b - 0.05, ROOF, ROOF + 0.04, -WHOLE, WHOLE, 72, 1))
    put(drum("roof-rib", HUB, b + 0.05, ROOF, ROOF + 0.04, -WHOLE, WHOLE, 72, -1))
for far, many in ((6.4, 16), (13.8, 32), (17.4, 44)):
    for k in range(many):
        put(dot_lamp("star", at(HUB, far, TAU * k / many, ROOF + 0.03), 0.036, frame="iron"))
# Brighter ones over the stairs, which are a long way down.
for s in (-1, 1):
    for k in range(17):
        for far in (17.4, 19.6) if k % 2 else (19.6,):
            put(dot_lamp("beam", at(HUB, far, s * mix(TOP_AT + 0.03, END_AT - 0.03, k / 16), ROOF + 0.03), 0.040, frame="iron"))
for k in range(44):
    a = TAU * k / 44
    put(cloth("roof-seam", line_on(3.05 if k % 4 == 0 else 6.45, 22.9, a, ROOF - 0.002, 0.024), [0, -1, 0]))
put(swept("roof", HUB, [(22.85, ROOF), (23.40, ROOF + 0.10), (RIM, ROOF + 0.24), (23.40, ROOF + 0.36), (16.0, ROOF + 0.85), (0.0, ROOF + 1.15)], -WHOLE, WHOLE, 88, (0, -1)))

# ---- What is round it ----


def ground_at(far, a):
    """How high the land is, so far from the lobby."""
    x, z = far * math.sin(a), far * math.cos(a)
    lift = ease((far - 33) / 45)
    return UP - 0.22 + lift * (2.6 + 1.5 * math.sin(0.061 * x + 1.0) + 1.2 * math.sin(0.052 * z - 0.6) + 0.5 * math.sin(0.17 * x + 0.13 * z))


n = 96
put(plate("terrace", HUB, HALL, 31.0, -WHOLE, WHOLE, UP - 0.02, n))
for k in range(44):
    put(cloth("joint-pale", line_on(HALL + 0.1, 31.0, TAU * (k + 0.5) / 44, UP - 0.017, 0.022), [0, 1, 0]))
put(swept("white", HUB, sharp([(31.0, UP - 0.02), (31.0, UP + 0.02), (31.34, UP + 0.02), (31.34, UP - 0.3)]), -WHOLE, WHOLE, n, (-1, 0)))
for of, fars in (("mulch", (31.3, 33, 35, 37, 39.5)), ("meadow", (39.5, 43, 47, 53, 60)), ("lawn", (60, 70, 82, 96, 112, 130))):
    put(cloth(of, [[at(HUB, far, -WHOLE + TAU * k / n, ground_at(far, TAU * k / n - WHOLE)) for k in range(n + 1)] for far in fars], [0, 1, 0]))
things["tuft"] = [dict(q, of=dice.choice(["straw", "straw", "straw-b"])) for q in tufts(3, 0.95, 24)]
things["tuft-b"] = [dict(q, of=dice.choice(["straw", "straw-b"])) for q in tufts(9, 0.80, 20)]
things["rush"] = [dict(q, of=dice.choice(["sage", "sage", "straw-b"])) for q in tufts(14, 1.15, 22)]
for k, (wide_, high_, of) in enumerate(((0.85, 0.75, ("sage", "sage", "toyon")), (1.05, 1.15, ("toyon", "toyon", "sage")), (0.65, 0.50, ("sage", "straw-b", "sage")))):
    things[f"shrub-{k}"] = shrub(60 + k, wide_, high_, 63, of=of, size=0.24)
# Beds all round the terrace, which grow together in drifts, and thin out in the meadow.
drift = lambda a, far: math.sin(5 * a + 0.3 * far) + math.sin(11 * a - 0.5 * far + 2)
for k in range(560):
    a, far = TAU * 0.618034 * k, 31.75 + 8 * dice.random() ** 1.2 if k % 5 else 40 + 16 * dice.random()
    kinds = ["tuft", "tuft", "tuft-b", "rush"] if drift(a, far) > -0.2 else ["rush", "shrub-0", "shrub-1", "shrub-2", "tuft-b"]
    put(thing(dice.choice(kinds), at(HUB, far, a, ground_at(far, a) - 0.03), dice.uniform(0, 6)))
# Benches of wood stand out there, near its edge.
things["bench-out"] = [
    *[block("bench-wood", [0, 0.42, 0.095 * (q - 3.5)], [2.40, 0.05, 0.080], 0.006) for q in range(8)],
    *[block("bench-wood", [x, 0.20, 0], [0.09, 0.39, 0.70], 0.006) for x in (-1.05, 0, 1.05)],
]
for k in range(9):
    a = TAU * (k + 0.35) / 9
    put(thing("bench-out", at(HUB, 28.6, a, UP - 0.02), -a))


def clump(of, seed, w, h, cols=11, rows=6, rough=0.0):
    """Leaves as one sees them from afar: a round mass with lumps, flat below."""
    rng = random.Random(seed)
    waves = [(rng.randint(2, 5), rng.randint(1, 4), rng.uniform(0, 7), rng.uniform(0.05, 0.11)) for _ in range(5)]
    out = []
    for j in range(rows + 1):
        v = math.pi * j / rows
        row = []
        for k in range(cols + 1):
            u = TAU * (k % cols) / cols
            r = 1 + sum(m * math.sin(p * u + q * v + o) for p, q, o, m in waves) * math.sin(v)
            if k == cols:
                row.append(row[0])
                continue
            r += rng.uniform(-rough, rough) * (1 if 0 < j < rows else 0)
            y = math.cos(v)
            row.append([w * r * math.sin(v) * math.sin(u), h * r * (y if y > 0 else 0.62 * y), w * r * math.sin(v) * math.cos(u)])
        out.append(row)
    return cloth(of, out)


def tree(seed, high, wide, near=False):
    """An oak or an olive as they stand there: a few limbs, and leaves in clouds."""
    rng = random.Random(seed)
    lean = rng.uniform(-0.3, 0.3)
    fork = high * 0.24
    out = [pipe("bark", [[0, -0.3, 0], [0.4 * lean, fork * 0.6, 0.1], [lean, fork, 0]], 0.13, 7)]
    many = 10
    clouds = []
    for k in range(many):
        # Lower ones farther out, and one on top.
        t = k / (many - 1)
        a = 2.39996 * k + rng.uniform(-0.3, 0.3)
        far = wide * 0.66 * math.cos(t * math.pi / 2) ** 0.7 * rng.uniform(0.85, 1.1)
        w = wide * rng.uniform(0.36, 0.46) * (1 - 0.15 * t)
        h = w * rng.uniform(0.78, 0.95)
        p = [lean + far * math.sin(a), mix(0.44, 0.88, t) * high, far * math.cos(a)]
        clouds.append((p, w, h))
    # What is all but hidden in others would only show as something dark between them.
    def shows(me):
        p, w, h = me
        seen = 0
        for i in range(200):
            y = 1 - (2 * i + 1) / 200
            q = [p[0] + w * math.sqrt(1 - y * y) * math.sin(2.39996 * i), p[1] + h * y * (1 if y > 0 else 0.62), p[2] + w * math.sqrt(1 - y * y) * math.cos(2.39996 * i)]
            seen += all(o is me or ((q[0] - o[0][0]) / o[1]) ** 2 + ((q[2] - o[0][2]) / o[1]) ** 2 + ((q[1] - o[0][1]) / o[2] / (1 if q[1] > o[0][1] else 0.62)) ** 2 > 1 for o in clouds)
        return seen / 200
    while min(map(shows, clouds)) < 0.24:
        clouds.remove(min(clouds, key=shows))
    for k, (p, w, h) in enumerate(clouds):
        if k % 3 == 0:
            out.append(pipe("bark", [[lean, fork, 0], p], 0.05, 4))
        out.append(spun(clump(rng.choice(["crown", "crown", "crown-b"]), seed * 31 + k, w, h, 14, 7, 0.17), p, rng.uniform(0, 6)))
        if near:
            # Leaves that stand out of it all over, so that it does not end in a line.
            some = []
            for q in range(53):
                y = 1 - 1.75 * (q + 0.5) / 53
                u, s = 2.39996 * q, math.sqrt(max(0, 1 - y * y))
                way = [s * math.sin(u), y * (1 if y > 0 else 0.62), s * math.cos(u)]
                long = rng.uniform(0.34, 0.58)
                by = rng.uniform(0.86, 1.02)
                some.append(leaflet([p[0] + w * by * way[0], p[1] + h * by * way[1], p[2] + w * by * way[2]], [way[i] + rng.uniform(-0.7, 0.7) for i in range(3)], long, long * 0.55, rng, creased=False))
            out.append(leaves("crown-leaf", some))
    return out


def conifer(seed, high, wide):
    """A redwood as they stand behind it: one dark spire, in ragged tiers."""
    rng = random.Random(seed)
    rows, n, cols = [], 20, 11
    for j in range(n + 1):
        t = j / n
        r = wide * (1 - t) ** 0.85 * (1.0 if j % 2 else 0.62) + 0.02
        row = [[r * b * math.sin(TAU * k / cols + 0.3 * j), high * (0.10 + 0.90 * t) - (0.35 * r if j % 2 else 0), r * b * math.cos(TAU * k / cols + 0.3 * j)] for k in range(cols) for b in [rng.uniform(0.72, 1.15)]]
        rows.append(row + [row[0]])
    return [pipe("bark", [[0, -0.4, 0], [0, high * 0.3, 0]], 0.28, 6), outward(cloth("needles", rows))]


for k, (high_, wide_) in enumerate(((6.4, 3.0), (7.8, 3.4), (5.4, 2.8), (8.8, 3.6))):
    things[f"tree-{k}"] = tree(40 + k, high_, wide_)
    things[f"tree-near-{k}"] = tree(40 + k, high_, wide_, True)
for k in range(74):
    a = TAU * k / 74 + dice.uniform(-0.05, 0.05)
    # Fewer where one looks out at the ring.
    out_ = abs(math.remainder(a - deg(112), TAU))
    if out_ < 0.42 and k % 4:
        continue
    far = dice.uniform(42, 66) if k % 3 else dice.uniform(36, 44)
    put(thing(f"tree-{'near-' if far < 46 else ''}{dice.randrange(4)}", at(HUB, far, a, ground_at(far, a)), dice.uniform(0, 6)))


def swept_rows(of, rows, toward):
    return cloth(of, rows, toward)


for k in range(4):
    things[f"conifer-{k}"] = conifer(80 + k, 13 + 2.2 * k, 2.3 + 0.25 * k)
for k in range(30):
    a = TAU * (k + dice.uniform(-0.45, 0.45)) / 30
    far = dice.uniform(64, 84)
    if abs(math.remainder(a - deg(112), TAU)) > 0.42:
        put(thing(f"conifer-{dice.randrange(4)}", at(HUB, far, a, ground_at(far, a)), dice.uniform(0, 6)))
# The woods behind them: nothing but their tops, one before the other.
for k in range(10):
    things[f"wood-{k}"] = [clump("wood", 300 + k, 5.2 + 0.25 * k, 5.6 - 0.2 * k, 12, 7, 0.09)]
for ring_, many in ((73, 62), (81, 70), (90, 76)):
    for k in range(many):
        a = TAU * (k + dice.uniform(-0.3, 0.3)) / many
        if abs(math.remainder(a - deg(112), TAU)) < (0.36 if ring_ < 85 else 0.30):
            continue
        far = ring_ + dice.uniform(-3, 3)
        put(thing(f"wood-{dice.randrange(10)}", at(HUB, far, a, UP + dice.uniform(1.6, 4.0) + (ring_ - 73) * 0.16), dice.uniform(0, 6)))
# The ring, beyond the meadow: four floors of glass, with a white blade over each.
AT, WIDE_ = deg(112), 230.0
MID = (HUB[0] + 330 * math.sin(AT), HUB[1] + 330 * math.cos(AT))
r0, r1 = AT + math.pi - 0.62, AT + math.pi + 0.62
for f in range(4):
    y = UP + 1.0 + 4.9 * f
    put(drum("far-glass", MID, WIDE_ - 1.8, y, y + 4.5, r0, r1, 60, 1))
    put(swept("fin", MID, sharp([(WIDE_ - 1.8, y + 4.4), (WIDE_ + 2.2, y + 4.4), (WIDE_ + 2.3, y + 4.62), (WIDE_ - 1.8, y + 4.9)]), r0, r1, 60, (0, -1)))
put(swept("roof", MID, sharp([(WIDE_ + 1.0, UP + 20.6), (WIDE_ + 1.0, UP + 21.6), (WIDE_ - 20, UP + 23.4)]), r0, r1, 60, (1, 0)))
# Hills behind all of it.
for q, (far, high_) in enumerate(((820, 74), (1050, 120))):
    rng = random.Random(70 + q)
    hs = [(m, rng.uniform(0, 7), rng.uniform(0.5, 1) / m**0.7) for m in range(2, 22)]
    line = [high_ * (0.42 + 0.17 * sum(h * math.sin(m * TAU * k / 180 + p) for m, p, h in hs)) for k in range(180)]
    line.append(line[0])
    put(swept_rows("hill", [[at(HUB, far, TAU * k / 180, UP + line[k]) for k in range(181)], [at(HUB, far, TAU * k / 180, UP - 8) for k in range(181)]], None))
    # Seen from its middle.
    rows = shapes[-1]["rows"]
    n_ = cross(minus(rows[1][0], rows[0][0]), minus(rows[0][1], rows[0][0]))
    if dot(n_, [HUB[0] - rows[0][0][0], 0, HUB[1] - rows[0][0][2]]) < 0:
        shapes[-1]["rows"] = rows[::-1]
# ---- The six before Craig ----

# ---- All that is said of it ----

rest = dict(cushion=0.735, back=0.20, lean=0.18, front=0.31, feet=1.20, lying=False, arms=None)
a = deg(14.6)
fan = lambda far, n: [[round(v, 2) for v in (at(FAN, far, mix(-a, a, k / n))[0], at(FAN, far, mix(-a, a, k / n))[2])] for k in range(n + 1)]
world = dict(
    format=1,
    name="Steve Jobs Theater",
    sky=True,
    glass="glass",
    materials={k: v for k, v in materials.items()},
    things=things,
    shapes=shapes,
    chairs={"bench": dict(thing="chair", eyes=1.20, rest=rest, shape=[[-PLACE / 2, -0.315], [PLACE / 2, -0.315], [PLACE / 2, 0.355], [-PLACE / 2, 0.355]])},
    seats=seats,
    home=HOME,
    outline=fan(18.6, 8) + fan(40.6, 12)[::-1],
    parts=[
        dict(screen=SCREEN, stage=fan(18.9, 8) + fan(19.6, 8)[::-1], area=[[-1e3, -1e3], [1e3, -8.5]]),
        dict(screen=CRAIG, stage=[[-3.25, 36.8], [3.25, 36.8], [3.25, 37.4], [-3.25, 37.4]], area=[[-1e3, -8.5], [1e3, 1e3]]),
    ],
    lifts=dict(cab="cab", leaf="cab-door", gate="shaft-door", r=CAB, wide=WIDE, takes=13.0, all=lifts),
    floors=floors,
    walls=walls,
    rails=rails,
    light=dict(
        walls=[[[-25, FRONT - 0.02, -46], [25, CEILING + 0.02, -8.9]], [[-20.6, -0.02, -11.3], [20.6, UP - 0.02, 45.1]], [[-90, UP - 0.4, -90], [90, 70, 130]]],
        hearts=[[0, -1.2, -28], [0, 1.7, 24.55], [0, UP + 1.8, 24.55]],
        kept=[1.0, 1.35, 14, 1.0],
        much=[0.98, 1.6, 6.0],
        lamps=[0.25, 2.6],
        lit=[1, 1, 1],
        # Out there it is as bright whatever is on in the theater.
        guide=[1.0, 1.0, 1.0],
        film=[2.4, 2.4, 2.4],
    ),
    sounds=[
        dict(name="Keynote", size=[34, 11, 36], ears=[17, 2.2, 18], walls=[[0.35, 0.35], [0.25, 0.3], [0.3, 0.3]], times=[0.9, 0.75, 0.5], wet=0.06, open=False, ambience="theater"),
        dict(name="Exhibit", size=[41, 6, 41], ears=[20, 1.6, 20], walls=[[0.8, 0.8], [0.8, 0.7], [0.8, 0.8]], times=[1.5, 1.2, 0.7], wet=0.07, open=False, ambience="hall"),
    ],
)

OUT.write_text(written(world))
print(f"{len(shapes)} shapes, {len(things)} things, {sum(len(s['at']) for s in seats)} seats, {OUT.stat().st_size // 1024} KB")
