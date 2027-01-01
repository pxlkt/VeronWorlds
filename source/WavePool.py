#!/usr/bin/env python3
"""Builds the Wave Pool: build/WavePool.json, a resort by the sea.

Its palms, plants, hotel and islands are grown and bent by rules, which is more
than anyone would write down by hand. README.md says what to run after this:

    ./WavePool.py

Meters, x to the right, y up, z toward the back. The water is at 0, the deck round it
at DECK, and the terrace behind that at HIGH.
"""
import math
import random
from pathlib import Path

import kit
from kit import *

OUT = Path(__file__).resolve().parent / "build/WavePool.json"
OUT.parent.mkdir(exist_ok=True)
DECK, STEP, HIGH = 0.375, 0.525, 0.675
# Where one walks: to either side, ahead beside the screen, and back.
SIDE, AHEAD, BACK, PAVILION, ROOM = 17.0, -14.6, 16.0, 9.3, 24.0
SEA = -4.0
# The pavilion: half as wide as its posts stand, from where to where, and its roof.
W, Z0, Z1, EAVES, RIDGE = 8.6, 16.6, ROOM + 0.4, HIGH + 2.95, HIGH + 7.1
dice = random.Random(7)

shapes, things, walls = [], {}, []
UP = [0, 1, 0]


# ---- Tools ----


def put(*all_):
    shapes.extend(all_)


def wall(x0, z0, x1, z1):
    walls.append([[min(x0, x1), min(z0, z1)], [max(x0, x1), max(z0, z1)]])


def post(x, z, half):
    """What is in the way of something that stands there."""
    wall(x - half, z - half, x + half, z + half)


# ---- What it is made of ----


materials = {
    **kit.materials,
    # The pool and what is round it.
    "paver": print_(0, 0.105, tile=2.4, rough=0.9, grain="Floor"),
    "beach": print_(0, 0.115, tile=2.4, grain="Floor", kind="Sunk"),
    "coping": plain([0.66, 0.60, 0.50], False, rough=2.0),
    "basin": print_(1, 0.20, tile=1.0, grain="Floor", kind="Sunk"),
    "basin-wall": print_(1, 0.20, tile=1.0, grain="Wall", kind="Sunk"),
    "ledge": print_(2, 0.135, tile=1.5, grain="Wall", kind="Dull"),
    "ledge-sunk": print_(2, 0.12, tile=1.5, grain="Wall", kind="Sunk"),
    "vent": dict(kind="Dull", tint=[0.02, 0.03, 0.035], tile=2),
    "tube": plain([0.86, 0.23, 0.16], False, rough=0.6),
    # Light, all of it warm but what is under water.
    "under": glow("Guide", [0.62, 0.92, 1.0], 3.2),
    "strip": glow("Guide", [1, 0.66, 0.34], 0.9),
    "uplight": glow("Guide", [1, 0.72, 0.42], 45.0),
    "back-bar": glow("Guide", [0.72, 0.42, 0.20], 0.6),
    "window": glow("Guide", [0.60, 0.44, 0.27], 0.12),
    # The pavilion.
    "thatch": print_(3, 0.12, tile=2.2, grain="Wall", kind="Dull"),
    # What grows. How fine its light is kept is little: there is a lot of it.
    "frond": dict(kind="Dull", tint=[0.170, 0.330, 0.062], tile=0.6, fine=0.16, thin=True),
    "frond-b": dict(kind="Dull", tint=[0.130, 0.275, 0.050], tile=0.6, fine=0.16, thin=True),
    "frond-young": dict(kind="Dull", tint=[0.260, 0.420, 0.090], tile=0.6, fine=0.16, thin=True),
    "frond-dry": dict(kind="Dull", tint=[0.46, 0.32, 0.15], tile=0.6, fine=0.12, thin=True),
    "trunk": dict(kind="Dull", layer="Concrete", tint=[0.36, 0.305, 0.235], tile=0.45, fine=0.5),
    "coconut": plain([0.20, 0.25, 0.06], fine=0.4),
    "coconut-old": plain([0.33, 0.20, 0.07], fine=0.4),
    # Darker than the wall behind the bar, which shone through as if there were none.
    "amber": plain([0.17, 0.055, 0.010], False, rough=0.3),
    # Stones of a wall, each cut by hand from another block.
    "stone-a": dict(kind="Dull", layer="Concrete", tint=[0.300, 0.262, 0.212], tile=0.7, fine=0.4),
    "stone-b": dict(kind="Dull", layer="Concrete", tint=[0.385, 0.340, 0.275], tile=0.7, fine=0.4),
    "stone-c": dict(kind="Dull", layer="Concrete", tint=[0.225, 0.198, 0.170], tile=0.7, fine=0.4),
    "stone-d": dict(kind="Dull", layer="Concrete", tint=[0.345, 0.275, 0.200], tile=0.7, fine=0.4),
    "gap": dict(kind="Dull", tint=[0.045, 0.040, 0.034], tile=0.7, fine=0.4),
    "rock": dict(kind="Dull", layer="Concrete", tint=[0.17, 0.155, 0.135], tile=1.6, fine=0.2),
    "rock-b": dict(kind="Dull", layer="Concrete", tint=[0.24, 0.22, 0.185], tile=1.6, fine=0.2),
    "lawn": dict(kind="Dull", layer="Teddy", tint=[0.075, 0.150, 0.030], tile=1.3, grain="Floor", fine=0.25),
    "sand": dict(kind="Dull", layer="Teddy", tint=[0.62, 0.53, 0.39], tile=2.0, grain="Floor", fine=0.15),
    # Far off.
    "reef": print_(4, [0.006, 0.090, 0.098], tile=11.0, rough=0.8, grain="Floor", fine=0.06),
    "lagoon": print_(4, [0.004, 0.052, 0.072], tile=17.0, rough=0.8, grain="Floor", fine=0.04),
    "ocean": print_(4, [0.002, 0.018, 0.040], tile=37.0, rough=0.9, grain="Floor", fine=0.02),
    # Its folds turn away here and there, where the sky would be seen through them.
    "island": plain([0.060, 0.105, 0.050], fine=0.05, thin=True),
    "wood": dict(kind="Dull", layer="Teddy", tint=[0.050, 0.110, 0.030], tile=3.0, fine=0.10),
    "wood-b": dict(kind="Dull", layer="Teddy", tint=[0.068, 0.135, 0.034], tile=3.0, fine=0.10),
    "wood-c": dict(kind="Dull", layer="Teddy", tint=[0.040, 0.092, 0.034], tile=3.0, fine=0.10),
    "stucco": plain([0.74, 0.69, 0.60], fine=0.3),
    "panes": plain([0.05, 0.075, 0.085], False, rough=0.25, fine=0.25),
    "curtain": plain([0.60, 0.56, 0.48], fine=0.2),
    "hotel-wood": wood([0.40, 0.24, 0.13], tile=1.6, dull=True, fine=0.35),
}


# ---- What there is more than one of ----


def parasol():
    high, wide, n, m = 2.55, 1.62, 8, 4
    cols = n * m

    def line(far, y, sag=0.0, out_=0.0):
        row = []
        for k in range(cols + 1):
            a = 2 * math.pi * (k % cols) / cols
            t = (k % m) / m
            # Straight from rib to rib, and hanging a little between two.
            flat = math.cos(math.pi / n) / math.cos((t - 0.5) * 2 * math.pi / n)
            loose = math.sin(math.pi * t)
            row.append([(far * flat + out_ * loose) * math.sin(a), y - sag * loose, (far * flat + out_ * loose) * math.cos(a)])
        return row

    out = [
        pipe("teak", [[0, 0.06, 0], [0, high + 0.50, 0]], 0.027, 12),
        lathe("bronze", [0, 1.18, 0], [[0.029, 0], [0.033, 0.004], [0.033, 0.09], [0.029, 0.094]], 12),
        pipe("bronze", [[0.03, 1.225, 0], [0.085, 1.225, 0], [0.085, 1.18, 0]], 0.006, 5),
        lathe("teak", [0, high + 0.57, 0], [[0.020, 0], [0.034, 0.03], [0.030, 0.07], [0.010, 0.10], [0, 0.105]], 12),
        # A foot of stone in two steps, and the pipe the pole stands in.
        lathe("bowl", [0, 0, 0], [[0.285, 0], [0.292, 0.012], [0.292, 0.050], [0.280, 0.062], [0.150, 0.075], [0.140, 0.090], [0.060, 0.098], [0.050, 0.098]], 28),
        lathe("bronze", [0, 0.09, 0], [[0.036, 0], [0.036, 0.26], [0.030, 0.262]], 12),
        pipe("bronze", [[0.030, 0.27, 0], [0.075, 0.27, 0]], 0.007, 6),
        cloth("canvas", [line(0.20, high + 0.43), line(0.55, high + 0.26, 0.010), line(0.95, high + 0.11, 0.026), line(1.32, high - 0.02, 0.034), line(wide, high - 0.12, 0.036)], both=True),
        # A small roof over the hole that lets the wind through.
        cloth("canvas", [line(0.03, high + 0.58), line(0.30, high + 0.44, 0.012), line(0.31, high + 0.40, 0.012)], both=True),
        cloth("canvas", [line(wide, high - 0.12, 0.036), line(wide * 1.008, high - 0.20, 0.050, 0.012), line(wide * 1.004, high - 0.285, 0.0, 0.020)], both=True),
        cloth("aqua", [line(wide * 1.012, high - 0.268, 0.008, 0.022), line(wide * 1.012, high - 0.286, 0.0, 0.022)], both=True),
        lathe("teak", [0, high + 0.02, 0], [[0.028, 0], [0.060, 0.01], [0.060, 0.05], [0.028, 0.06]], 16),
    ]
    for k in range(n):
        a = 2 * math.pi * k / n
        s, c = math.sin(a), math.cos(a)
        out += [
            pipe("teak-dull", [[0.05 * s, high + 0.475, 0.05 * c], [0.95 * s, high + 0.085, 0.95 * c], [wide * 0.995 * s, high - 0.145, wide * 0.995 * c]], 0.012, 5),
            pipe("teak-dull", [[0.05 * s, high + 0.05, 0.05 * c], [0.80 * s, high + 0.13, 0.80 * c]], 0.009, 5),
        ]
    return out


def drape(x, z, seed):
    """A curtain that is tied to its post."""
    rng = random.Random(seed)
    folds, rows = 13, []
    deep = [rng.uniform(0.6, 1.2) for _ in range(folds)]
    lean = [rng.uniform(-0.25, 0.25) for _ in range(folds)]
    for y, wide, how in [(2.44, 0.155, 0.35), (2.38, 0.160, 0.28), (2.1, 0.140, 0.22), (1.8, 0.118, 0.22), (1.5, 0.095, 0.24), (1.31, 0.055, 0.18), (1.25, 0.050, 0.14), (1.19, 0.056, 0.18), (1.02, 0.090, 0.24), (0.7, 0.108, 0.24), (0.35, 0.116, 0.24), (0.02, 0.130, 0.28)]:
        row = []
        for k in range(4 * folds + 1):
            i = k % (4 * folds) / 2
            fold = int(i) // 2
            a = 2 * math.pi * (i + 0.5 * lean[fold] * min(1, abs(y - 1.25))) / (2 * folds)
            far = wide * (1 + how * deep[fold] * (-0.15 - 0.60 * math.cos(math.pi * i)))
            row.append([x + far * math.sin(a), y + (0.010 * math.sin(3 * i) if y < 0.1 else 0), z + far * math.cos(a)])
        rows.append(row)
    knot = [[x + 0.062 * math.sin(a), 1.25 + 0.006 * math.sin(2 * a), z + 0.062 * math.cos(a)] for a in (2 * math.pi * k / 12 for k in range(13))]
    end = [x * 0.93, 1.05, z * 0.93]
    return [outward(cloth("canvas", rows)), pipe("aqua", knot, 0.014, 6), pipe("aqua", [[x * 0.96, 1.25, z * 0.96], [x * 0.945, 1.16, z * 0.95], end], 0.008, 5), lathe("aqua", [end[0], end[1] - 0.10, end[2]], [[0.022, 0], [0.018, 0.06], [0.012, 0.09], [0.014, 0.10], [0, 0.112]], 8)]


def beam(of, a, b, high, wide):
    """One whose ends are cut to a curve, from `a` to `b` along x or z."""
    way = unit(minus(b, a))
    side = [-way[2], 0, way[0]]
    long = math.sqrt(dot(minus(b, a), minus(b, a)))
    half = high / 2
    profile = [(0, half), (0, half * 0.35), (0.035, -half * 0.05), (0.10, -half * 0.45), (0.16, -half)]
    top = [(x, half) for x, _ in profile]
    line = profile + [(long - x, y) for x, y in profile[::-1]]
    over = [(x, half) for x, _ in line]
    at = lambda q, s: [a[i] + way[i] * q[0] + side[i] * s * wide / 2 + (q[1] if i == 1 else 0) for i in range(3)]
    return [
        cloth(of, [[at(q, 1) for q in over], [at(q, 1) for q in line]], side),
        cloth(of, [[at(q, -1) for q in over], [at(q, -1) for q in line]], [-v for v in side]),
        cloth(of, [[at(q, -1) for q in line], [at(q, 1) for q in line]], [0, -1, 0]),
        cloth(of, [[at((0, half), -1), at((long, half), -1)], [at((0, half), 1), at((long, half), 1)]], [0, 1, 0]),
    ]


def cabana():
    out = []
    for i, x in enumerate((-1.55, 1.55)):
        for j, z in enumerate((-1.3, 1.3)):
            out += [
                block("timber", [x, 1.25, z], [0.115, 2.5, 0.115], 0.012),
                block("bronze", [x, 0.035, z], [0.150, 0.07, 0.150], 0.006),
                block("timber", [x, 2.44, z], [0.155, 0.04, 0.155], 0.008),
                *drape(x * 0.90, z * 0.88, 10 * i + j),
            ]
            # A brace to each side of it.
            sx, sz = -math.copysign(1, x), -math.copysign(1, z)
            out += [
                pipe("timber", [[x, 2.02, z], [x + sx * 0.20, 2.25, z], [x + sx * 0.48, 2.50, z]], 0.030, 6),
                pipe("timber", [[x, 2.02, z], [x, 2.25, z + sz * 0.20], [x, 2.50, z + sz * 0.48]], 0.030, 6),
            ]
    for z in (-1.3, 1.3):
        out += beam("timber", [-1.95, 2.56, z], [1.95, 2.56, z], 0.16, 0.085)
    for x in (-1.55, 1.55):
        out.append(block("timber", [x, 2.55, 0], [0.085, 0.13, 2.52]))
    for k in range(11):
        z = -1.62 + 0.324 * k
        out += beam("timber", [-1.92, 2.695, z], [1.92, 2.695, z], 0.105, 0.045)
    for k in range(7):
        out.append(block("timber", [-1.62 + 0.54 * k, 2.768, 0], [0.050, 0.038, 3.50]))
    # Cloth that hangs between the beams.
    rows = []
    for j in range(25):
        z = -1.24 + 2.48 * j / 24
        sag = 0.13 * abs(math.sin(math.pi * j / 6)) ** 0.8
        rows.append([[x, 2.470 - sag * (1 + 0.09 * math.sin(4 * x + j)), z] for x in (-1.46, -1.1, -0.7, -0.25, 0.25, 0.7, 1.1, 1.46)])
    out.append(cloth("canvas", rows, both=True))
    for j in range(0, 5):
        z = -1.24 + 2.48 * j / 4
        out.append(pipe("bronze", [[-1.5, 2.482, z], [1.5, 2.482, z]], 0.007, 5))
    # A lamp of rattan.
    out += [pipe("bronze", [[0, 2.48, 0], [0, 2.16, 0]], 0.004, 4), *woven([0, 1.90, 0], [[0.03, 0], [0.11, 0.04], [0.14, 0.12], [0.11, 0.21], [0.04, 0.26]], 12, "lantern")]
    # A rug with stripes and a fringe, and slats behind whoever lies there.
    for k in range(9):
        wide = 0.10 if k % 2 else 0.24
        z = -0.70 + 0.17 * k + 0.0
        out.append(block("aqua" if k % 2 else "jute", [0, 0.007, z], [2.10, 0.012, 0.17]))
    for s in (-1, 1):
        fringe = range(105)
        out.append(cloth("jute", [[[s * 1.05, 0.012, -0.785 + 1.53 * k / 104] for k in fringe], [[s * (1.05 + (0.075 if k % 2 else 0.006)), 0.004, -0.785 + 1.53 * k / 104] for k in fringe]], [0, 1, 0]))
    for k in range(13):
        out.append(block("timber", [0, 0.24 + 0.135 * k, 1.31], [2.98, 0.075, 0.022], 0.004))
    for x in (-0.75, 0, 0.75):
        out.append(block("timber", [x, 1.05, 1.335], [0.05, 1.86, 0.03]))
    # A lantern on the floor, by the front.
    out += lantern([-1.18, 0.0, -0.98], 0.42)
    return out


def trunk(high, leans, wide, n, cols, seed):
    """Up to where its leaves begin, with the rings that old ones have left."""
    rng = random.Random(seed)
    a, b = rng.uniform(0, 6), rng.uniform(0.02, 0.05)
    rows = []
    for j in range(2 * n + 1):
        # Each ring widens to its upper edge, and the next begins within it.
        y = high * ((j + 1) // 2 + (0.0 if j % 2 == 0 else -0.16)) / n
        t = y / high
        r_ = wide * (0.60 + 0.34 * (1 - t) ** 2 + 0.70 * math.exp(-t * 20))
        r_ *= (1.040 if j % 2 else 0.955) + rng.uniform(-0.012, 0.012)
        x, z = leans * t**1.7 + b * math.sin(5 * t + a) * t, b * math.sin(4 * t + 1) * t
        row = []
        for k in range(cols + 1):
            q = 2 * math.pi * (k % cols) / cols
            root = 1 + 0.16 * math.exp(-t * 26) * math.sin(5 * q + a)
            row.append([x + r_ * root * math.sin(q), y + 0.006 * math.sin(q + 1.7 * (j // 2)), z + r_ * root * math.cos(q)])
        rows.append(row)
    top = rows[-1]
    mid = [sum(p[i] for p in top[:-1]) / cols for i in range(3)]
    return outward(cloth("trunk", rows)), mid


def palm(seed, high, leans, many, leaves, long, near=True):
    rng = random.Random(seed)
    stem, top = trunk(high, leans, 0.135, 52 if near else 6, 10 if near else 7, seed)
    out = [stem]
    for k in range(many):
        # The youngest stand up, and the oldest hang.
        t = (k + 0.5) / many
        rises = mix(1.22, -0.62, t**0.85) + rng.uniform(-0.10, 0.10)
        of = "frond-young" if t < 0.2 else "frond-dry" if t > 0.92 else rng.choice(["frond", "frond", "frond-b"])
        turn = 2.39996 * k + rng.uniform(-0.22, 0.22)
        from_ = [top[0] + 0.08 * math.sin(turn), top[1] - 0.16 * t, top[2] + 0.08 * math.cos(turn)]
        size = long * (0.72 + 0.28 * math.sin(math.pi * min(1, t + 0.25))) * rng.uniform(0.90, 1.06)
        across = (-1.0, -0.45, 0.0, 0.45, 1.0) if near else (-1.0, 0.0, 1.0)
        out.append(frond(of, from_, turn, rises, size, mix(1.25, 1.55, t), leaves, 0.225 * long, mix(0.35, 1.15, t), rng, across, 0.042 if near else 0.19, rng.uniform(-0.7, 0.7)))
        if near and t > 0.12:
            # The stalk, which is thick where it leaves the trunk.
            s, c = math.sin(turn), math.cos(turn)
            path = [[from_[0] + s * math.cos(rises) * d - 0.02 * s, from_[1] + math.sin(rises) * d - 0.02 - 0.05 * d * d, from_[2] + c * math.cos(rises) * d - 0.02 * c] for d in (-0.04, 0.30, 0.75)]
            out.append(pipe("frond-young", path, 0.021, 5))
    if not near:
        out.append(lathe("trunk", [top[0], high - 0.45, top[2]], [[0.09, 0], [0.17, 0.22], [0.15, 0.45], [0, 0.62]], 7))
        return out
    # The feet of leaves that are gone, in the brown weave that held them.
    out.append(lathe("trunk", [top[0], high - 0.55, top[2]], [[0.085, 0], [0.13, 0.12], [0.17, 0.30], [0.16, 0.50], [0.09, 0.66], [0, 0.74]], 11))
    for k in range(11):
        a = 2.39996 * k
        s, c = math.sin(a), math.cos(a)
        y = high - 0.62 + 0.042 * k
        out.append(blade("frond-dry" if k % 3 else "trunk", a, 1.15, 0.30, 0.055, 0.5, 2, -0.3, rng, [top[0] + 0.05 * s, y, top[2] + 0.05 * c]))
        out[-1]["both"] = k % 3 == 0
    for q in range(2):
        a0 = 2.4 * q + seed
        for k in range(5):
            a = a0 + rng.uniform(-0.55, 0.55)
            y = high - 0.42 - 0.075 * k
            far = 0.20 + 0.05 * math.sin(2.1 * k)
            out.append(lathe("coconut" if k % 3 else "coconut-old", [top[0] + far * math.sin(a), y - 0.12, top[2] + far * math.cos(a)], [[0, 0], [0.050, 0.012], [0.088, 0.070], [0.090, 0.130], [0.055, 0.200], [0, 0.225]], 9))
        out.append(pipe("frond-dry", [[top[0], high - 0.20, top[2]], [top[0] + 0.24 * math.sin(a0), high - 0.28, top[2] + 0.24 * math.cos(a0)], [top[0] + 0.26 * math.sin(a0), high - 0.70, top[2] + 0.26 * math.cos(a0)]], 0.012, 5))
    return out


def bollard():
    out = [
        block("bronze", [0, 0.21, 0], [0.085, 0.46, 0.085], 0.008),
        block("lantern", [0, 0.50, 0], [0.062, 0.12, 0.062]),
        block("bronze", [0, 0.585, 0], [0.115, 0.030, 0.115], 0.008),
    ]
    for k in range(4):
        y = 0.462 + 0.030 * k
        out.append(pipe("bronze", [[a * 0.043, y, b * 0.043] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 0.005, 4))
    for a in (-1, 1):
        for b in (-1, 1):
            out.append(pipe("bronze", [[a * 0.041, 0.43, b * 0.041], [a * 0.041, 0.58, b * 0.041]], 0.006, 4))
    return out


def fan():
    """It hangs from the ridge, with blades like leaves."""
    out = [pipe("bronze", [[0, 0, 0], [0, 1.9, 0]], 0.012, 8), lathe("bronze", [0, -0.12, 0], [[0, 0], [0.05, 0.005], [0.085, 0.04], [0.085, 0.10], [0.04, 0.14], [0.02, 0.16]], 16)]
    rng = random.Random(3)
    for k in range(5):
        a = 2 * math.pi * k / 5
        leaf = blade("rattan", a, 0.0, 0.74, 0.105, 0.05, 6, 0.06, rng, [0.13 * math.sin(a), -0.05, 0.13 * math.cos(a)], foot=0.22, twist=0.0)
        leaf["both"] = True
        out += [leaf, pipe("bronze", [[0.06 * math.sin(a), -0.05, 0.06 * math.cos(a)], [0.30 * math.sin(a), -0.05, 0.30 * math.cos(a)]], 0.010, 5)]
    return out


def ladder():
    """Into the deep end: two bent rails and three steps between them. It faces -x."""
    out = []
    for z in (-0.26, 0.26):
        arch = [[-0.62, -0.02, z], [-0.62, 0.50, z]]
        arch += [[-0.36 - 0.26 * math.cos(a), 0.50 + 0.24 * math.sin(a), z] for a in (math.pi * k / 8 for k in range(1, 8))]
        arch += [[-0.10, 0.50, z], [-0.10, -1.55, z]]
        out += [pipe("steel", arch, 0.020, 10), lathe("steel", [-0.62, 0.0, z], [[0.045, 0], [0.045, 0.008], [0.022, 0.014]], 14)]
    for y in (-0.62, -0.92, -1.22):
        out.append(block("steel", [-0.09, y, 0], [0.085, 0.022, 0.50], 0.006))
    for z in (-0.26, 0.26):
        # What holds it off the wall.
        out.append(pipe("steel", [[-0.10, -1.45, z], [-0.245, -1.45, z]], 0.014, 8))
        out.append(lathe("steel", [-0.10, -1.565, z], [[0, 0], [0.020, 0.012], [0.020, 0.016]], 10))
    return out


def buoy():
    """A ring for whoever needs it, on a post, with its rope."""
    out = [block("timber", [0, 0.72, 0], [0.085, 1.44, 0.085], 0.010), block("bronze", [0, 0.03, 0], [0.13, 0.06, 0.13], 0.005), block("timber", [0, 1.46, 0], [0.12, 0.035, 0.12], 0.008)]
    n, m = 28, 8
    rows = []
    for j in range(m + 1):
        b = 2 * math.pi * (j % m) / m
        rows.append([[(0.265 + 0.062 * math.cos(b)) * math.sin(2 * math.pi * i / n), 1.05 + (0.265 + 0.062 * math.cos(b)) * math.cos(2 * math.pi * i / n), -0.10 + 0.050 * math.sin(b)] for i in range(n + 1)])
    # Its outside, by the ring's own middle and not by that of the whole.
    p, q, o = rows[0][0], rows[1][0], rows[0][1]
    if dot(cross(minus(q, p), minus(o, p)), [0, 1, 0]) < 0:
        rows = rows[::-1]
    out.append(cloth("bowl", rows))
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        ring = [[(0.265 + 0.067 * math.cos(b)) * math.sin(a), 1.05 + (0.265 + 0.067 * math.cos(b)) * math.cos(a), -0.10 + 0.055 * math.sin(b)] for b in (2 * math.pi * i / 8 for i in range(9))]
        out.append(pipe("tube", ring, 0.018, 6))
    out.append(pipe("jute", [[0.36 * math.sin(a), 1.05 + (0.36 + 0.03 * math.cos(4 * a)) * math.cos(a), -0.10] for a in (2 * math.pi * k / 24 for k in range(25))], 0.007, 5))
    return out


def towels():
    """Shelves with towels rolled up, for whoever comes out of the water. 1.3 wide, and it
    is open to -z."""
    out = []
    for x in (-0.62, 0.62):
        out.append(block("teak", [x, 0.60, 0], [0.045, 1.20, 0.42], 0.006))
    for y in (0.09, 0.46, 0.83):
        out.append(block("teak", [0, y, 0], [1.20, 0.030, 0.41], 0.005))
    out += [block("teak", [0, 1.215, 0], [1.40, 0.040, 0.50], 0.010), *sides("boards", [0, 0.60, 0.195], [1.20, 1.18, 0.018], "zZ")]
    for q, y in enumerate((0.105, 0.475, 0.845)):
        for row in range(2):
            many = 9 - row
            for k in range(many):
                x = -0.535 + 0.134 * (k + 0.5 * row)
                of = "aqua" if (k + q) % 4 == 0 else "cream" if q % 2 else "canvas"
                if row and (k + q) % 5 == 4:
                    continue
                out.append(rolled(of, 0.34, 0.063, [x, y + 0.064 + 0.110 * row, -0.02], math.pi / 2, n=20))
    out += folded(["cream", "aqua", "cream", "cream"], [-0.36, 1.235, 0], 0.1, (0.40, 0.30), 4, 0.030)
    out += spun(basket(0.17, 0.20), [0.36, 1.235, 0.0])
    for k in range(3):
        out.append(rolled("canvas", 0.26, 0.05, [0.30 + 0.06 * k, 1.235 + 0.16 + 0.02 * (k % 2), 0.0], 1.2 + 0.2 * k, n=20))
    return out


def bungalow():
    """Over the water, on stilts, under a high roof of leaves. The land is at +z."""
    out = [block("boards", [0, 0, 0], [8.4, 0.22, 9.4])]
    for x in (-3.8, 0, 3.8):
        for z in (-4.3, 0, 4.3):
            out.append(pipe("timber", [[x, -3.6, z], [x, 0, z]], 0.13, 6))
    out += [block("stucco", [0, 1.45, 0.9], [6.0, 2.7, 6.0]), block("hotel-wood", [0, 1.45, -2.12], [5.9, 2.6, 0.06])]
    for x in (-1.9, -0.65, 0.65, 1.9):
        out.append(block("panes", [x, 1.35, -2.17], [1.12, 2.3, 0.05]))
    out.append(block("window", [-3.02, 1.5, 1.4], [0.06, 1.1, 1.6]))
    out.append(block("window", [3.02, 1.5, 1.4], [0.06, 1.1, 1.6]))
    for x in (-3.3, 3.3):
        for z in (-3.7, 4.1):
            out.append(block("timber", [x, 1.45, z], [0.18, 2.8, 0.18]))
    # Its roof, steep on top and flatter where it goes over the terrace.
    n = 20
    ring = rounded(1, 1, 0.12, 2, 2)
    rows = []
    for t, y, w, d in ((0, 6.9, 0.5, 0.9), (1, 5.7, 2.2, 3.0), (2, 4.4, 4.4, 5.4), (3, 3.35, 6.9, 8.3), (4, 2.75, 8.6, 10.2), (5, 2.52, 8.5, 10.1)):
        rows.append([[x * w, y + (0.10 * math.sin(7 * i) if t in (4, 5) else 0), 0.2 + z * d] for i, (x, z) in enumerate(ring)])
    out.append(outward(cloth("thatch", rows)))
    out.append(cloth("thatch", [[[x * 8.4, 2.6, 0.2 + z * 10.0] for x, z in ring], [[0, 2.9, 0.2]] * len(ring)], [0, -1, 0]))
    for x in (-4.1, 4.1):
        out.append(pipe("timber", [[x, 0.95, -4.6], [x, 0.95, -2.2]], 0.04, 4))
        for z in (-4.6, -3.4, -2.2):
            out.append(pipe("timber", [[x, 0, z], [x, 0.95, z]], 0.04, 4))
    for x in (-1.5, 1.5):
        out += [block("canvas", [x, 0.42, -3.6], [0.75, 0.16, 1.5]), block("canvas", [x, 0.72, -2.95], [0.75, 0.55, 0.14], 0, 0.4)]
    return out


def catamaran():
    """Two hulls, and sails that are set."""
    out = []
    for x in (-1.9, 1.9):
        rows = []
        for t, w, y0 in ((0, 0.02, 0.75), (0.12, 0.34, 0.12), (0.4, 0.50, -0.05), (0.8, 0.46, 0.0), (1, 0.36, 0.2)):
            z = -5.5 + 11 * t
            rows.append([[x - w, 1.15, z], [x - w * 0.8, mix(y0, 1.15, 0.4), z], [x, y0, z], [x + w * 0.8, mix(y0, 1.15, 0.4), z], [x + w, 1.15, z], [x - w, 1.15, z]])
        out.append(closed(cloth("bowl", rows)))
    out += [block("bowl", [0, 1.2, 1.2], [4.4, 0.14, 5.0]), block("bowl", [0, 1.85, 1.4], [3.4, 1.2, 2.8], 0.3), block("panes", [0, 1.95, -0.02], [2.9, 0.5, 0.1])]
    out.append(pipe("steel", [[0, 1.2, -0.4], [0, 15.5, -0.1]], 0.09, 6))
    for rows in (
        [[[0.05, 15.2, 0.0], [0.05, 15.2, 0.1], [0.05, 15.2, 0.2]], [[0.05, 9.5, 0.0], [0.45, 9.3, 1.6], [0.35, 9.0, 3.0]], [[0.05, 3.0, 0.0], [0.65, 2.9, 2.6], [0.4, 2.8, 5.0]]],
        [[[0.05, 13.0, -0.4], [0.05, 13.0, -0.45], [0.05, 13.0, -0.5]], [[0.3, 7.5, -0.9], [0.5, 7.4, -1.8], [0.05, 7.2, -2.9]], [[0.4, 2.2, -0.9], [0.7, 2.0, -2.9], [0.05, 1.8, -5.0]]],
    ):
        out.append(cloth("canvas", rows, both=True))
    return out


def boulder(seed, size):
    rng = random.Random(seed)
    waves = [([rng.uniform(-1, 1) for _ in range(3)], rng.uniform(1.5, 5), rng.uniform(0, 6)) for _ in range(7)]
    cols, rows = 11, []
    for j in range(8):
        up = math.pi * (j / 7 - 0.5)
        row = []
        for k in range(cols + 1):
            a = 2 * math.pi * (k % cols) / cols
            d = [math.cos(up) * math.sin(a), math.sin(up), math.cos(up) * math.cos(a)]
            far = 1 + sum(0.10 * math.sin(q * dot(w, d) * 2 + p) for w, q, p in waves)
            row.append([size[i] * far * d[i] for i in range(3)])
        rows.append(row)
    return [closed(cloth("rock" if seed % 2 else "rock-b", rows))]


def hut():
    """A parasol of palm leaves on the beach, with two beds under it."""
    n = 16
    rows = []
    for far, y in ((0.05, 2.95), (0.6, 2.68), (1.2, 2.36), (1.6, 2.10)):
        rows.append([[far * math.sin(2 * math.pi * (k % n) / n), y - (0.10 * (k % 2) if far > 1.5 else 0), far * math.cos(2 * math.pi * (k % n) / n)] for k in range(n + 1)])
    out = [cloth("thatch", rows, both=True), pipe("timber", [[0, -0.3, 0], [0, 2.9, 0]], 0.05, 6)]
    for x in (-0.85, 0.85):
        out += [block("bowl", [x, 0.27, 0.1], [0.66, 0.10, 1.35], 0.03), block("bowl", [x, 0.48, 1.0], [0.66, 0.50, 0.10], 0.03, 0.9), block("teak-dull", [x, 0.03, 0.1], [0.60, 0.40, 1.2])]
    return out


def shaped_pots():
    return {"urn": urn(0.30, 0.62), "urn-low": urn(0.36, 0.44, "bowl"), "urn-small": urn(0.21, 0.40, "clay")}


things.update(
    {
        "tube": [dict(shape="ring", of="tube", at=[0, 0, 0], r=0.4, thick=0.135)],
        "lounger": lounger(),
        "sofa": sofa("aqua"),
        "sofa-terra": sofa("terra"),
        "small-table": small_table(0),
        "small-table-b": small_table(1),
        "small-table-c": small_table(2),
        "parasol": parasol(),
        "cabana": cabana(),
        "sunk": [
            block("steel", [0, 0, 0], [0.02, 0.34, 0.34], 0.008),
            block("under", [0, 0, 0], [0.05, 0.28, 0.28]),
        ],
        "bollard": bollard(),
        "uplight": [lathe("bronze", [0, 0, 0], [[0.07, 0], [0.07, 0.10], [0.055, 0.10]], 10), lathe("uplight", [0, 0.09, 0], [[0.055, 0], [0, 0.001]], 8)],
        "pendant": [
            pipe("bronze", [[0, 0, 0], [0, 1.6, 0]], 0.006, 5),
            *woven([0, -0.50, 0], [[0.05, 0], [0.20, 0.05], [0.31, 0.17], [0.31, 0.29], [0.19, 0.42], [0.04, 0.50]], 16, "shade"),
        ],
        "string-bulb": [lathe("black", [0, -0.055, 0], [[0.014, 0], [0.016, 0.050], [0, 0.056]], 6), lathe("bulb", [0, -0.125, 0], [[0, 0], [0.026, 0.018], [0.028, 0.042], [0.013, 0.072]], 8)],
        "palm-a": palm(3, 7.4, 1.0, 18, 12, 3.4),
        "palm-b": palm(8, 9.2, -0.7, 18, 12, 3.6),
        "palm-c": palm(21, 5.6, 0.5, 16, 11, 3.0),
        "palm-far": palm(5, 8.6, 0.9, 13, 7, 3.7, False),
        "palm-far-b": palm(17, 10.4, -1.3, 12, 7, 3.6, False),
        "agave": agave(1),
        "agave-pot": agave(2, 0.55),
        "grass-a": tufts(2),
        "grass-b": tufts(12, 1.15, 38),
        "mat-a": ground_cover(1, 0.24, 0.20),
        "mat-b": ground_cover(2, 0.28, 0.16),
        "fern": sword_fern(3, 0.62),
        "fern-pot": sword_fern(4, 0.40, 13, 10),
        "broad-pot": broad(24, 0.80, 9, 1, wide=0.10),
        "monstera-pot": monstera(6, 0.50),
        "flowering-pot": shrub(22, 0.36, 0.46, 99, 8, ("leaf", "fern"), "petal-white", 0.11),
        "monstera": monstera(5, 0.80),
        "broad-a": broad(4, 1.5, 11, 0),
        "broad-b": broad(14, 1.25, 10, 4),
        "banana": broad(6, 2.9, 10, 0, 0.30, 0.095),
        "broad-far": broad(4, 1.5, 8, 0, fine=False),
        "banana-far": broad(6, 2.9, 8, 0, 0.2, 0.10, fine=False),
        "bush": shrub(9, 0.58, 0.66, 162),
        "flowering": shrub(10, 0.55, 0.62, 153, 8),
        "flowering-white": shrub(20, 0.50, 0.70, 153, 8, ("leaf", "fern"), "petal-white"),
        "bush-far": shrub(11, 0.95, 1.0, 45, 0, ("leaf", "leaf-light"), size=0.43),
        "ladder": ladder(),
        "buoy": buoy(),
        "towels": towels(),
        "bag": bag(),
        "towel-aqua": draped("aqua", 0.40, 1),
        "towel-cream": draped("cream", 0.42, 2),
        "stool": stool(),
        "fan": fan(),
        "glass-stem": stemmed(),
        **{f"bottle-{k}": bottle(k) for k in range(5)},
        **shaped_pots(),
        "bungalow": bungalow(),
        "catamaran": catamaran(),
        "hut": hut(),
        "balcony-chair": [
            closed(cloth("rattan", [[[x, y, z] for y, z in ((0.0, -0.30), (0.42, -0.30), (0.40, 0.18), (0.95, 0.32), (0.92, 0.38), (0.30, 0.30), (0.0, 0.30), (0.0, -0.30))] for x in (-0.31, 0.31)], both=True)),
            *(cloth("rattan", [[[x, 0, -0.30], [x, 0.60, -0.30]], [[x, 0, 0.30], [x, 0.60, 0.30]]], both=True) for x in (-0.31, 0.31)),
            *sides("bowl", [0, 0.45, -0.06], [0.52, 0.10, 0.50], "Yz"),
        ],
        **{f"boulder-{k}": boulder(k, [1.3 + 0.3 * k, 0.8 + 0.2 * (k % 2), 1.0 + 0.2 * k]) for k in range(4)},
    }
)


# ---- How large they are ----


def outline(name):
    """A chair from above."""
    p = corners(things[name])
    (x0, x1), (z0, z1) = ((min(v), max(v)) for v in ([q[0] for q in p], [q[2] for q in p]))
    # Its cushion hangs over its sides a little more than over its ends.
    x0, x1, z0, z1 = x0 + 0.016, x1 - 0.016, z0 + 0.003, z1 - 0.003
    return r([[x0, z0], [x1, z0], [x1, z1], [x0, z1]])


OVER = 0.0


def plant(names, x, z, y, within, bed):
    """One of these there, or near it: none hangs far over the edges of `within`, from
    x to x and from z to z, where people walk, and all grow out of the `bed`."""
    x0, x1, z0, z1 = within
    for _ in range(40):
        name, turn = dice.choice(names), dice.uniform(0, 6.28)
        spots = [turned(p[0], p[2], turn) for p in corners(things[name])]
        (a0, a1), (b0, b1) = ((min(v), max(v)) for v in zip(*spots))
        low, high = (x0 - OVER - a0, z0 - OVER - b0), (x1 + OVER - a1, z1 + OVER - b1)
        if low[0] <= high[0] and low[1] <= high[1]:
            at = [min(max(v, a), b) for v, a, b in zip((x, z), low, high)]
            if not (bed[0] <= at[0] <= bed[1] and bed[2] <= at[1] <= bed[3]):
                continue
            put(thing(name, [at[0], y, at[1]], turn))
            return name


# ---- Walls of stone ----

STONES = ["stone-a", "stone-b", "stone-c", "stone-d", "stone-a", "stone-b"]


def stones(a, b, low, high, toward, tall=(0.085, 0.150), long=(0.20, 0.52)):
    """A dry wall from `a` to `b`, from above: courses of stones that stand out of it
    more or less, with dark joints between them."""
    way = unit([b[0] - a[0], 0, b[1] - a[1]])
    far = math.hypot(b[0] - a[0], b[1] - a[1])
    at = lambda t, y, out: [a[0] + way[0] * t + toward[0] * out, y, a[1] + way[2] * t + toward[1] * out]
    # It goes on behind what is under it.
    put(sheet("gap", at(0, low - 0.04, -0.012), at(far, low - 0.04, -0.012), at(0, high, -0.012), [toward[0], 0, toward[1]]))
    heights = []
    while sum(heights) < high - low - 0.04:
        heights.append(dice.uniform(*tall))
    k = (high - low) / sum(heights)
    y = low
    for h in heights:
        h *= k
        x, first = 0.0, True
        while x < far - 1e-6:
            w = dice.uniform(*long) * (0.5 if first and dice.random() < 0.5 else 1)
            first = False
            if far - x - w < long[0] * 0.8:
                w = far - x
            out, g, e = dice.uniform(0.002, 0.030), 0.004, dice.uniform(0.008, 0.016)
            j = lambda: dice.uniform(-0.004, 0.004)
            xs = [x + g, x + g + e, x + w - g - e, x + w - g]
            ys = [y + g, y + g + e, y + h - g - e, y + h - g]
            rows = []
            for m, yy in enumerate(ys):
                rows.append([at(xx + (j() if 0 < n < 3 else 0), yy + (j() if 0 < m < 3 else 0), (out + j() if 0 < m < 3 and 0 < n < 3 else -0.012)) for n, xx in enumerate(xs)])
            put(cloth(dice.choice(STONES), rows, [toward[0], 0, toward[1]]))
            x += w
        y += h


def capped(a, b, round=0.012, piece=1.9, joint=0.005, ends=True):
    """Stones laid end to end along the longer way of a box, as `coping`."""
    a, b = [min(x, y) for x, y in zip(a, b)], [max(x, y) for x, y in zip(a, b)]
    k = 0 if b[0] - a[0] > b[2] - a[2] else 2
    n = max(1, int((b[k] - a[k]) / piece + 0.5))
    # Its underside, where it hangs over, and what is seen between two of them.
    under = floor("coping", a[0], a[2], b[0], b[2], a[1])
    under["corners"][1:] = under["corners"][:0:-1]
    put(under)
    if n > 1:
        y = b[1] - round
        put(cloth("gap", [[[x, y, z] for x in (a[0] + 0.004, b[0] - 0.004)] for z in (a[2] + 0.004, b[2] - 0.004)], UP, both=True))
    for i in range(n):
        p, q = list(a), list(b)
        p[k], q[k] = mix(a[k], b[k], i / n) + joint / 2, mix(a[k], b[k], (i + 1) / n) - joint / 2
        # Round over its top edges, and open where it lies on the wall.
        m = 2 - k
        (l, h), (y0, y1) = (p[m], q[m]), (p[1], q[1])
        line = [(l, y0), (l, y1 - round)] + [(l + round * (1 - math.cos(t)), y1 - round * (1 - math.sin(t))) for t in (0.5, 1.05, 1.57)]
        line += [(l + h - x, y) for x, y in line[::-1]]
        at = lambda along, x, y: [along, y, x] if k == 0 else [x, y, along]
        put(cloth("coping", [[at(v, x, y) for x, y in line] for v in (p[k], q[k])], [0, 1, 0]))
        for v, way, last in ((p[k], -1, i == 0), (q[k], 1, i == n - 1)):
            if ends and last:
                half = len(line) // 2
                put(cloth("coping", [[at(v, x, y) for x, y in line[:half]], [at(v, x, y) for x, y in line[half:][::-1]]], [way if k == 0 else 0, 0, way if k == 2 else 0]))


# ---- The pool ----

POOL = dict(area=[[-7.5, -15], [7.5, 5]], shore=2, slope=0.125, deep=1.9, high=0.36, every=4, sets=48)
put(
    floor("basin", -7.5, -15, 7.5, -13.2, -1.9),
    sheet("basin", [-7.5, -1.9, -13.2], [7.5, -1.9, -13.2], [-7.5, -0.375, -1], [0, 1, 0]),
    sheet("beach", [-7.5, -0.375, -1], [7.5, -0.375, -1], [-7.5, 0.375, 5], [0, 1, 0]),
)
for s in (-1, 1):
    put(
        sheet("basin-wall", [s * 7.5, -1.9, -15], [s * 7.5, -1.9, 5], [s * 7.5, 0.33, -15], [-s, 0, 0]),
        # Stone that hangs a little over the water.
        thing("sunk", [s * 7.5, -0.72, -13.6], times=6, step=[0, 0, 2.1]),
    )
    # One long piece, with its joints drawn on it.
    capped([s * 7.44, 0.325, -14.985], [s * 8.0, DECK + 0.012, 5], 0.018, 100)
    # None is where one steps out of the water onto it.
    for k in range(-10, 3):
        z = 1.18 + 1.5 * k
        put(floor("gap", s * 7.458, z - 0.003, s * 7.982, z + 0.003, DECK + 0.0145))
# The wall the waves come from, with the screen over it.
TOP = 0.90
put(
    sheet("ledge-sunk", [-7.5, -1.9, -15], [7.5, -1.9, -15], [-7.5, 0.30, -15], [0, 0, 1]),
    box("strip", [-7.4, TOP - 0.035, -14.99], [7.4, TOP - 0.015, -14.965]),
)
stones([-9.6, -15], [9.6, -15], 0.30, TOP - 0.04, [0, 1])
capped([-9.7, TOP, -16.0], [9.7, TOP + 0.07, -14.95], 0.015, 1.3)
for s in (-1, 1):
    stones([s * 9.6, -15], [s * 9.6, -16.0], 0.30, TOP, [s, 0])
for x in (-4.9, 0, 4.9):
    put(box("vent", [x - 2.0, -1.55, -15], [x + 2.0, -0.75, -14.985]))
    for k in range(9):
        put(box("steel", [x - 2.0, -1.50 + 0.085 * k, -14.985], [x + 2.0, -1.475 + 0.085 * k, -14.95]))
SCREEN = dict(center=[0, 5, -15.35], half=[7.1, 3.994], angles=[0, 0, 0])
put(
    box("black", [-7.22, 0.89, -15.62], [7.22, 9.11, -15.37]),
    box("bronze", [-7.34, 0.95, -15.66], [-7.22, 9.23, -15.33], 0.01),
    box("bronze", [7.22, 0.95, -15.66], [7.34, 9.23, -15.33], 0.01),
    box("bronze", [-7.22, 9.11, -15.66], [7.22, 9.23, -15.33], 0.01),
)
for x in (-5, 5):
    put(box("bronze", [x - 0.12, 0, -15.95], [x + 0.12, 8.6, -15.68]))
for s in (-1, 1):
    # Speakers hang beside it, each turned down a little more than the one above.
    x = s * 7.86
    put(box("bronze", [x - 0.03, 0.9, -15.80], [x + 0.03, 8.9, -15.70]), box("bronze", [x - 0.03, 8.50, -15.74], [x + 0.03, 8.56, -15.30]))
    for k in range(8):
        y, z = 8.22 - 0.285 * k, -15.40 - 0.012 * k * k * 0.5
        put(block("black", [x, y, z], [0.72, 0.262, 0.34], 0.012, -0.05 * k * 0.6), block("bronze", [x, y, z + 0.172], [0.64, 0.200, 0.008], 0, -0.03 * k))
        put(block("steel", [x - 0.355, y - 0.14, z], [0.02, 0.05, 0.10]), block("steel", [x + 0.355, y - 0.14, z], [0.02, 0.05, 0.10]))

# ---- The deck and the terrace ----

EDGE = 5.0
for s in (-1, 1):
    put(floor("paver", s * 7.96, -16.0, s * SIDE, EDGE, DECK))
put(
    floor("paver", -SIDE, EDGE, SIDE, 8.55, DECK),
    floor("paver", -SIDE, 8.55, SIDE, 9.0, STEP),
    floor("paver", -SIDE, 9.0, SIDE, BACK + 0.03, HIGH),
)
for z, low in [(8.55, DECK), (9.0, STEP)]:
    put(
        sheet("ledge", [-SIDE, low, z], [SIDE, low, z], [-SIDE, low + 0.12, z], [0, 0, -1]),
        box("strip", [-SIDE + 0.2, low + 0.085, z - 0.018], [SIDE - 0.2, low + 0.105, z]),
    )
    capped([-SIDE, low + 0.105, z - 0.03], [SIDE, low + 0.154, z + 0.33], 0.016, 1.42)


def planter(x0, z0, x1, z1, y, of="ledge", high=0.42):
    """A low wall of stone with earth in it. One cannot walk through."""
    x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    a, b, t = y - 0.02, y + high, 0.20
    # As far as the walls, as one sees under what lies on them.
    put(floor("soil", x0 + 0.015, z0 + 0.015, x1 - 0.015, z1 - 0.015, b - 0.05))
    for p, q, way in (([x0, z0], [x1, z0], [0, -1]), ([x0, z1], [x1, z1], [0, 1]), ([x0, z0], [x0, z1], [-1, 0]), ([x1, z0], [x1, z1], [1, 0])):
        mid = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]
        # Outside, the ground is lower than the terrace.
        x, z = mid[0] + 0.3 * way[0], mid[1] + 0.3 * way[1]
        a = y - 0.02 if abs(x) < SIDE and -16.0 < z < BACK or abs(x) < PAVILION and z < Z1 else 0.10
        # Only what is seen from where one walks is made of stones.
        if abs(mid[0] + 0.3 * way[0]) < SIDE and AHEAD - 0.5 < mid[1] + 0.3 * way[1] < Z1 and not (mid[1] > BACK + 0.2 and way[1] < 0 and abs(mid[0]) < PAVILION):
            stones(p, q, a, b, way)
        else:
            put(sheet(of, [p[0], a, p[1]], [q[0], a, q[1]], [p[0], b, p[1]], [way[0], 0, way[1]]))
    # Their inner sides, down to the earth.
    for p, q, way in (([x0 + t, z0 + t], [x1 - t, z0 + t], [0, 1]), ([x0 + t, z1 - t], [x1 - t, z1 - t], [0, -1]), ([x0 + t, z0 + t], [x0 + t, z1 - t], [1, 0]), ([x1 - t, z0 + t], [x1 - t, z1 - t], [-1, 0])):
        put(sheet("ledge", [p[0], b - 0.08, p[1]], [q[0], b - 0.08, q[1]], [p[0], b + 0.01, p[1]], [way[0], 0, way[1]]))
    capped([x0 - 0.035, b, z0 - 0.035], [x1 + 0.035, b + 0.055, z0 + t], 0.014)
    capped([x0 - 0.035, b, z1 - t], [x1 + 0.035, b + 0.055, z1 + 0.035], 0.014)
    capped([x0 - 0.035, b, z0 + t], [x0 + t, b + 0.055, z1 - t], 0.014)
    capped([x1 - t, b, z0 + t], [x1 + 0.035, b + 0.055, z1 - t], 0.014)
    wall(x0, z0, x1, z1)
    return b - 0.05


FAR = 1e3


def grow(names, x0, z0, x1, z1, y, apart, within=(-FAR, FAR, -FAR, FAR)):
    """Plants all over it, none beside another of its kind if there are enough."""
    wide, deep = x1 - x0, z1 - z0
    n, m = max(1, round(wide / apart)), max(1, round(deep / apart))
    last = None
    for i in range(n):
        for j in range(m):
            x = x0 + (i + 0.5 + dice.uniform(-0.22, 0.22)) * wide / n
            z = z0 + (j + 0.5 + dice.uniform(-0.22, 0.22)) * deep / m
            last = plant([k for k in names if k != last] or names, x, z, y, within, (x0, x1, z0, z1))


def edged(x0, z0, x1, z1, y, apart=0.46):
    """Low grass along the edges of a bed, and here and there within."""
    wide, deep = x1 - x0, z1 - z0
    for k in range(int(2 * (wide + deep) / apart)):
        t = (k + dice.uniform(-0.2, 0.2)) * apart
        inset = dice.uniform(0.0, 0.10)
        if t < wide:
            p = [x0 + t, z0 + inset]
        elif t < wide + deep:
            p = [x1 - inset, z0 + t - wide]
        elif t < 2 * wide + deep:
            p = [x1 - (t - wide - deep), z1 - inset]
        else:
            p = [x0 + inset, z1 - (t - 2 * wide - deep)]
        put(thing(dice.choice(["mat-a", "mat-b"]), [min(max(p[0], x0), x1), y, min(max(p[1], z0), z1)], dice.uniform(0, 6.28)))


def tree(name, x, z, y, turn=None, lit=True):
    put(thing(name, [x, y - 0.05, z], dice.uniform(0, 6.28) if turn is None else turn))
    if lit:
        a = dice.uniform(0, 6.28)
        put(thing("uplight", [x + 0.55 * math.sin(a), y, z + 0.55 * math.cos(a)]))


LOW = ["grass-a", "agave", "fern", "flowering", "bush", "grass-b", "flowering-white"]
LUSH = ["broad-a", "fern", "broad-b", "monstera", "flowering", "bush", "grass-b", "flowering-white"]
# Along both sides. The sea is seen over the left one.
for s, kinds in ((-1, LOW), (1, LUSH)):
    for z0, z1, y in ((AHEAD - 0.33, 9.0, DECK), (9.0, BACK - 0.07, HIGH)):
        high = planter(s * SIDE, z0, s * (SIDE + 1.5), z1, y)
        grow(kinds, *sorted((s * (SIDE + 0.25), s * (SIDE + 1.3)))[:1], z0 + 0.2, max(s * (SIDE + 0.25), s * (SIDE + 1.3)), z1 - 0.2, high, 0.86, (-FAR, -SIDE, -FAR, FAR) if s < 0 else (SIDE, FAR, -FAR, FAR))
        edged(*sorted((s * (SIDE + 0.30), s * (SIDE + 1.2)))[:1], z0 + 0.35, max(s * (SIDE + 0.30), s * (SIDE + 1.2)), z1 - 0.35, high, 0.62)
# Ahead, to both sides of the screen.
for s in (-1, 1):
    high = planter(s * 9.6, AHEAD - 0.4, s * (SIDE + 1.5), AHEAD - 2.6, DECK)
    grow(LOW, *sorted((s * 9.9, s * (SIDE + 1.2)))[:1], AHEAD - 2.4, max(s * 9.9, s * (SIDE + 1.2)), AHEAD - 0.6, high, 0.90, (-FAR, FAR, -FAR, AHEAD - 0.4))
    edged(min(s * 9.95, s * (SIDE + 1.1)), AHEAD - 1.2, max(s * 9.95, s * (SIDE + 1.1)), AHEAD - 0.72, high, 0.6)
    tree("palm-b", s * 11.3, AHEAD - 1.6, high, 0.6 if s < 0 else 2.5)
    tree("palm-c", s * 13.9, AHEAD - 1.3, high)
    tree("palm-a", s * 16.4, AHEAD - 1.7, high)
    wall(s * 7.5, -15.0, s * 9.75, -20)
wall(-9.7, -20, 9.7, -15.0)
# Behind the terrace, beside the pavilion.
for s in (-1, 1):
    high = planter(s * PAVILION, BACK, s * (SIDE + 1.5), BACK + 1.7, HIGH)
    grow(LUSH, *sorted((s * (PAVILION + 0.3), s * (SIDE + 1.2)))[:1], BACK + 0.2, max(s * (PAVILION + 0.3), s * (SIDE + 1.2)), BACK + 1.5, high, 0.95, (-FAR, -PAVILION, BACK, FAR) if s < 0 else (PAVILION, FAR, BACK, FAR))
    tree("palm-a", s * 11.2, BACK + 0.9, high)
    tree("palm-c", s * 15.6, BACK + 0.9, high)
    grow(["banana", "broad-far", "bush-far"], *sorted((s * 10.2, s * 18))[:1], BACK + 2.2, max(s * 10.2, s * 18), BACK + 5.0, 0.2, 1.9, (-FAR, -PAVILION - 0.5, BACK + 0.6, FAR) if s < 0 else (PAVILION + 0.5, FAR, BACK + 0.6, FAR))
# Islands on the deck, with a palm each.
for x, z, name in ((-15.0, -10.9, "palm-a"), (15.0, -10.9, "palm-c"), (-14.6, 0.2, "palm-c"), (14.6, 0.2, "palm-b"), (-14.2, 12.6, "palm-b"), (14.2, 12.6, "palm-a")):
    y = HIGH if z > 9 else DECK
    high = planter(x - 1.15, z - 1.15, x + 1.15, z + 1.15, y)
    tree(name, x, z, high)
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.2
        plant([["agave", "fern", "flowering", "grass-a", "flowering-white", "monstera", "fern"][(k + round(x)) % 7]], x + 0.66 * math.sin(a), z + 0.66 * math.cos(a), high, (x - 1.15, x + 1.15, z - 1.15, z + 1.15), (x - 0.92, x + 0.92, z - 0.92, z + 0.92))
    edged(x - 0.84, z - 0.84, x + 0.84, z + 0.84, high, 0.50)

# ---- Where one sits ----

seats = [
    dict(chair="lounger", row="A", at=[[x, 7.4] for x in (-6, -4, -2, 0, 2, 4, 6)]),
    dict(chair="lounger", row="B", at=[[x, 10.6] for x in (-5, -3, -1, 1, 3, 5)]),
]

tables = []


def table(x, z, y):
    kind = ["small-table", "small-table-b", "small-table-c", "small-table-b"][len(tables) % 4]
    tables.append(kind)
    put(thing(kind, [x, y, z], dice.uniform(-0.5, 0.5)))
    post(x, z, 0.17)


for x in (-5, -1, 3):
    table(x, 7.55, DECK)
for x in (-4, 0, 4):
    table(x, 10.75, HIGH)


def aimed(x, z):
    """Toward the screen from there."""
    return math.atan2(-x, z - SCREEN["center"][2])


for s, row in ((-1, "C"), (1, "D")):
    x, z = s * 13.9, 4.9
    turn = aimed(x, z)
    put(thing("cabana", [x, DECK, z], turn))
    seats.append(dict(chair="sofa", row=row, at=[r([x + a, z + b]) for a, b in (turned(o, 0.35, turn) for o in (-0.43, 0.43))], turn=r(turn)))
    for a in (-1.5, 1.5):
        for b in (-1.26, 1.26):
            dx, dz = turned(a, b, turn)
            post(x + dx, z + dz, 0.18)
    for a in range(-6, 7):
        dx, dz = turned(0.225 * a, 1.31, turn)
        post(x + dx, z + dz, 0.09)
    dx, dz = turned(1.05, 0.35, turn)
    table(x + dx, z + dz, DECK)
for s, row in ((-1, "E"), (1, "F")):
    x, z = s * 12.9, -5.6
    turn = aimed(x, z)
    seats.append(dict(chair="lounger", row=row, at=[r([x + a, z + b]) for a, b in (turned(o, 0, turn) for o in (-0.95, 0.95))], turn=r(turn)))
    dx, dz = turned(0, 0.55, turn)
    put(thing("parasol", [x + dx, DECK, z + dz], turn))
    post(x + dx, z + dz, 0.2)
    dx, dz = turned(0, -0.05, turn)
    table(x + dx, z + dz, DECK)
for x in (-3.0, 3.0):
    z = 18.2
    seats.append(dict(chair="sofa-terra", row="G" if x < 0 else "H", at=[[x - 0.43, z], [x + 0.43, z]]))
# Someone was here before.
for x, z, of in ((-6, 7.4, "aqua"), (4, 7.4, "cream"), (-3, 10.6, "cream"), (5, 10.6, "aqua")):
    y = HIGH if z > 9 else DECK
    put(thing(f"towel-{of}", [x, y + 0.985, z + 0.605]))
put(thing("bag", [2.62, DECK, 7.86], 0.4), *hat([-4.62, DECK + 0.002, 7.86], 0.3), *sandals([0.62, DECK + 0.001, 6.86], 0.35), *sandals([-5.52, HIGH + 0.001, 9.98], -0.5))
put(thing("bag", [-1.60, HIGH, 10.98], 2.0))
for x, turn in ((-7.5, 0.0), (7.5, math.pi)):
    s = -1 if x < 0 else 1
    # Its feet are on the edge, and its steps in the water.
    put(thing("ladder", [x - s * 0.24, DECK + 0.012, -10.4], turn))
    for z in (-10.66, -10.14):
        wall(x - s * 0.18, z - 0.05, x + s * 0.44, z + 0.05)
    wall(x - s * 0.20, -10.66, x - s * 0.09, -10.14)
for s in (-1, 1):
    put(thing("buoy", [s * 9.3, DECK, -13.6], 0.0))
    wall(s * 9.3 - 0.34, -13.80, s * 9.3 + 0.34, -13.52)
put(thing("towels", [15.9, HIGH, 15.55]))
wall(15.18, 15.28, 16.62, 16.0)
for s in (-1, 1):
    for x, z, name, inside, k in ((8.95, 15.25, "urn", "broad-pot", 0.30), (9.85, 15.45, "urn-low", "fern-pot", 0.36), (8.70, 14.62, "urn-small", "agave-pot", 0.21), (16.35, 9.7, "urn", "monstera-pot", 0.30)):
        if name == "urn-low" and s > 0:
            inside = "flowering-pot"
        high = {"urn": 0.62, "urn-low": 0.44, "urn-small": 0.40}[name]
        put(thing(name, [s * x, HIGH, z], 0.4), thing(inside, [s * x, HIGH + 0.90 * high, z], 1.3 * x * s))
        reach = max(max(abs(p[0]), abs(p[2])) for p in corners(things[inside]))
        # Round, as it is.
        far = max(k, min(reach - 0.03, k + 0.24))
        for a, b in ((far, 0.45 * far), (0.78 * far, 0.78 * far), (0.45 * far, far)):
            wall(s * x - a, z - b, s * x + a, z + b)


def strung(a, b, sag, apart=0.62):
    """Bulbs on a wire that hangs between two places."""
    n = 14
    put(pipe("black", [[*[mix(a[i], b[i], k / n) - (4 * sag * k / n * (1 - k / n) if i == 1 else 0) for i in range(3)]] for k in range(n + 1)], 0.006, 4))
    m = max(2, round(math.dist(a, b) / apart))
    for k in range(1, m):
        t = k / m
        put(thing("string-bulb", [mix(a[i], b[i], t) - (4 * sag * t * (1 - t) if i == 1 else 0) for i in range(3)]))


for s in (-1, 1):
    strung([s * 9.6, EAVES + 0.1, 15.4], [s * 14.15, 5.6, 12.6], 0.55)
    strung([s * 14.15, 5.6, 12.6], [s * 17.6, 5.2, 7.0], 0.5)
    strung([s * 17.6, 5.2, 7.0], [s * 14.7, 5.3, 0.2], 0.6)
    put(pipe("timber", [[s * 17.6, 0.6, 7.0], [s * 17.6, 5.3, 7.0]], 0.05, 8))
# The tubes lie by the beach, and are left there again.
PILES = [[-10.35, 6.65, 0.54], [-9.25, 6.65, 0.54], [-10.35, 7.75, 0.54], [-9.25, 7.75, 0.54]]
for (x, z, _), many in zip(PILES, (3, 2, 4, 2)):
    for k in range(many):
        put(thing("tube", [x + 0.03 * math.sin(2.4 * k + x), DECK + 0.135 + 0.262 * k, z + 0.03 * math.cos(2.4 * k + z)]))
for s in (-1, 1):
    for z in (-13.2, -7.9, -2.9, 2.2):
        put(thing("bollard", [s * (SIDE - 0.22), DECK, z]))
        post(s * (SIDE - 0.22), z, 0.05)
    for z in (10.2, 15.2):
        put(thing("bollard", [s * (SIDE - 0.22), HIGH, z]))
        post(s * (SIDE - 0.22), z, 0.05)

# ---- The pavilion ----

put(floor("boards", -PAVILION, BACK, PAVILION, Z1 + 0.4, HIGH + 0.004))
for x in (-W, -4.9, 4.9, W):
    for z in (Z0, Z1):
        put(block("timber", [x, HIGH + 1.5, z], [0.24, 3.0, 0.24], 0.02), block("bowl", [x, HIGH + 0.10, z], [0.38, 0.2, 0.38], 0.015))
        if z < Z1:
            post(x, z, 0.17)
for z in (Z0, Z1):
    put(block("timber", [0, EAVES + 0.02, z], [2 * W + 0.8, 0.26, 0.20]))
for x in (-W, W):
    put(block("timber", [x, EAVES + 0.02, (Z0 + Z1) / 2], [0.20, 0.26, Z1 - Z0]))
for x in (-4.9, 4.9):
    put(block("timber", [x, EAVES + 0.02, (Z0 + Z1) / 2], [0.18, 0.22, Z1 - Z0]))
# Its roof has four sides, which sag a little and lie in thick courses.
mid = (Z0 + Z1) / 2


def eave(t, out):
    """A rectangle at height `t` from the eaves, 0, to the ridge, 1, as four lines."""
    bend = t - 0.12 * math.sin(math.pi * t)
    y = mix(EAVES - 0.10, RIDGE, bend)
    x, z = mix(W + 1.25, 3.6, t) + out, mix((Z1 - Z0) / 2 + 1.25, 0.10, t) + out
    return y, x, z


def side_of(k, t, out, y_by=0.0, n=10):
    y, x, z = eave(t, out)
    a, b = [([-x, -z], [x, -z]), ([x, -z], [x, z]), ([x, z], [-x, z]), ([-x, z], [-x, -z])][k]
    return [[mix(a[0], b[0], i / n), y + y_by, mid + mix(a[1], b[1], i / n)] for i in range(n + 1)]


def end_of(of, at, next_, r_, cols):
    """The sawn end of a pole that goes on from there."""
    out = unit(minus(at, next_))
    u = unit(cross(out, [0, 1, 0]))
    v = cross(out, u)
    ring = [[at[i] + r_ * (u[i] * math.cos(q) + v[i] * math.sin(q)) for i in range(3)] for q in (2 * math.pi * k / cols for k in range(cols + 1))]
    return cloth(of, [[at] * (cols + 1), ring], out)


def fringe(k, t, way, long, out=0.10):
    """The ends of the leaves that a course is made of, none as long as the next."""
    n = 420 if t == 0 else 230 - int(150 * t)
    top = side_of(k, t, out, 0.02, n)
    low = [[p[0] + way[0] * 0.03 + dice.uniform(-0.02, 0.02), p[1] - 0.02 - long * dice.uniform(0.15, 1.0) ** (0.7 if i % 2 else 1.6), p[2] + way[2] * 0.03 + dice.uniform(-0.02, 0.02)] for i, p in enumerate(top)]
    low[0], low[-1] = [top[0][0], low[0][1], top[0][2]], [top[-1][0], low[-1][1], top[-1][2]]
    put(cloth("thatch", [top, low], [way[0], 0, way[2]], both=t == 0))


COURSES = 7
for k, way in enumerate(([0, 0.6, -1], [1, 0.6, 0], [0, 0.6, 1], [-1, 0.6, 0])):
    for c in range(COURSES):
        a, b = c / COURSES, (c + 1) / COURSES
        fringe(k, a, way, 0.13 if c else 0.24)
        if c == 0:
            fringe(k, a, way, 0.16, 0.05)
        put(cloth("thatch", [side_of(k, b, 0.02), side_of(k, (a + b) / 2, 0.06), side_of(k, a, 0.09)], way))
        # The end of each course.
        put(cloth("thatch", [side_of(k, a, 0.09), side_of(k, a, 0.02, -0.10)], [way[0], 0, way[2]]))
    # Boards within, bent as the thatch is, and what closes the eaves from below.
    steps = [1 - q / (2 * COURSES) for q in range(2 * COURSES)]
    put(cloth("boards", [*(side_of(k, t, -0.05, -0.10) for t in steps), side_of(k, 0.0, 0.0, -0.10)], [-way[0], -2, -way[2]]))
    put(cloth("thatch", [side_of(k, 0.0, 0.03, -0.10), side_of(k, 0.0, -0.01, -0.098)], [0, -1, 0]))
# Poles that carry it, round and not quite straight, and laths across them.
for k, many in enumerate((19, 9, 19, 9)):
    for i in range(1, many):
        path = []
        for t in (0.0, 0.33, 0.66, 0.985):
            line = side_of(k, t, -0.07, -0.19, many)
            path.append([line[i][0], line[i][1] + dice.uniform(-0.012, 0.012), line[i][2]])
        thick = dice.uniform(0.042, 0.054)
        put(pipe("timber", path, thick, 7), end_of("timber", path[0], path[1], thick, 7))
    for t in (0.14, 0.28, 0.42, 0.56, 0.70, 0.84):
        put(pipe("rattan", side_of(k, t, -0.05, -0.125, 6), 0.020, 5))
for x in (-1, 1):
    for z in (-1, 1):
        line = [side_of(0, t, -0.06, -0.20, 1)[0] for t in (0.0, 0.33, 0.66, 1.0)]
        path = [[p[0] * -x, p[1], mid + (p[2] - mid) * -z] for p in line]
        put(pipe("timber", path, 0.075, 8), end_of("timber", path[0], path[1], 0.075, 8))
for x in (-W, -4.9, 4.9, W):
    for z, way in ((Z0, 1), (Z1, -1)):
        # Braces, from each post to what lies on it.
        for dx in (-0.62, 0.62):
            if abs(x + dx) < W + 0.1:
                put(pipe("timber", [[x, EAVES - 0.72, z], [x + dx * 0.45, EAVES - 0.36, z], [x + dx, EAVES - 0.08, z]], 0.040, 7))
        put(pipe("timber", [[x, EAVES - 0.72, z], [x, EAVES - 0.36, z + way * 0.28], [x, EAVES - 0.08, z + way * 0.62]], 0.040, 7))
        # Rope round its top.
        for q in range(4):
            y = EAVES - 0.17 - 0.034 * q
            put(pipe("jute", [[x + a * 0.128, y, z + b * 0.128] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 0.018, 5))
for x in (-6.75, 6.75):
    put(thing("fan", [x, HIGH + 3.15, 20.4]))
put(box("thatch", [-3.75, RIDGE - 0.12, mid - 0.26], [3.75, RIDGE + 0.14, mid + 0.26]))
for x in (-4.6, -2.3, 0, 2.3, 4.6):
    put(thing("pendant", [x, HIGH + 2.72, 19.9 if abs(x) != 2.3 else 18.9]))
# The bar, and its shelves against a wall of slats that is lit from behind.
put(
    box("timber", [-3.38, HIGH, 21.54], [3.38, HIGH + 1.02, 22.05]),
    box("teak", [-3.6, HIGH + 1.02, 21.32], [3.6, HIGH + 1.09, 22.2], 0.012),
    box("strip", [-3.4, HIGH + 0.985, 21.47], [3.4, HIGH + 1.01, 21.5]),
    box("timber", [-W, HIGH, Z1 - 0.10], [W, HIGH + 2.9, Z1 + 0.05]),
)
stones([-3.4, 21.5], [3.4, 21.5], HIGH, HIGH + 0.98, [0, -1])
for s in (-1, 1):
    stones([s * 3.4, 21.5], [s * 3.4, 22.05], HIGH, HIGH + 1.0, [s, 0])
put(pipe("bronze", [[-3.4, HIGH + 0.22, 21.30], [3.4, HIGH + 0.22, 21.30]], 0.022, 10))
for k in range(6):
    x = -3.2 + 1.28 * k
    put(pipe("bronze", [[x, HIGH + 0.22, 21.30], [x, HIGH + 0.22, 21.49]], 0.014, 7))
for k in range(5):
    x = -2.6 + 1.3 * k
    put(thing("stool", [x, HIGH, 20.92], math.pi + dice.uniform(-0.25, 0.25)))
    post(x, 20.92, 0.21)
# What stands on the bar, with fruit that is a little flat.
ORB = [[0.040 * math.sin(math.pi * k / 8), 0.037 - 0.037 * math.cos(math.pi * k / 8)] for k in range(9)]
TOP_ = HIGH + 1.09
put(
    *spun(basket(0.17, 0.10, n=40), [-0.9, TOP_, 21.72]),
    *(lathe(of, [-0.9 + dx, TOP_ + dy, 21.72 + dz], ORB, 18) for of, dx, dy, dz in (("fruit", 0.05, 0.05, 0.03), ("lime", -0.05, 0.05, 0.04), ("fruit", -0.03, 0.05, -0.05), ("fruit", 0.06, 0.06, -0.05), ("lime", 0.01, 0.10, 0.0), ("fruit", -0.08, 0.055, -0.01))),
    *coconut([-2.35, TOP_, 21.55], 0.5),
    *tumbler("glass", [-1.42, TOP_, 21.52], 0.037, 0.13),
    *tumbler("glass", [1.18, TOP_, 21.50], 0.037, 0.13, "drink-green"),
    *tumbler("glass", [1.32, TOP_, 21.60], 0.037, 0.13),
    *coconut([2.62, TOP_, 21.55], 2.4),
    *lantern([0.25, TOP_, 21.80], 0.30),
    *lantern([-3.1, TOP_, 21.80], 0.30),
    # A shaker, ice, and the taps.
    lathe("steel", [0.75, TOP_, 21.85], [[0.036, 0], [0.044, 0.14], [0.044, 0.15], [0.026, 0.19], [0.022, 0.22], [0, 0.23]], 14),
    lathe("steel", [1.9, TOP_, 21.85], [[0.075, 0], [0.098, 0.17], [0.104, 0.175], [0.096, 0.175], [0.090, 0.14], [0, 0.14]], 18),
    lathe("bronze", [-1.9, TOP_, 21.90], [[0.07, 0], [0.07, 0.012], [0.026, 0.03], [0.026, 0.30], [0.05, 0.31], [0.05, 0.36], [0, 0.37]], 14),
    thing("urn-small", [3.2, TOP_, 21.82]), thing("agave-pot", [3.2, TOP_ + 0.36, 21.82], 0.3),
)
for k in range(3):
    x = -1.96 + 0.06 * k
    put(pipe("bronze", [[x, TOP_ + 0.32, 21.90], [x, TOP_ + 0.31, 21.80], [x, TOP_ + 0.26, 21.79]], 0.009, 6), lathe("teak", [x, TOP_ + 0.36, 21.86], [[0.008, 0], [0.013, 0.05], [0.010, 0.10], [0, 0.105]], 8))
for k in range(9):
    put(thing("glass-stem", [2.05 + 0.085 * (k % 5), TOP_, 21.95 + 0.085 * (k // 5)]))
wall(-3.6, 21.32, 3.6, 22.2)
for x0, x1 in ((-8.3, -3.6), (3.6, 8.3)):
    n = int((x1 - x0) / 0.16)
    for k in range(n):
        x = x0 + (k + 0.5) * (x1 - x0) / n
        put(box("slats", [x - 0.035, HIGH, Z1 - 0.17], [x + 0.035, HIGH + 2.9, Z1 - 0.10]))
put(box("back-bar", [-3.3, HIGH + 1.0, Z1 - 0.13], [3.3, HIGH + 2.5, Z1 - 0.10]), box("timber", [-3.4, HIGH, Z1 - 0.50], [3.4, HIGH + 0.96, Z1 - 0.10]))
for k, y in enumerate((1.0, 1.5, 2.0, 2.5)):
    put(box("teak", [-3.4, HIGH + y - 0.03, Z1 - 0.42], [3.4, HIGH + y, Z1 - 0.10]))
    if y > 2.4:
        continue
    x, last = -3.22, None
    while x < 3.25:
        if dice.random() < 0.10:
            for q in range(4):
                put(thing("glass-stem", [x + 0.078 * q, HIGH + y, Z1 - 0.27 + 0.05 * (q % 2)]))
            x += 0.40
            continue
        # As in any bar, several of a kind stand together.
        kind = dice.choice([q for q in range(5) if q != last])
        last = kind
        for q in range(dice.randint(1, 3)):
            if x < 3.25:
                put(thing(f"bottle-{kind}", [x, HIGH + y, Z1 - 0.27 + dice.uniform(-0.05, 0.04)], dice.uniform(-0.4, 0.4)))
            x += 0.108 + dice.uniform(0, 0.02)
        x += 0.05
wall(-20, Z1 - 0.2, 20, 60)
wall(-3.4, Z1 - 0.5, 3.4, 60)
for s in (-1, 1):
    # Its open sides have planters between the posts, from where that behind the terrace ends.
    high = planter(s * (PAVILION - 0.25), Z0 + 1.18, s * (PAVILION + 0.45), Z1 - 0.2, HIGH)
    grow(["fern-pot", "monstera-pot", "flowering-pot", "broad-pot", "agave-pot"], min(s * (PAVILION - 0.08), s * (PAVILION + 0.28)), Z0 + 1.38, max(s * (PAVILION - 0.08), s * (PAVILION + 0.28)), Z1 - 0.4, high, 0.52, (-FAR, 0.25 - PAVILION, Z0 + 1.18, FAR) if s < 0 else (PAVILION - 0.25, FAR, Z0 + 1.18, FAR))
    wall(s * (PAVILION - 0.1), BACK + 0.2, s * 30, 60)
    # A low table before each sofa.
    put(
        lathe("teak", [s * 3.0, HIGH, 17.05], [[0.30, 0], [0.34, 0.26], [0.42, 0.28], [0.425, 0.29], [0.42, 0.33], [0, 0.33]], 40),
        lathe("bowl", [s * 3.0 + 0.08, HIGH + 0.33, 17.0], [[0.07, 0], [0.16, 0.07], [0.15, 0.07], [0.10, 0.042], [0, 0.03]], 28),
        lathe("lantern", [s * 3.0 - 0.18, HIGH + 0.33, 17.1], [[0.05, 0], [0.055, 0.13], [0.050, 0.134], [0, 0.128]], 20),
    )
    post(s * 3.0, 17.05, 0.36)
    # Pots by the way in.
    put(lathe("clay", [s * 1.45, HIGH, 16.35], [[0.17, 0], [0.27, 0.30], [0.25, 0.52], [0.28, 0.56], [0.24, 0.56], [0.22, 0.48], [0, 0.48]], 28), thing("agave-pot", [s * 1.45, HIGH + 0.47, 16.35], 0.4 * s))
    post(s * 1.45, 16.35, 0.34)

# ---- What is round it ----


def shore(a):
    """How far off the beach ends. 0 is ahead, and it goes to the right."""
    # The sea is ahead and to the left, and gardens to the right and behind.
    toward = math.cos(a + 0.62)
    return mix(150, 46, ease((toward + 0.55) / 1.25)) + 3.0 * math.sin(3 * a) + 1.6 * math.sin(7 * a + 1)


def edge_of(a, x, ahead, back):
    """How far it is from the middle to the sides of a rectangle."""
    s, c = abs(math.sin(a)), math.cos(a)
    return min(x / max(s, 1e-6), (ahead if c > 0 else back) / max(abs(c), 1e-6))


def green(a):
    # At least a little past the terrace.
    return max(23 + (shore(a) - 46) * 0.86 + 0.5 * math.sin(9 * a), min(27.5, edge_of(a, 18.5, 17.2, 17.7) + 2.2 + 0.4 * math.sin(9 * a)))


AROUND = 180


def round_line(far, y):
    out = []
    for k in range(AROUND + 1):
        a = 2 * math.pi * (k % AROUND) / AROUND
        d = far(a)
        out.append([d * math.sin(a), y(a) if callable(y) else y, -d * math.cos(a)])
    return out


# From under the terrace on, all the way round it.
within = lambda a: edge_of(a, 17.6, 15.9, 16.6)
LAWN = [(within, 0.2), (lambda a: mix(within(a), green(a), 0.6), 0.2), (green, 0.12)]
SAND = [(green, 0.12), (lambda a: mix(green(a), shore(a), 0.4), -0.9), (lambda a: mix(green(a), shore(a), 0.8), -3.2), (shore, SEA - 0.05), (lambda a: shore(a) + 8, SEA - 1.2)]


def ground(x, z):
    """How high the garden and the beach are there."""
    a, d = math.atan2(x, -z), math.hypot(x, z)
    # As it is drawn: straight from one of its lines to the next.
    k = a / (2 * math.pi) * AROUND
    i, t = math.floor(k), k - math.floor(k)
    p, q = 2 * math.pi * i / AROUND, 2 * math.pi * (i + 1) / AROUND

    def straight(far):
        u, v = far(p), far(q)
        (x0, z0), (x1, z1) = (u * math.sin(p), -u * math.cos(p)), (v * math.sin(q), -v * math.cos(q))
        n = [z1 - z0, x0 - x1]
        return (x0 * n[0] + z0 * n[1]) / (math.sin(a) * n[0] - math.cos(a) * n[1])

    lines = [(straight(far), y) for far, y in LAWN + SAND[1:]]
    for (d0, y0), (d1, y1) in zip(lines, lines[1:]):
        if d < d1:
            return mix(y0, y1, max(0.0, (d - d0) / (d1 - d0)))
    return lines[-1][1]


def planted(name, a, far, sinks=0.04):
    """It grows out of the ground at an angle from ahead and so far off, whatever is there."""
    x, z = far * math.sin(a), -far * math.cos(a)
    put(thing(name, [x, ground(x, z) - sinks, z], dice.uniform(0, 6.28)))


put(
    cloth("lawn", [round_line(far, y) for far, y in LAWN], UP),
    cloth("sand", [round_line(far, y) for far, y in SAND], UP),
    cloth("reef", [round_line(lambda a: shore(a) - 2, SEA), round_line(lambda a: shore(a) + 34 + 8 * math.sin(4 * a), SEA)], UP),
    cloth("lagoon", [round_line(lambda a: shore(a) + 34 + 8 * math.sin(4 * a), SEA), round_line(lambda a: shore(a) + 110 + 20 * math.sin(3 * a + 1), SEA)], UP),
    cloth("ocean", [round_line(lambda a: shore(a) + 110 + 20 * math.sin(3 * a + 1), SEA), round_line(lambda a: 420, SEA), round_line(lambda a: 960, SEA)], UP),
)


def island(turn, far, wide, high, seed, cols=130, rows_=15):
    """Of old volcanoes, green to the top."""
    rng = random.Random(seed)
    rows = []
    s, c = math.sin(turn), math.cos(turn)
    peak, skew = rng.uniform(0.3, 0.7), rng.uniform(1.2, 2.2)
    waves = [(q * rng.uniform(0.8, 1.2), rng.uniform(0, 7), q**-0.85) for q in (1.5, 3, 5, 9, 15, 24, 41)]
    folds = [(q * rng.uniform(0.9, 1.1), rng.uniform(0, 7)) for q in (13, 29, 57)]
    for j in range(rows_):
        down = j / (rows_ - 1)
        row = []
        for k in range(cols + 1):
            t = k / cols
            # One large back, rough on top, that runs out into the sea at both ends.
            back = math.exp(-((abs(t - peak) / 0.27) ** skew)) + 0.16
            ridge = back * (0.80 + 0.34 * sum(h * math.sin(q * 6.28 * t + p) for q, p, h in waves)) * ease(min(t, 1 - t) * 7)
            # Ribs run down from it, sharp on top, with valleys that the rain has cut.
            rib = sum((1 - abs(math.sin(q * 3.14 * t + p + 1.6 * down * math.sin(3 * t + q)))) / (i + 1) for i, (q, p) in enumerate(folds)) / 1.83
            y = SEA - 1 + high * ridge * (1 - down) ** 1.45 * (1 + 0.55 * (rib - 0.5) * min(1, 3 * down)) + (2.5 * rib * (1 - down) if j else 0)
            near = far - 0.62 * wide * down * (0.45 + 0.55 * math.sin(math.pi * t)) * (0.82 + 0.34 * rib)
            x = (t - 0.5) * wide
            row.append([near * s + x * c, y, -near * c + x * s])
        rows.append(row)
    return cloth("island", rows, [-s, 0.5, c])


put(
    island(math.radians(-58), 560, 400, 92, 1),
    island(math.radians(-27), 800, 330, 84, 2),
    island(math.radians(24), 840, 420, 100, 6),
    island(math.radians(-104), 760, 460, 90, 5),
)

# Hills inland, and woods before them, where there is no sea.
put(island(math.radians(152), 640, 760, 120, 9, 110, 12), island(math.radians(200), 700, 620, 96, 12, 100, 12), island(math.radians(108), 720, 520, 88, 15, 90, 12))


def woods(a, b, far, high, seed, n):
    """Tops of trees, each round, one behind another."""
    rng = random.Random(seed)
    waves = [(q, rng.uniform(0, 7), h) for q, h in ((8, 0.20), (19, 0.24), (37, 0.15))]
    rows = [[] for _ in range(6)]
    for k in range(n + 1):
        t = k / n
        turn = mix(a, b, t)
        tall = high * (0.72 + sum(h * abs(math.sin(q * math.pi * t + p)) for q, p, h in waves)) * ease(min(t, 1 - t) * 14)
        for row, (out, up) in zip(rows, ((7.0, 0.80), (3.4, 1.0), (1.0, 0.90), (-0.6, 0.62), (-0.4, 0.30), (0.6, 0.0))):
            d = far + out + rng.uniform(-0.5, 0.5)
            row.append([d * math.sin(turn), -0.3 + tall * up * rng.uniform(0.985, 1.015), -d * math.cos(turn)])
    return cloth("wood", rows, [-math.sin((a + b) / 2), 0, math.cos((a + b) / 2)])


for a, b, far, high, seed in ((112, 232, 74, 8.5, 1), (106, 175, 62, 6.0, 2), (180, 240, 60, 5.6, 3)):
    put(woods(math.radians(a), math.radians(b), far, high, seed, 260))


def crown(seed):
    """The top of a tree in the woods: heaps of leaves, one on another."""
    rng = random.Random(seed)
    out = []
    for k in range(6):
        a, far = 2.4 * k, 0.0 if k == 0 else rng.uniform(0.9, 1.5)
        size = rng.uniform(1.5, 1.9) if k == 0 else rng.uniform(1.0, 1.5)
        y = rng.uniform(3.9, 4.5) if k == 0 else rng.uniform(2.0, 3.5)
        waves = [(rng.uniform(2, 4), rng.uniform(0, 6)) for _ in range(3)]
        rows = []
        for j in range(6):
            up = math.pi * (0.5 - 0.72 * j / 5)
            row = []
            for i in range(10):
                q = 2 * math.pi * (i % 9) / 9
                r_ = size * (1 + 0.10 * sum(math.sin(round(w) * q + p + 3 * up) for w, p in waves) / 2 + rng.uniform(-0.09, 0.09) * (0 < i < 9 and j > 0))
                row.append([far * math.sin(a) + r_ * math.cos(up) * math.sin(q), y + 0.85 * r_ * math.sin(up), far * math.cos(a) + r_ * math.cos(up) * math.cos(q)])
            row[-1] = row[0]
            rows.append(row)
        out.append(closed(cloth("wood-b" if k == 0 or rng.random() < 0.4 else rng.choice(["wood", "wood-c"]), rows)))
    # What stands in its shade, down to the ground.
    out.append(closed(cloth("wood-c", [[[r_ * math.sin(2 * math.pi * (i % 9) / 9), y, r_ * math.cos(2 * math.pi * (i % 9) / 9)] for i in range(10)] for y, r_ in ((3.2, 1.2), (1.4, 1.6), (-0.6, 1.2))])))
    return out


for k in range(4):
    things[f"crown-{k}"] = crown(40 + k)
for a0, a1, far, many in ((112, 236, 56, 34), (108, 238, 63, 34)):
    for k in range(many):
        a = math.radians(mix(a0, a1, (k + dice.uniform(0.2, 0.8)) / many))
        planted(f"crown-{dice.randint(0, 3)}", a, far + dice.uniform(-2.0, 2.0), 0.3)
# Undergrowth before them.
for k in range(40):
    planted(dice.choice(["bush-far", "bush-far", "broad-far"]), math.radians(mix(110, 238, (k + dice.uniform(0, 1)) / 40)), dice.uniform(50.5, 53.5))
for k in range(16):
    a, far = math.radians(dice.uniform(112, 232)), dice.uniform(46, 66)
    planted(dice.choice(["palm-far", "palm-far-b"]), a, far, 0.08)
    # Not all of them, or their crowns are one tangle against the sky.
    if k % 3 == 1:
        shapes.pop()
for k in range(26):
    a, far = math.radians(dice.uniform(110, 236)), dice.uniform(38, 60)
    planted(dice.choice(["bush-far", "banana-far", "bush-far"]), a, far)

# Palms on the beach and in the gardens.
for turn, far in ((-20, 27), (-33, 31), (-44, 27.5), (-55, 33), (-68, 28), (-80, 32), (-97, 29), (-112, 33), (-128, 31), (20, 28), (30, 32), (41, 29)):
    a = math.radians(turn)
    planted(dice.choice(["palm-far", "palm-far-b"]), a, far, 0.08)
for turn, far in ((50, 34), (57, 27), (66, 35), (75, 28), (84, 36), (93, 27), (101, 34), (112, 30), (124, 36), (138, 33), (152, 38), (205, 38), (220, 33)):
    a = math.radians(turn)
    planted(dice.choice(["palm-far", "palm-far-b"]), a, far, 0.08)
    if 45 < turn < 105:
        x, z = (far - 0.8) * math.sin(a), -(far - 0.8) * math.cos(a)
        put(thing("uplight", [x, ground(x, z), z]))
for k in range(46):
    a, far = math.radians(dice.uniform(38, 150)), dice.uniform(23, 40)
    if abs(far * math.sin(a)) < 21 and abs(far * math.cos(a)) < 20:
        continue
    size = dice.choice(["bush-far", "banana-far", "bush-far", "broad-far"])
    planted(size, a, far)
for k in range(26):
    a, far = math.radians(dice.uniform(-130, -14)), dice.uniform(20.5, 23.5)
    if far * abs(math.sin(a)) < 19 and far * math.cos(a) < 18:
        continue
    planted(dice.choice(["bush-far", "broad-far", "banana-far"]), a, far)

# ---- The hotel, which bends round the gardens ----

FLOORS, HEIGHT, FROM, TO, BAYS = 5, 3.35, math.radians(36), math.radians(106), 16


def arc(far, y, a=FROM, b=TO, n=2 * BAYS):
    return [[far * math.sin(mix(a, b, k / n)), y, -far * math.cos(mix(a, b, k / n))] for k in range(n + 1)]


center = math.radians(71)
to_us = [-math.sin(center), 0, math.cos(center)]
down_, up_ = [0, -1, 0], [0, 1, 0]
for f in range(FLOORS + 1):
    # Each floor stands farther back than the one below.
    front, low = 47.0 + 1.25 * f, 0.2 + HEIGHT * f
    roof = f == FLOORS
    lip = front - (0.9 if roof else 0.0)
    edge = 0.36 if roof else 0.16
    put(cloth("stucco", [arc(lip, low + edge), arc(lip, low - 0.22)], to_us))
    if not roof:
        put(cloth("stucco", [arc(lip, low + edge), arc(lip + 0.14, low + edge)], up_))
        # A railing: what the hand is on is of wood, and under it run bars.
        put(pipe("hotel-wood", arc(lip + 0.06, low + 1.08), 0.045, 5))
        # Thinner ones would only flicker from as far as one sees them.
        for q in range(3):
            put(pipe("bronze", arc(lip + 0.06, low + 0.36 + 0.24 * q), 0.022, 3))
        for k in range(3 * BAYS + 1):
            if k % 3:
                p = arc(lip + 0.06, 0, mix(FROM, TO, k / (3 * BAYS)), TO, 1)[0]
                put(pipe("bronze", [[p[0], low + 0.12, p[2]], [p[0], low + 1.07, p[2]]], 0.022, 4))
    else:
        # The edge of the roof hangs over, in two steps.
        put(cloth("stucco", [arc(lip - 0.18, low + 0.44), arc(lip - 0.18, low + 0.24)], to_us), cloth("stucco", [arc(lip - 0.18, low + 0.24), arc(lip, low + 0.24)], down_), cloth("stucco", [arc(lip - 0.18, low + 0.44), arc(front + 9, low + 0.44)], up_))
    if f:
        put(cloth("hotel-wood" if roof else "stucco", [arc(lip, low - 0.18), arc(front + 2.4, low - 0.18)], down_))
    if roof:
        put(cloth("stucco", [arc(lip, low + 0.36), arc(front + 9, low + 0.36)], up_))
        continue
    back = front + 2.1
    for k in range(BAYS):
        a, b = mix(FROM, TO, k / BAYS), mix(FROM, TO, (k + 1) / BAYS)
        lit = dice.random() < 0.42
        inner = lambda t: mix(a, b, t)
        rows = lambda t0, t1, far: [arc(far, low + HEIGHT - 0.18, inner(t0), inner(t1), 1), arc(far, low, inner(t0), inner(t1), 1)]
        put(cloth("window" if lit else "panes", rows(0.0, 1.0, back), to_us))
        # Curtains to both sides of it, in folds, and the frames of its doors.
        wide = dice.choice([0.16, 0.24, 0.34, 0.5])
        for t0, t1 in ((0.03, wide), (0.86, 0.97)):
            n = max(6, 2 * round(44 * (t1 - t0) / 2))
            fold = lambda y: [arc(back - 0.05 - (0.10 if q % 2 else 0), y, inner(mix(t0, t1, q / n)), TO, 1)[0] for q in range(n + 1)]
            put(cloth("curtain", [fold(low + HEIGHT - 0.22), fold(low + 0.03)], to_us))
        for t0 in (0.02, 0.26, 0.50, 0.74, 0.96):
            put(cloth("hotel-wood", rows(t0, t0 + 0.018, back - 0.18), to_us))
        for y in (2.45, 0.06):
            put(cloth("hotel-wood", [arc(back - 0.17, low + y + 0.09, a, b, 1), arc(back - 0.17, low + y, a, b, 1)], to_us))
        # Where one sits outside: two chairs and a table, or a bed.
        for t0 in ((0.30, 0.66) if dice.random() < 0.7 else (0.42,)):
            p = arc(front + 1.05, low, inner(t0), TO, 1)[0]
            put(thing("balcony-chair", p, mix(a, b, t0) + dice.uniform(-0.4, 0.4)))
        if dice.random() < 0.8:
            p = arc(front + 0.95, low, inner(0.48), TO, 1)[0]
            put(lathe("bowl", p, [[0.16, 0], [0.03, 0.03], [0.03, 0.44], [0.26, 0.46], [0.26, 0.50], [0, 0.50]], 9))
        # A lamp beside the door, which is on in the evening.
        p = arc(back - 0.10, low + 2.0, inner(0.985), TO, 1)[0]
        put(block("lantern", p, [0.14, 0.34, 0.14]))
        # Some have a screen of slats to one side.
        if dice.random() < 0.35:
            for q in range(7):
                put(cloth("hotel-wood", [arc(lip + 0.22, low + HEIGHT - 0.22, inner(0.05 + 0.034 * q), inner(0.068 + 0.034 * q), 1), arc(lip + 0.22, low + 0.16, inner(0.05 + 0.034 * q), inner(0.068 + 0.034 * q), 1)], to_us))
        # What hangs over the edge of some balconies.
        if dice.random() < 0.5:
            p = arc(lip + 0.30, low + 0.05, inner(0.82), inner(0.83), 1)[0]
            put(thing(dice.choice(["bush-far", "broad-far"]), p, dice.uniform(0, 6)))
    for k in range(BAYS + 1):
        a = mix(FROM, TO, k / BAYS)
        s, c = math.sin(a), math.cos(a)
        p, q = [(front + 0.25) * s, 0, -(front + 0.25) * c], [back * s, 0, -back * c]
        side = [c * 0.11, 0, s * 0.11]
        end = lambda at, w, y: [at[0] + side[0] * w, y, at[2] + side[2] * w]
        top_, foot = low + HEIGHT - 0.18, low
        put(
            cloth("stucco", [[end(p, -1, top_), end(p, 1, top_)], [end(p, -1, foot), end(p, 1, foot)]], [-s, 0, c]),
            cloth("stucco", [[end(p, -1, top_), end(q, -1, top_)], [end(p, -1, foot), end(q, -1, foot)]], [-side[0], 0, -side[2]]),
            cloth("stucco", [[end(p, 1, top_), end(q, 1, top_)], [end(p, 1, foot), end(q, 1, foot)]], side),
        )
# What it stands on, down to where the ground is lowest.
put(cloth("stucco", [arc(46.95, 0.30), arc(46.95, -2.6)], to_us), cloth("stucco", [arc(46.95, 0.30), arc(47.2, 0.30)], up_))
for a, way in ((FROM, -1), (TO, 1)):
    s, c = math.sin(a), math.cos(a)
    rows = [[[far * s, y, -far * c] for far in (front_, 62)] for front_, y in ((54.0, 0.2 + HEIGHT * FLOORS + 0.36), (46.95, -2.6))]
    put(cloth("stucco", rows, [way * c, 0, way * s]))
    # Windows in it, each deep in the wall, with a sill, and what climbs up between them.
    off = lambda far, y, out: [far * s + way * c * out, y, -far * c + way * s * out]
    for f in range(FLOORS):
        y = 0.9 + HEIGHT * f
        for far in (54.4, 57.2, 60.0):
            for of, x0, x1, y0, y1, out in (("hotel-wood", -0.62, 0.62, -0.06, 1.76, 0.02), ("panes", -0.54, -0.03, 0.02, 1.68, 0.04), ("panes", 0.03, 0.54, 0.02, 1.68, 0.04)):
                put(cloth(of, [[off(far + x0, y + y1, out), off(far + x1, y + y1, out)], [off(far + x0, y + y0, out), off(far + x1, y + y0, out)]], [way * c, 0, way * s]))
            put(cloth("stucco", [[off(far - 0.75, y - 0.08, 0), off(far + 0.75, y - 0.08, 0)], [off(far - 0.75, y - 0.08, 0.22), off(far + 0.75, y - 0.08, 0.22)]], up_), cloth("stucco", [[off(far - 0.75, y - 0.08, 0.22), off(far + 0.75, y - 0.08, 0.22)], [off(far - 0.75, y - 0.24, 0.22), off(far + 0.75, y - 0.24, 0.22)]], [way * c, 0, way * s]))

# On its roof, under beams, is where one dines, and at its end stand the stairs.
ROOF = 0.2 + HEIGHT * FLOORS + 0.44
for k in range(23):
    a = mix(FROM + 0.10, TO - 0.42, k / 22)
    p, q = arc(54.6, ROOF + 2.75, a, TO, 1)[0], arc(59.6, ROOF + 2.75, a, TO, 1)[0]
    put(pipe("hotel-wood", [p, q], 0.07, 4))
    if k % 4 == 0 or k == 22:
        put(pipe("hotel-wood", [[p[0], ROOF, p[2]], p], 0.10, 4))
        put(thing(dice.choice(["bush-far", "broad-far"]), arc(54.0, ROOF - 0.1, a, TO, 1)[0], k))
for far in (54.9, 59.3):
    put(pipe("hotel-wood", arc(far, ROOF + 2.62, FROM + 0.09, TO - 0.41, 20), 0.09, 4))
tower = [arc(far, y, TO - 0.30, TO - 0.13, 5) for far, y in ((53.6, ROOF + 4.0), (53.6, 0.2))]
put(cloth("stucco", tower, to_us), cloth("stucco", [arc(53.6, ROOF + 4.0, TO - 0.30, TO - 0.13, 5), arc(60, ROOF + 4.0, TO - 0.30, TO - 0.13, 5)], up_))
for a, way in ((TO - 0.30, -1), (TO - 0.13, 1)):
    s, c = math.sin(a), math.cos(a)
    put(cloth("stucco", [[[far * s, y, -far * c] for far in (53.6, 60)] for y in (ROOF + 4.0, ROOF - 0.5)], [way * c, 0, way * s]))
for k in range(9):
    a = mix(TO - 0.28, TO - 0.15, k / 8)
    put(cloth("hotel-wood", [arc(53.45, ROOF + 3.6, a, a + 0.006, 1), arc(53.45, ROOF + 0.5, a, a + 0.006, 1)], to_us))
# A hedge along its foot, and a path with lamps through the gardens.
for k in range(34):
    a = mix(FROM - 0.02, TO + 0.02, k / 33)
    planted("bush-far", a, 45.2)
LONG = 160


def path_at(k, out):
    """A place on the path, `out` to its far side, a little over the ground."""
    a = mix(FROM - 0.3, TO + 0.5, k / LONG)
    d = 34 + out + 2.2 * math.sin(5 * a)
    x, z = d * math.sin(a), -d * math.cos(a)
    return [x, ground(x, z) + 0.03, z]


put(cloth("sand", [[path_at(k, out) for k in range(LONG + 1)] for out in (0, 0.8, 1.6)], up_))
for k in range(8, LONG, 16):
    x, y, z = path_at(k, 0)
    put(thing("bollard", [x, y - 0.03, z], 0.075 * k))

# ---- The beach, and what is on the water ----

for turn in (-24, -36, -47, -59, -72, -85, -99):
    a = math.radians(turn)
    d = mix(green(a), shore(a), 0.36)
    x, z = d * math.sin(a), -d * math.cos(a)
    put(thing("hut", [x, ground(x, z), z], a))
for k in range(22):
    a = math.radians(dice.choice([dice.uniform(-126, -104), dice.uniform(-14, 6), dice.uniform(12, 26)]))
    d = shore(a) - dice.uniform(-2.5, 3.5)
    put(thing(f"boulder-{dice.randint(0, 3)}", [d * math.sin(a), SEA + dice.uniform(-0.1, 0.35), -d * math.cos(a)], dice.uniform(0, 6)))
# A jetty with houses to both sides of it, to the left of the screen.
A0 = math.radians(-47)
s, c = math.sin(A0), math.cos(A0)
along = lambda d, side=0.0: [d * s + side * c, SEA + 1.15, -d * c + side * s]
end = 128
put(cloth("boards", [[along(shore(A0) - 9, -1.0), along(end, -1.0)], [along(shore(A0) - 9, 1.0), along(end, 1.0)]], up_))
for q in (-1.0, 1.0):
    put(cloth("timber", [[along(shore(A0) - 9, q), along(end, q)], [[p[0], p[1] - 0.25, p[2]] for p in (along(shore(A0) - 9, q), along(end, q))]], [q * c, 0, q * s]))
    for k in range(17):
        p = along(mix(shore(A0) - 5, end, k / 16), q)
        put(pipe("timber", [[p[0], SEA - 0.8, p[2]], [p[0], SEA + (2.0 if k % 2 == 0 else 1.2), p[2]]], 0.09, 5))
        if k % 2 == 0:
            put(block("lantern", [p[0], SEA + 2.1, p[2]], [0.2, 0.22, 0.2]))
for k, d in enumerate((66, 81, 96, 111, 125)):
    for q in (-1, 1):
        if k == 0 and q > 0:
            continue
        p = along(d + 3 * q, q * 10.5)
        put(thing("bungalow", [p[0], SEA + 1.35, p[2]], A0 + (math.pi / 2 if q < 0 else -math.pi / 2) + math.pi))
        put(cloth("boards", [[along(d + 3 * q - 0.6, q * 0.9), along(d + 3 * q + 0.6, q * 0.9)], [along(d + 3 * q - 0.6, q * 6.0), along(d + 3 * q + 0.6, q * 6.0)]], up_))
for turn, far, way in ((-68, 170, 0.6), (21, 210, -1.1), (-14, 330, 2.2)):
    a = math.radians(turn)
    put(thing("catamaran", [far * math.sin(a), SEA - 0.1, -far * math.cos(a)], way))

# ---- All that is said of it ----

sofa_rest = dict(cushion=0.755, back=0.25, lean=0.2, front=0.34, feet=1.16, lying=False, arms=None)
world = dict(
    name="Wave Pool",
    sky=True,
    materials=materials,
    things=things,
    shapes=shapes,
    chairs={
        "lounger": dict(
            thing="lounger", eyes=0.98,
            rest=dict(cushion=0.635, back=0.19, lean=0.4, front=0.283, feet=0.98, lying=False, arms=dict(apart=0.32, wide=0.086, top=0.4, front=0.33)),
            shape=outline("lounger"),
        ),
        "sofa": dict(thing="sofa", eyes=1.16, rest=sofa_rest, shape=outline("sofa")),
        "sofa-terra": dict(thing="sofa-terra", eyes=1.16, rest=sofa_rest, shape=outline("sofa")),
    },
    seats=seats,
    home=3,
    outline=[[-SIDE, -15], [SIDE, -15], [SIDE, BACK], [PAVILION, BACK], [PAVILION, Z1], [-PAVILION, Z1], [-PAVILION, BACK], [-SIDE, BACK]],
    parts=[dict(screen=SCREEN, stage=[[-7.5, -15], [7.5, -15], [7.5, 2], [-7.5, 2]])],
    floors=[
        dict(area=[[-SIDE, -16], [SIDE, 8.55]], height=DECK, tread="Tile"),
        dict(area=[[-SIDE, 8.55], [SIDE, 9.0]], height=STEP, tread="Tile"),
        dict(area=[[-SIDE, 9.0], [SIDE, BACK]], height=HIGH, tread="Tile"),
        dict(area=[[-PAVILION, BACK], [PAVILION, Z1]], height=HIGH),
        dict(area=[[-7.5, -15], [7.5, -13.2]], height=-1.9, tread="Tile"),
        dict(area=[[-7.5, -13.2], [7.5, 5]], height=-1.9, slope=0.125, tread="Tile"),
    ],
    walls=walls,
    pool=POOL,
    items=[dict(name="Tube", take="Take a Tube", leave="Put It Back", thing="tube", piles=PILES, high=1.2, floats=0.67)],
    light=dict(
        # The deck's bottom, as nobody sees what faces down there.
        walls=[[[-90, 0.1, -90], [90, 70, 90]]],
        hearts=[[0, 1.8, 0]],
        kept=[1.0, 1.35, 14, 2.5],
        much=[0.68, 1.15, 6.0],
        lamps=[1.7, 4.0],
        lit=[0.14, 0.75, 1],
        film=[0.8, 2.6, 4.5],
    ),
    sounds=[dict(name="WavePool", size=[60, 60, 60], ears=[30, 1.2, 40], walls=[[0.0, 0.0], [0.5, 0.0], [0.25, 0.1]], times=[0, 0, 0], wet=0.035, open=True, ambience="pool")],
)


def whole(all_):
    """What is round has an edge where it bends sharply, which is a point that is there twice.
    Without, half of what is beside it would face the wrong way. And something closed that
    has four points is taken for a drum, with no side between the second and the third
    (world/bake.rs), so it has one more unless it is one."""
    for q in all_:
        if q["shape"] != "lathe":
            continue
        e = q["edges"]
        out = [e[0]]
        for a, b, c in zip(e, e[1:], e[2:]):
            u, v = unit([b[0] - a[0], b[1] - a[1], 0]), unit([c[0] - b[0], c[1] - b[1], 0])
            out += [b, b] if a != b != c and dot(u, v) < 0.45 else [b]
        out.append(e[-1])
        if len(out) == 4 and out[3][0] == 0 and out[1] != out[2]:
            out.insert(2, mix(out[1], out[2], 0.5))
        q["edges"] = out


whole(shapes)
for name in things:
    whole(things[name])
OUT.write_text(written(world))
print(f"{len(shapes)} shapes, {len(things)} things, {sum(len(s['at']) for s in seats)} seats, {OUT.stat().st_size // 1024} KB")
