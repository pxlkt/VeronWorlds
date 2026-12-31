#!/usr/bin/env python3
"""What stands at Stillwater and in its cabin: Stillwater.py takes it from here.

A thing stands at 0 and faces -z, as everything of kit.py does.
"""
import math
import random

import kit
from kit import *



def cloth_of(layer, tile, tint, sheen=0.25, **more):
    return dict(kind="Dull", layer=layer, tile=tile, tint=tint, sheen=sheen, **more)


def metal(tint, rough):
    return dict(layer="Metal", tint=tint, tile=0.42, metal=1, rough=rough, fine=0.7)


materials = {
    **kit.materials,
    # As the rooms' own materials of these names are: world/finish.rs.
    "linen": cloth_of("Linen", 0.36, [0.68, 0.625, 0.535]),
    "jade": cloth_of("Wool", 0.36, [0.022, 0.125, 0.118], 0.4),
    "throw": cloth_of("Wool", 0.30, [0.030, 0.150, 0.148], 0.4),
    "rug-line": cloth_of("Wool", 0.30, [0.10, 0.125, 0.115], 0.2),
    "rust": cloth_of("Linen", 0.30, [0.43, 0.135, 0.075]),
    "sand": cloth_of("Linen", 0.30, [0.50, 0.40, 0.28]),
    "boucle": cloth_of("Teddy", 0.40, [0.63, 0.585, 0.515], 0.35),
    "flax": cloth_of("Teddy", 0.40, [0.42, 0.375, 0.31], 0.35),
    "plaid": cloth_of("Wool", 0.24, [0.085, 0.165, 0.150], 0.4),
    "crust": plain([0.42, 0.20, 0.075]),
    "daisy": dict(kind="Dull", tint=[0.80, 0.52, 0.06], tile=0.3, fine=0.3, thin=True),
    "piping": cloth_of("Linen", 0.20, [0.36, 0.31, 0.24], 0.1),
    "piping-jade": cloth_of("Wool", 0.20, [0.012, 0.070, 0.066], 0.2),
    "oak": wood([0.170, 0.088, 0.048], tile=1.5),
    "walnut": wood([0.33, 0.175, 0.088], tile=0.9),
    "ash": wood([0.52, 0.34, 0.19], tile=0.7),
    "gold": metal([0.70, 0.45, 0.24], 0.9),
    "iron": metal([0.115, 0.115, 0.12], 1.25),
    "chrome": metal([0.55, 0.55, 0.55], 0.6),
    "marble": dict(layer="Marble", tint=[0.80, 0.785, 0.755], tile=1.9, rough=0.9),
    "stone": dict(layer="Concrete", tint=[0.43, 0.41, 0.375], tile=0.8),
    "glazed": plain([0.62, 0.59, 0.53], False, rough=0.5, fine=0.6),
    "glazed-red": plain([0.43, 0.135, 0.075], False, rough=0.45, fine=0.6),
    "glazed-jade": plain([0.030, 0.145, 0.130], False, rough=0.45, fine=0.6),
    "glazed-dark": plain([0.030, 0.029, 0.030], False, rough=0.5, fine=0.6),
    "wax": plain([0.78, 0.71, 0.58], True),
    "coffee": plain([0.030, 0.014, 0.007], False, rough=0.3),
    "paper": plain([0.66, 0.61, 0.52], fine=0.4),
    "book-jade": plain([0.030, 0.120, 0.108], fine=0.4),
    "book-red": plain([0.36, 0.090, 0.050], fine=0.4),
    "book-ochre": plain([0.50, 0.29, 0.075], fine=0.4),
    "book-ink": plain([0.028, 0.040, 0.070], fine=0.4),
    "book-cream": plain([0.58, 0.52, 0.42], fine=0.4),
    "book-brown": plain([0.155, 0.080, 0.045], fine=0.4),
    "eucalyptus": dict(kind="Dull", tint=[0.155, 0.255, 0.185], tile=0.5, fine=0.25, thin=True),
    "wheat": dict(kind="Dull", tint=[0.56, 0.41, 0.21], tile=0.5, fine=0.25, thin=True),
    # These are seen up close, and in rooms with less light than the resort has.
    "broad": {**kit.materials["broad"], "tint": [0.090, 0.215, 0.055]},
    "lemon": plain([0.78, 0.56, 0.06], False, rough=0.9),
}
BOOKS = ["book-jade", "book-red", "book-ochre", "book-ink", "book-cream", "book-brown"]


def slab(of, size, but=""):
    """A box that can be spun, without the sides `but`: of xyz, in capitals the ones
    to where those are more."""
    out, half = [], [v / 2 for v in size]
    for a, letter in enumerate("xyz"):
        for sign in (-1, 1):
            if (letter.upper() if sign > 0 else letter) in but:
                continue
            b, c = (a + 1) % 3, (a + 2) % 3
            corner = lambda u, v: [half[i] * (sign if i == a else u if i == b else v) for i in range(3)]
            toward = [sign if i == a else 0 for i in range(3)]
            out.append(sheet(of, corner(-1, -1), corner(1, -1), corner(-1, 1), toward))
    return out


def moved(shapes, at):
    """All of these somewhere else, as they are."""
    out = []
    for s in shapes:
        s = dict(s)
        add = lambda p: [a + b for a, b in zip(p, at)]
        if "at" in s:
            s["at"] = add(s["at"])
        for key in ("path", "corners"):
            if key in s:
                s[key] = [add(p) for p in s[key]]
        if "rows" in s:
            s["rows"] = [[add(p) for p in row] for row in s["rows"]]
        out.append(s)
    return out


def recolored(shapes, colors):
    return [{**s, "of": colors.get(s["of"], s["of"])} for s in shapes]


def tufted(of, size, crown, seed, cord, dip=0.0, r_=0.05):
    """A cushion that lies flat, as `cushion` is, whose cloth runs straight across it: a
    top that swells, a band round it, and a cord of another cloth along both edges."""
    rng = random.Random(seed)
    w, h, d = size
    a, b, n = rng.uniform(0, 6), rng.uniform(0, 6), 10

    def place(u, v):
        x, z = u * w / 2, v * d / 2
        qx, qz = max(0, abs(x) - w / 2 + r_), max(0, abs(z) - d / 2 + r_)
        if qx and qz:
            k = max(qx, qz) / math.hypot(qx, qz)
            x -= math.copysign(qx * (1 - k), x)
            z -= math.copysign(qz * (1 - k), z)
        return x, z

    def side(k, m):
        """Finer toward the edges, where it curves most."""
        return math.sin(math.pi / 2 * (2 * k / m - 1))

    top = []
    for j in range(n + 1):
        v, row = side(j, n), []
        for i in range(n + 1):
            u = side(i, n)
            x, z = place(u, v)
            full = max(0.0, (1 - u**4) * (1 - v**4)) ** 0.5
            crease = 0.0035 * full * math.sin(5 * u + 3 * v + a) * math.cos(4 * v - 2 * u + b)
            row.append([x, h / 2 + crown * full - dip * (1 - u * u) * (1 - v * v) + crease, z])
        top.append(row)
    ring = rounded(w, d, r_)
    band = [[[x * k, y, z * k] for x, z in ring] for y, k in ((-h / 2, 1.0), (-h / 6, 1.012), (h / 6, 1.012), (h / 2, 1.0))]
    out = [cloth(of, top, [0, 1, 0]), outward(cloth(of, band))]
    out.append(cloth(of, [[[x, -h / 2, z] for x, z in (place(u, v) for u in (-1, -0.8, 0.8, 1))] for v in (-1, -0.8, 0.8, 1)], [0, -1, 0]))
    out += [pipe(cord, [[x * 1.004, y, z * 1.004] for x, z in ring], 0.0052, 4) for y in (-h / 2 + 0.002, h / 2 - 0.002)]
    return out


# ---- To sit on ----


def deck_lounger(over=0):
    """For whoever lies on the deck: eyes 1 m above it and 0.42 before this. Its back
    leans 0.5 for each meter it is high."""
    slope = math.atan(0.5)
    out = [
        *spun(tufted("linen", [0.89, 0.155, 0.96], 0.026, 1, "piping"), [0, 0.428, -1.26]),
        *spun(tufted("linen", [0.89, 0.155, 0.86], 0.024, 2, "piping", 0.012), [0, 0.428, -0.345]),
    ]
    # The back is sewn in three across, so that it bends where whoever leans on it does.
    for k in range(3):
        y = 0.590 + 0.232 * k
        out += spun(tufted("linen", [0.875, 0.105, 0.252], 0.026, 5 + k, "piping"), [0, y, 0.090 + 0.5 * (y - 0.82)], tilt=-(math.pi / 2 - slope))
    # A pillow for the neck, and one for the back.
    out += spun(pillow("linen", 0.62, 0.21, 0.13, 8), [0, 1.050, 0.088], tilt=slope)
    out += spun(pillow("jade", 0.62, 0.30, 0.17, 9), [0.02, 0.655, -0.120], turn=0.05, tilt=slope * 0.8, roll=0.04)
    for s in (-1, 1):
        x = s * 0.497
        out += [
            block("teak", [x, 0.285, -0.76], [0.050, 0.105, 1.96], 0.012),
            block("teak", [x, 0.140, -1.60], [0.056, 0.280, 0.056], 0.008),
            block("teak", [x, 0.300, 0.10], [0.056, 0.600, 0.056], 0.008),
            block("teak", [x, 0.440, -0.76], [0.044, 0.250, 0.046], 0.008),
            lathe("gold", [x, 0, -1.60], [[0.034, 0], [0.034, 0.030], [0.030, 0.034]], 10),
            lathe("gold", [x, 0, 0.10], [[0.034, 0], [0.034, 0.030], [0.030, 0.034]], 10),
        ]
        arm = [[x, 0.592 + 0.014 * math.sin(math.pi * t), -0.83 + 1.02 * t] for t in (0, 0.05, 0.2, 0.4, 0.6, 0.8, 1.0)]
        out += plank("teak", arm, [0.066, 0.088, 0.094, 0.092, 0.084, 0.072, 0.060], 0.026)
    for z in (-1.71, 0.17):
        out.append(block("teak", [0, 0.285, z], [0.950, 0.090, 0.040], 0.010))
    # What the cushions lie on, and what holds up the back.
    for k in range(11):
        out += sides("teak", [0, 0.330, -1.62 + 0.170 * k], [0.945, 0.022, 0.085], "yYzZ")
    lean = lambda y: 0.195 + 0.5 * (y - 0.79)
    for s in (-1, 1):
        out.append(block("teak", [s * 0.435, 0.770, lean(0.770)], [0.046, 0.900, 0.044], 0.010, 0.5))
    for k in range(8):
        y = 0.430 + 0.096 * k
        out.append(block("teak", [0, y, lean(y)], [0.826, 0.060, 0.020], 0.0, 0.5))
    out.append(block("teak", [0, 1.205, lean(1.205)], [0.930, 0.062, 0.048], 0.014, 0.5))
    if over == 1:
        # A throw across the foot, down to both sides.
        rows, rng = [], random.Random(4)
        a = rng.uniform(0, 6)
        line = [(-0.468, 0.30), (-0.462, 0.42), (-0.440, 0.520), (-0.36, 0.545), (-0.18, 0.554), (0, 0.556), (0.18, 0.554), (0.36, 0.545), (0.440, 0.520), (0.462, 0.42), (0.470, 0.26)]
        for j in range(9):
            t = j / 8
            row = []
            for i, (x, y) in enumerate(line):
                wave = 0.006 * math.sin(9 * t + 0.9 * i + a) + 0.004 * math.sin(21 * t + i)
                low = 1 if y < 0.5 else 0
                row.append([x + low * wave * 2 * (1 if x > 0 else -1) + low * 0.012 * (1 if x > 0 else -1), y + (0 if low else wave), -1.52 + 0.40 * t + 0.03 * math.sin(1.3 * i) + 0.02 * low * math.sin(2 * i)])
            rows.append(row)
        out.append(cloth("throw", rows, [0, 1, 0], True))
        for j in (0, 8):
            out.append(pipe("throw", rows[j], 0.006, 4))
    if over == 2:
        out += folded(["linen", "jade", "linen"], [0.10, 0.528, -1.42], 0.18, (0.40, 0.27), 3, 0.040)
    return out


def sofa_place(k):
    """One place of the sofa, 0.93 wide: eyes 1.21 m above the floor and 0.48 before this.
    Its back is quilted, and drawn by the room."""
    out = [
        block("boucle", [0, 0.275, -0.165], [0.928, 0.135, 1.050], 0.034),
        *spun(tufted("boucle", [0.918, 0.130, 0.830], 0.028, 11 + k, "piping", 0.014), [0, 0.415, -0.275]),
        *spun(tufted("linen", [0.880, 0.150, 0.530], 0.040, 14 + k, "piping"), [0, 0.750, 0.045], tilt=-(math.pi / 2 - 0.13)),
    ]
    return out


def sofa_arm(side):
    """It has a cord along its edges, and stands to the right of one's hand if 1."""
    size = [0.225, 0.545, 1.09]
    out = [block("boucle", [0, 0.472, -0.165], size, 0.045)]
    # The cord goes round its front.
    ring = [[x, y + 0.472, -0.165 - size[2] / 2 + 0.013] for x, y in rounded(size[0] - 0.026, size[1] - 0.026, 0.035)]
    out.append(pipe("piping", ring, 0.0055, 5))
    return out


def blanket(of, wide, over, back, front, seed, thick=0.13):
    """Wool that lies over the arm of a sofa: `wide` along it, and down to both sides."""
    rng = random.Random(seed)
    a, rows = rng.uniform(0, 6), []
    half = thick + 0.010
    line = [(-half - 0.012, over - back), (-half - 0.006, over - back * 0.6), (-half, over - 0.07), (-half * 0.92, over - 0.018), (-half * 0.6, over + 0.007), (0, over + 0.010), (half * 0.6, over + 0.007), (half * 0.92, over - 0.018), (half, over - 0.07), (half + 0.008, over - front * 0.6), (half + 0.016, over - front)]
    for j in range(15):
        t = j / 14 - 0.5
        row = []
        for x, y in line:
            low = min(1.0, max(0.0, (over - 0.04 - y) / 0.2))
            wave = 0.016 * low * math.sin(26 * t + a) + 0.008 * low * math.sin(47 * t + 2 * a)
            row.append([x + math.copysign(1, x) * (wave + 0.012 * low), y + 0.012 * low * math.sin(9 * t), wide * t * (1 + 0.05 * low)])
        rows.append(row)
    out = [cloth(of, rows, [0, 1, 0], True)]
    # Fringes along both hems.
    for i in (0, -1):
        for j in range(29):
            p = mix(rows[j // 2][i], rows[min(14, j // 2 + 1)][i], (j % 2) / 2)
            out.append(pipe(of, [p, [p[0], p[1] - 0.045, p[2] + 0.004 * math.sin(3 * j)]], 0.0035, 3))
    return out


def bar_stool():
    """Its seat is ribbed round its side, 0.71 above the floor."""
    out = [
        lathe("iron", [0, 0, 0], [[0.226, 0], [0.230, 0.006], [0.225, 0.014], [0.16, 0.022], [0.07, 0.034], [0.042, 0.055], [0.034, 0.09]], 36),
        lathe("gold", [0, 0.05, 0], [[0.028, 0], [0.028, 0.500], [0.060, 0.530], [0.200, 0.545], [0.214, 0.553], [0.214, 0.572]], 28),
        lathe("gold", [0, 0.548, 0], [[0.2325, 0.018], [0.2325, 0.034]], 40),
        dict(shape="ring", of="gold", at=[0, 0.32, 0], r=0.158, thick=0.009),
    ]
    for k in range(3):
        a = 2 * math.pi * k / 3
        out.append(pipe("gold", [[0.02 * math.sin(a), 0.32, 0.02 * math.cos(a)], [0.155 * math.sin(a), 0.32, 0.155 * math.cos(a)]], 0.007, 6))
    n, rows = 72, []
    for far, y, rib in ((0.205, 0.566, 0), (0.226, 0.574, 1), (0.232, 0.600, 1), (0.230, 0.640, 1), (0.220, 0.662, 0.6), (0.196, 0.684, 0), (0.12, 0.700, 0), (0, 0.704, 0)):
        rows.append([[(far - rib * 0.007 * abs(math.sin(math.pi * (k % n) / 6)) ** 0.5 * -1 - 0.007 * rib) * math.sin(2 * math.pi * (k % n) / n), y, (far - 0.007 * rib + rib * 0.007 * abs(math.sin(math.pi * (k % n) / 6)) ** 0.5) * math.cos(2 * math.pi * (k % n) / n)] for k in range(n + 1)])
    out.append(closed(cloth("jade", rows)))
    out.append(pipe("piping-jade", [[0.214 * math.sin(2 * math.pi * k / 36), 0.669, 0.214 * math.cos(2 * math.pi * k / 36)] for k in range(37)], 0.005, 5))
    return out


# ---- What grows ----


def fluted(r_, high, of="stone", ribs=28):
    """A round pot with grooves down its side, on a foot."""
    n, rows = ribs * 4, []
    for far, y, deep in ((0.86, 0.035, 0), (0.90, 0.045, 1), (0.98, high * 0.5, 1), (1.0, high - 0.075, 1), (1.0, high - 0.058, 0), (1.02, high - 0.050, 0), (1.02, high - 0.008, 0), (1.0, high, 0), (0.93, high, 0), (0.92, high - 0.06, 0)):
        rows.append([[r_ * (far - deep * 0.030 * (0.5 + 0.5 * math.cos(2 * math.pi * (k % n) / 4))) * f(2 * math.pi * (k % n) / n) if f else y for f in (math.sin, None, math.cos)] for k in range(n + 1)])
    return [closed(cloth(of, rows)), lathe("iron", [0, 0, 0], [[r_ * 0.80, 0], [r_ * 0.80, 0.036]], 32), lathe("soil", [0, high - 0.055, 0], [[r_ * 0.93, 0], [r_ * 0.4, 0.012], [0, 0.016]], 24)]


def potted(pot, high, grows):
    return [*pot, *moved(grows, [0, high - 0.045, 0])]


def fig(seed, high, wide, twigs=5):
    """A small tree with large leaves: a stem or two that branch."""
    rng = random.Random(seed)
    out = []
    for k in range(twigs):
        turn = 2.39996 * k + rng.uniform(-0.3, 0.3)
        top = high * mix(1.0, 0.62, k / max(1, twigs - 1))
        s, c = math.sin(turn), math.cos(turn)
        far = wide * rng.uniform(0.42, 0.62) if k else 0.03
        from_ = [0.012 * s, 0, 0.012 * c]
        stem = [mix(from_, [far * s * t**1.6, top * t, far * c * t**1.6], 1) if t else from_ for t in (0, 0.25, 0.5, 0.75, 1.0)]
        for p, q in zip(stem, (0, 1, -1, 1, 0)):
            p[0] += 0.012 * q * c
            p[2] -= 0.012 * q * s
        out.append(pipe("timber", stem, 0.011 if k else 0.016, 7, False))
        many = 11 if k == 0 else 8
        for j in range(many):
            t = mix(0.36, 1.0, j / (many - 1))
            i = min(3, int(t * 4))
            at = mix(stem[i], stem[i + 1], t * 4 - i)
            a = 2.39996 * j + turn
            out.append(blade("broad" if (j + k) % 4 else "broad-light", a, mix(0.35, 1.15, t) + rng.uniform(-0.15, 0.15), wide * rng.uniform(0.40, 0.56), wide * rng.uniform(0.125, 0.165), rng.uniform(0.8, 1.5), 5, 0.30, rng, [at[0] - 0.045 * math.sin(a), at[1], at[2] - 0.045 * math.cos(a)], (-1.0, -0.5, 0.0, 0.5, 1.0), 0.0, 0.12, twist=rng.uniform(-0.4, 0.4), tip=0.05, foot=0.10))
    return out


def tongues(seed, high, many=17):
    """Stiff leaves that stand up, as a snake plant has."""
    rng = random.Random(seed)
    out = []
    for k in range(many):
        t = k / many
        out.append(blade("broad" if k % 3 else "broad-light", 2.39996 * k, mix(1.52, 1.22, t), high * rng.uniform(0.62, 1.0) * mix(1, 0.75, t), 0.036, rng.uniform(0.0, 0.18), 5, 0.35, rng, [0.09 * math.sqrt(t) * math.sin(2.39996 * k), 0, 0.09 * math.sqrt(t) * math.cos(2.39996 * k)], foot=0.24, tip=0.04, twist=rng.uniform(-1.0, 1.0)))
    return out


def trailing(seed, long, many=11, of="leaf"):
    """It hangs over the edge of what it stands on, to the front more than to the back."""
    rng = random.Random(seed)
    out = []
    for k in range(many):
        a = rng.uniform(-1.9, 1.9) + math.pi
        far, drop = rng.uniform(0.07, 0.12), long * rng.uniform(0.3, 1.0) * (1 if abs(a - math.pi) < 0.9 else 0.25)
        s, c = math.sin(a), math.cos(a)
        path = [[0, 0, 0], [far * 0.6 * s, 0.045, far * 0.6 * c], [far * s, 0.01, far * c], [far * 1.15 * s, -drop * 0.5, far * 1.15 * c], [far * 1.12 * s, -drop, far * 1.12 * c]]
        out.append(pipe("leaf-dark", path, 0.0022, 3, False))
        for j in range(8):
            t = (j + 1) / 8 * 4
            i = min(3, int(t))
            at = mix(path[i], path[i + 1], t - i)
            b = a + (1.2 if j % 2 else -1.2) + rng.uniform(-0.3, 0.3)
            out.append(blade(rng.choice([of, of, "leaf-light"]), b, rng.uniform(-0.3, 0.6), 0.052, 0.018, 0.8, 3, 0.3, rng, [at[0] - 0.05 * math.sin(b), at[1], at[2] - 0.05 * math.cos(b)], foot=0.2, tip=0.05))
    return out


def sprigs(seed, high, many, of="eucalyptus", leaf=0.030):
    """Branches for a vase, with round leaves in pairs."""
    rng = random.Random(seed)
    out = []
    for k in range(many):
        a, lean = 2.39996 * k + rng.uniform(-0.3, 0.3), rng.uniform(0.12, 0.42)
        long = high * rng.uniform(0.72, 1.0)
        s, c = math.sin(a), math.cos(a)
        path = [[long * lean * t**1.5 * s, long * t * (1 - 0.18 * lean * t), long * lean * t**1.5 * c] for t in (0, 0.33, 0.66, 1.0)]
        out.append(pipe("timber", path, 0.0028, 4))
        for j in range(12):
            t = mix(0.8, 3.0, j / 11)
            i = min(2, int(t))
            at = mix(path[i], path[i + 1], t - i)
            b = a + math.pi * (j % 2) + 1.2 * (j // 2)
            size = leaf * mix(1.25, 0.7, j / 11)
            out.append(blade(of, b, 0.45 + rng.uniform(-0.2, 0.3), size * 2.1, size * 0.8, 0.5, 3, 0.2, rng, [at[0] - 0.05 * math.sin(b), at[1], at[2] - 0.05 * math.cos(b)], foot=0.24, tip=0.3))
    return out


def grasses(seed, high, many=13):
    """Dry ones with a plume each."""
    rng = random.Random(seed)
    out = []
    for k in range(many):
        a, lean = 2.39996 * k, rng.uniform(0.05, 0.34)
        long = high * rng.uniform(0.7, 1.0)
        s, c = math.sin(a), math.cos(a)
        at = lambda t: [long * lean * t**1.8 * s, long * t, long * lean * t**1.8 * c]
        out.append(pipe("wheat", [at(0), at(0.4), at(0.72)], 0.0022, 3))
        line = []
        for t, w in ((0.62, 0.002), (0.70, 0.008), (0.80, 0.010), (0.91, 0.007), (1.0, 0.001)):
            p = at(t)
            line.append([[p[0] + w * math.sin(2 * math.pi * (i % 6) / 6), p[1], p[2] + w * math.cos(2 * math.pi * (i % 6) / 6)] for i in range(7)])
        out.append(outward(cloth("wheat", line)))
    return out


# ---- What stands on tables and shelves ----


def volume(of, wide, high, deep, seed=0):
    """A book that stands, its back to -z: covers, pages set in, and a label."""
    out = [
        *moved(slab(of, [wide, high, 0.004], "y"), [0, high / 2, -deep / 2 + 0.002]),
        *moved(slab(of, [0.003, high, deep], "yz"), [-wide / 2 + 0.0015, high / 2, 0]),
        *moved(slab(of, [0.003, high, deep], "yz"), [wide / 2 - 0.0015, high / 2, 0]),
        *moved(slab("paper", [wide - 0.006, high - 0.010, deep - 0.012], "xXyz"), [0, high / 2, 0]),
    ]
    if seed % 3:
        light = "book-ochre" if of in ("book-ink", "book-brown", "book-jade") else "book-ink" if of == "book-cream" else "book-cream"
        y = high * (0.72 if seed % 3 == 1 else 0.30)
        out += moved(slab(light, [wide - 0.002, high * (0.12 if seed % 2 else 0.05), 0.001], "xXyYZ"), [0, y, -deep / 2 - 0.0006])
    return out


def row_of_books(from_, to, seed, tall=(0.19, 0.29), falls=True):
    """Of many sizes, from one x to another; the last one leans on the rest."""
    rng = random.Random(seed)
    out, x, k = [], from_, seed
    while True:
        wide, high, deep = rng.choice([0.018, 0.024, 0.030, 0.036, 0.046]), rng.uniform(*tall), rng.uniform(0.15, 0.20)
        if x + wide > to:
            break
        out += moved(volume(BOOKS[(k * 5 + k // 4) % 6], wide, high, deep, k), [x + wide / 2, 0, -0.10 + deep / 2 + rng.uniform(0, 0.012)])
        x += wide + 0.0015
        k += rng.choice([1, 1, 2, 3])
    if falls:
        lean = 0.24
        out += spun(moved(volume(BOOKS[(k + 2) % 6], 0.026, 0.225, 0.17, 2), [0.013, 0, 0]), [x + 0.226 * math.sin(lean) + 0.004, 0.0005, -0.01], roll=lean)
    return out


def pile(of, at=(0, 0, 0), turn=0.0, size=(0.245, 0.30)):
    """Books that lie on each other, the lowest first."""
    out, y = [], 0.0
    for k, one in enumerate(of):
        thick = (0.034, 0.026, 0.042, 0.022)[(k + len(of)) % 4]
        w, d = size[0] * (1 - 0.07 * k), size[1] * (1 - 0.07 * k)
        lies = [
            *moved(slab(one, [w, 0.0035, d]), [0, 0.00175, 0]),
            *moved(slab(one, [w, 0.0035, d]), [0, thick - 0.00175, 0]),
            *moved(slab(one, [0.0035, thick, d], "yY"), [-w / 2 + 0.00175, thick / 2, 0]),
            *moved(slab("paper", [w - 0.012, thick - 0.007, d - 0.012], "yYx"), [0, thick / 2, 0]),
        ]
        out += spun(lies, [at[0] + 0.006 * math.sin(3 * k), at[1] + y, at[2]], turn + 0.16 * math.sin(2.3 * k + size[0] * 40))
        y += thick + 0.0004
    return out, y


def open_book(at, turn):
    """Two halves that arch from the middle."""
    rows = []
    for z in (-0.115, 0.115):
        rows.append([[x, y, z] for x, y in ((-0.165, 0.008), (-0.12, 0.020), (-0.06, 0.028), (-0.015, 0.022), (0, 0.010), (0.015, 0.022), (0.06, 0.027), (0.12, 0.018), (0.165, 0.007))])
    out = [cloth("paper", rows, [0, 1, 0])]
    for z, way in ((-0.115, -1), (0.115, 1)):
        row = rows[0 if way < 0 else 1]
        out.append(cloth("paper", [row, [[p[0], 0.003, z] for p in row]], [0, 0, way]))
    out += moved(slab("book-jade", [0.345, 0.004, 0.242], "y"), [0, 0.002, 0])
    return spun(out, at, turn)


def cup(at=(0, 0, 0), of="glazed-red", turn=0.0, saucer=True):
    """With coffee in it."""
    x, y, z = at
    out, up = [], 0.0
    if saucer:
        out.append(lathe(of, [x, y, z], [[0.040, 0], [0.050, 0.003], [0.078, 0.014], [0.079, 0.017], [0.074, 0.017], [0.046, 0.008], [0, 0.007]], 28))
        up = 0.008
    out += [
        lathe(of, [x, y + up, z], [[0.026, 0], [0.030, 0.002], [0.041, 0.020], [0.046, 0.044], [0.047, 0.066], [0.045, 0.067], [0.043, 0.056]], 28),
        lathe("coffee", [x, y + up + 0.055, z], [[0.0438, 0], [0, 0.0004]], 24),
    ]
    handle = [[0.043, 0.054, 0], [0.066, 0.056, 0], [0.071, 0.038, 0], [0.060, 0.020, 0], [0.041, 0.018, 0]]
    out += spun([pipe(of, handle, 0.0046, 7, False)], [x, y + up, z], turn)
    return out


def candle(at, r_=0.036, high=0.085, lit=True):
    """In a glass, with a wick."""
    x, y, z = at
    out = [
        lathe("glazed-dark", [x, y, z], [[r_ * 0.92, 0], [r_, 0.006], [r_, high], [r_ * 0.92, high], [r_ * 0.92, high * 0.74]], 24),
        lathe("wax", [x, y + high * 0.72, z], [[r_ * 0.93, 0], [r_ * 0.5, -0.002], [0, -0.003]], 20),
    ]
    if lit:
        out.append(lathe("lantern", [x, y + high * 0.74, z], [[0.0015, 0], [0.0055, 0.009], [0.0035, 0.020], [0, 0.030]], 8))
    return out


def tray(r_, of="walnut"):
    return [lathe(of, [0, 0, 0], [[r_ - 0.012, 0], [r_, 0.004], [r_ + 0.004, 0.026], [r_ - 0.001, 0.029], [r_ - 0.006, 0.026], [r_ - 0.010, 0.010], [0, 0.009]], 40)] + [
        pipe("gold", [[s * (r_ + 0.002), 0.020, -0.045], [s * (r_ + 0.022), 0.034, -0.035], [s * (r_ + 0.022), 0.034, 0.035], [s * (r_ + 0.002), 0.020, 0.045]], 0.0045, 6, False) for s in (-1, 1)
    ]


def dish(of, r_, high, cols=32):
    """A bowl, inside and out."""
    return lathe(of, [0, 0, 0], [[r_ * 0.40, 0], [r_ * 0.43, high * 0.08], [r_ * 0.70, high * 0.32], [r_ * 0.93, high * 0.75], [r_, high], [r_ * 0.965, high], [r_ * 0.88, high * 0.74], [r_ * 0.62, high * 0.33], [0, high * 0.16]], cols)


def round_fruit(of, at, r_, stem=True):
    x, y, z = at
    out = [lathe(of, [x, y - r_ * 0.94, z], [[0, 0], [r_ * 0.55, r_ * 0.12], [r_ * 0.90, r_ * 0.50], [r_, r_ * 0.98], [r_ * 0.86, r_ * 1.48], [r_ * 0.48, r_ * 1.84], [r_ * 0.12, r_ * 1.86], [0, r_ * 1.76]], 14)]
    if stem:
        out.append(pipe("timber", [[x, y + r_ * 0.76, z], [x + 0.004, y + r_ * 1.15, z]], 0.0018, 4))
    return out


def framed(w, h, color, at=(0, 0, 0), turn=0.0, tilt=0.12):
    """A picture on a shelf, that leans on what is behind it."""
    out = [*moved(slab("gold", [w, h, 0.014], "Z"), [0, h / 2, 0])]
    out += moved(slab("paper", [w - 0.022, h - 0.022, 0.001], "xXyYZ"), [0, h / 2, -0.0076])
    # A sun over hills, as on the walls.
    p = lambda x, y: [x * (w - 0.075), 0.036 + y * (h - 0.072), -0.010]
    out.append(cloth(color, [[p(-0.5, 0), p(-0.25, 0), p(0, 0), p(0.25, 0), p(0.5, 0)], [p(-0.5, 0.36), p(-0.25, 0.50), p(0, 0.42), p(0.25, 0.30), p(0.5, 0.40)]], [0, 0, -1]))
    disc = [p(0.17 + 0.15 * h / w * math.sin(2 * math.pi * k / 14), 0.72 + 0.15 * math.cos(2 * math.pi * k / 14)) for k in range(15)]
    out.append(cloth("book-red", [disc, [p(0.17, 0.72)] * 15], [0, 0, -1]))
    return spun(out, at, turn, tilt=tilt)


def lidded(of, w, h, d):
    """A box with its lid."""
    return [block(of, [0, h * 0.36, 0], [w, h * 0.72, d], 0.006), block(of, [0, h * 0.875, 0], [w + 0.008, h * 0.25, d + 0.008], 0.006), lathe("gold", [0, h, 0], [[0.010, 0], [0.011, 0.008], [0, 0.013]], 10)]


def knot(of, r_, thick):
    """A sculpture: a cord that goes through itself, on a foot."""
    path = []
    for k in range(61):
        t = 2 * math.pi * k / 60
        path.append([r_ * (math.sin(t) + 2 * math.sin(2 * t)) / 3, r_ * 1.12 + thick + r_ * (math.cos(t) - 2 * math.cos(2 * t)) / 3, r_ * 0.55 * -math.sin(3 * t) / 1.6])
    return [pipe(of, path, thick, 8), block("marble", [0, 0.009, 0], [r_ * 1.3, 0.018, r_ * 0.9], 0.003)]


def globe():
    out = [lathe("glazed-jade", [0, 0.085, 0], [[0.098 * math.sin(math.pi * k / 12), 0.098 - 0.098 * math.cos(math.pi * k / 12)] for k in range(13)], 28)]
    arc = [[0.112 * math.sin(a), 0.183 - 0.112 * math.cos(a), 0] for a in (math.pi * k / 14 for k in range(15))]
    out += [pipe("gold", arc, 0.0045, 6), lathe("gold", [0, 0, 0], [[0.070, 0], [0.072, 0.006], [0.030, 0.014], [0.012, 0.030], [0.012, 0.072]], 24)]
    return out


def jug(of, r_, high):
    """A bottle for flowers, thrown thin."""
    e = [(0.62, 0), (0.70, 0.02), (0.98, 0.24), (1.0, 0.38), (0.80, 0.56), (0.42, 0.70), (0.30, 0.80), (0.29, 0.93), (0.38, 1.0), (0.33, 1.0), (0.24, 0.92)]
    return [lathe(of, [0, 0, 0], [[a * r_, b * high] for a, b in e], 28)]


def shelf(k):
    """What stands on one of the ten shelves of the library: 0.94 wide, 0.34 deep and 0.40
    high, about its middle. Most of it stands to the front, where it is seen."""
    if k == 0:
        books, high = pile(["book-ink", "book-cream", "book-red"], [0.23, 0, -0.02], 0.12)
        return [*row_of_books(-0.42, 0.02, 1), *books, *moved([dish("gold", 0.062, 0.045)], [0.23, high, -0.02])]
    if k == 1:
        return [*moved(globe(), [-0.24, 0, -0.03]), *framed(0.22, 0.28, "book-jade", [0.05, 0.002, 0.07], -0.1), *moved(lidded("walnut", 0.20, 0.085, 0.14), [0.29, 0, -0.04])]
    if k == 2:
        return [*moved(jug("glazed-red", 0.080, 0.27), [-0.33, 0, -0.03]), *row_of_books(-0.14, 0.32, 8)]
    if k == 3:
        books, high = pile(["book-jade", "book-ochre", "book-cream", "book-brown"], [-0.26, 0, -0.02], -0.1)
        return [*books, *moved(knot("gold", 0.055, 0.010), [-0.26, high, -0.02]), *row_of_books(0.02, 0.43, 15, falls=False)]
    if k == 4:
        return [*row_of_books(-0.43, -0.10, 21), *moved(potted(fluted(0.075, 0.115, "glazed", 14), 0.115, trailing(31, 0.42)), [0.25, 0, -0.08])]
    if k == 5:
        return [*moved(potted(fluted(0.080, 0.125, "glazed-dark", 14), 0.125, trailing(32, 0.36, 13, "leaf-light")), [-0.27, 0, -0.08]), *row_of_books(-0.06, 0.36, 26)]
    if k == 6:
        return [*framed(0.30, 0.24, "book-ink", [-0.23, 0.002, 0.07], 0.08), *moved(jug("glazed", 0.070, 0.20), [0.09, 0, -0.03]), *moved(jug("glazed-dark", 0.050, 0.29), [0.22, 0, 0.0]), *moved(jug("glazed-jade", 0.056, 0.15), [0.345, 0, -0.05])]
    if k == 7:
        books, high = pile(["book-red", "book-cream"], [0.28, 0, -0.02], 0.2)
        return [*row_of_books(-0.43, 0.06, 33), *books, *candle([0.28, high, -0.02], 0.036, 0.08, False)]
    if k == 8:
        return [*row_of_books(-0.43, 0.40, 40, falls=False)]
    return [*moved(basket(0.150, 0.20), [-0.25, 0, -0.01]), rolled("throw", 0.24, 0.055, [-0.27, 0.21, -0.02], 0.4), rolled("linen", 0.22, 0.050, [-0.20, 0.22, 0.02], 1.0), *row_of_books(0.03, 0.36, 47)]


def coffee_table():
    """What is on the larger one: a tray with a candle and a small vase, and books. The
    remote lies to one side of it."""
    books, high = pile(["book-jade", "book-cream", "book-red"], [0.20, 0, 0.10], 0.35, (0.25, 0.31))
    out = [*books]
    out += moved(tray(0.150), [-0.21, 0, 0.08])
    out += candle([-0.27, 0.010, 0.02], 0.038, 0.088)
    out += moved(jug("glazed", 0.048, 0.13) + moved(sprigs(5, 0.25, 7, leaf=0.024), [0, 0.09, 0]), [-0.16, 0.010, 0.12])
    # Glasses for reading, folded, on the books.
    for s in (-1, 1):
        ring = [[0.030 * s + 0.021 * math.cos(2 * math.pi * k / 16), 0.018 + 0.016 * math.sin(2 * math.pi * k / 16), 0] for k in range(17)]
        out += spun([pipe("glazed-dark", ring, 0.0020, 5), pipe("glazed-dark", [[0.050 * s, 0.022, 0], [0.050 * s, 0.020, 0.012], [-0.030 * s, 0.003 + 0.004 * (s > 0), 0.018]], 0.0018, 4)], [0.20, high, 0.08], 0.5)
    out.append(spun(pipe("glazed-dark", [[-0.010, 0.020, 0], [0, 0.024, 0], [0.010, 0.020, 0]], 0.002, 4), [0.20, high, 0.08], 0.5))
    return out


def side_table():
    """A cup, and what goes with it."""
    out = cup([0.03, 0, -0.03], turn=2.4)
    out += spun([pipe("chrome", [[-0.05, 0.004, 0], [0.02, 0.003, 0], [0.045, 0.006, 0]], 0.0022, 5), closed(cloth("chrome", [[[0.045 + 0.016 * a * k, 0.005 + 0.003 * abs(a) * k, 0.010 * b * k] for a, b in ((1, 0), (0.7, 0.7), (0, 1), (-0.7, 0.7), (-1, 0), (-0.7, -0.7), (0, -1), (0.7, -0.7), (1, 0))] for k in (0.0, 1.0)]))], [0.045, 0.012, 0.035], 0.6)
    out += moved([dish("glazed", 0.058, 0.036, 24)], [-0.13, 0, 0.09])
    for k in range(5):
        a = 1.3 * k
        out.append(lathe("wax" if k % 2 else "walnut", [-0.13 + 0.024 * math.sin(a), 0.012 + 0.006 * (k % 3), 0.09 + 0.024 * math.cos(a)], [[0, 0], [0.013, 0.006], [0.013, 0.012], [0, 0.018]], 10))
    return out


def kettle():
    """It stands on a hob."""
    out = [
        lathe("glazed", [0, 0, 0], [[0.076, 0], [0.086, 0.006], [0.092, 0.040], [0.084, 0.092], [0.060, 0.128], [0.052, 0.132], [0.050, 0.136], [0.030, 0.146], [0, 0.149]], 32),
        lathe("walnut", [0, 0.148, 0], [[0.006, 0], [0.007, 0.006], [0.013, 0.014], [0.011, 0.024], [0, 0.027]], 14),
        pipe("glazed", [[0.080, 0.060, 0], [0.110, 0.075, 0], [0.126, 0.108, 0], [0.146, 0.128, 0]], 0.0105, 10, False),
        pipe("gold", [[-0.066, 0.118, 0], [-0.075, 0.190, 0], [-0.040, 0.222, 0], [0.040, 0.222, 0], [0.074, 0.190, 0], [0.064, 0.118, 0]], 0.0045, 7, False),
        pipe("walnut", [[-0.036, 0.2225, 0], [0.036, 0.2225, 0]], 0.0095, 10),
    ]
    return out


def pan():
    out = [lathe("iron", [0, 0, 0], [[0.082, 0], [0.086, 0.004], [0.096, 0.070], [0.099, 0.072], [0.094, 0.073], [0.084, 0.010], [0, 0.008]], 32)]
    out += plank("walnut", [[0, 0.060, -0.094], [0, 0.070, -0.14], [0, 0.078, -0.25]], [0.016, 0.024, 0.020], 0.013)
    return out


def boards():
    """Two of them that lean on a wall at +z, and a knife block beside them."""
    out = []
    for k, (of, w, h, x, z) in enumerate((("walnut", 0.24, 0.36, -0.03, 0.0), ("ash", 0.19, 0.28, 0.05, -0.030))):
        n = 24
        ring = []
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            # Straight sides and round corners.
            s, c = math.sin(a), math.cos(a)
            ring.append([w / 2 * math.copysign(abs(s) ** 0.35, s), h / 2 + h / 2 * math.copysign(abs(c) ** 0.35, c)])
        rows = [[[0, h / 2, -0.009]] * (n + 1), [[0.985 * p, h / 2 + 0.985 * (q - h / 2), -0.009] for p, q in ring], [[p, q, -0.006] for p, q in ring], [[p, q, 0.009] for p, q in ring]]
        one = [closed(cloth(of, rows)), pipe("gold", [[0.013 * math.sin(2 * math.pi * i / 12), h - 0.035 + 0.013 * math.cos(2 * math.pi * i / 12), -0.0092] for i in range(13)], 0.0022, 4)]
        out += spun(one, [x, 0.0, z], tilt=0.16)
    return out


def knives():
    out = plank("oak", [[0, 0.0, 0.03], [0, 0.10, 0.045], [0, 0.20, 0.06]], 0.10, 0.10)
    for i in range(3):
        for j in range(2):
            x, z = -0.028 + 0.028 * i, 0.035 + 0.040 * j
            out += plank("glazed-dark", [[x, 0.198, z], [x, 0.24, z + 0.006], [x, 0.285 - 0.02 * j - 0.01 * i, z + 0.013]], 0.013, 0.021)
    return out


def crock():
    """Spoons and a whisk."""
    out = [lathe("glazed-red", [0, 0, 0], [[0.050, 0], [0.056, 0.004], [0.060, 0.06], [0.058, 0.13], [0.061, 0.145], [0.055, 0.146], [0.052, 0.12]], 28), lathe("black", [0, 0.115, 0], [[0.053, 0], [0, 0.001]], 16)]
    for k, of in enumerate(("walnut", "ash", "walnut", "chrome")):
        a = 1.6 * k + 0.3
        s, c = math.sin(a), math.cos(a)
        top = [0.075 * s, 0.285 + 0.015 * (k % 3), 0.075 * c]
        out.append(pipe(of, [[0.02 * s, 0.10, 0.02 * c], top], 0.0048, 6))
        if of == "chrome":
            for j in range(4):
                b = math.pi * j / 4
                out.append(pipe(of, [mix(top, [top[0] + 0.024 * math.cos(b) * q, top[1] + up, top[2] + 0.024 * math.sin(b) * q], 1) for q, up in ((0, 0), (0.9, 0.03), (1, 0.055), (0, 0.085), (-1, 0.055), (-0.9, 0.03), (0, 0))], 0.0013, 3, False))
        else:
            n = 12
            rows = [[[top[0] + w * math.sin(2 * math.pi * i / n) * c, top[1] + y, top[2] - w * math.sin(2 * math.pi * i / n) * s + 0.3 * w * math.cos(2 * math.pi * i / n)] for i in range(n + 1)] for y, w in ((-0.02, 0.004), (0.005, 0.020), (0.035, 0.026), (0.060, 0.018), (0.070, 0.0))]
            out.append(closed(cloth(of, rows)))
    return out


def brewer():
    """For coffee: a body, a tank behind it, and a pot under its spout."""
    out = [
        block("iron", [0, 0.012, 0], [0.20, 0.024, 0.26], 0.008),
        block("iron", [0, 0.155, 0.075], [0.20, 0.27, 0.11], 0.014),
        block("iron", [0, 0.285, -0.015], [0.20, 0.070, 0.23], 0.016),
        block("gold", [0, 0.253, -0.129], [0.17, 0.006, 0.006]),
        lathe("chrome", [0, 0.205, -0.045], [[0.018, 0], [0.034, 0.008], [0.036, 0.045]], 20),
        pipe("walnut", [[0, 0.225, -0.080], [0, 0.222, -0.16]], 0.010, 8),
        lathe("chrome", [0, 0.025, -0.050], [[0.060, 0], [0.060, 0.004], [0, 0.0045]], 24),
        *cup([0, 0.029, -0.050], "glazed", 0.8, False),
    ]
    for k in range(3):
        out.append(lathe("chrome", [-0.05 + 0.05 * k, 0.320, -0.06], [[0.013, 0], [0.013, 0.004], [0.010, 0.006], [0, 0.006]], 14))
    return out


def fruit():
    out = [dish("glazed-dark", 0.150, 0.085, 40)]
    for k, (of, r_) in enumerate((("fruit", 0.040), ("lemon", 0.034), ("book-red", 0.038), ("fruit", 0.039), ("lime", 0.030), ("lemon", 0.033))):
        a, far = 2 * math.pi * k / 5, 0.066 if k < 5 else 0.0
        out += round_fruit(of, [far * math.sin(a), 0.066 if k < 5 else 0.112, far * math.cos(a)], r_, of == "book-red")
    return out


def setting(turn):
    """A place at the island: a mat, a plate, a bowl, a napkin and a glass. It is laid
    for whoever sits at -z."""
    n = 40
    out = [
        closed(cloth("jute", [[[far * f(2 * math.pi * (k % n) / n) if f else y for f in (math.sin, None, math.cos)] for k in range(n + 1)] for far, y in ((0.195, 0), (0.197, 0.003), (0.193, 0.005), (0, 0.005))])),
        lathe("glazed", [0, 0.005, 0], [[0.085, 0], [0.10, 0.004], [0.138, 0.015], [0.140, 0.018], [0.135, 0.018], [0.098, 0.009], [0, 0.008]], 40),
        *moved([dish("glazed-red", 0.078, 0.048)], [0, 0.013, 0]),
    ]
    for x, far in ((-0.212, 0.0), (0.212, 0.0), (0.232, 0.0)):
        end = 0.018 if x > 0.22 else 0.012
        out += [pipe("gold", [[x, 0.003, -0.075], [x, 0.004, 0.035]], 0.0032, 5), block("gold", [x, 0.004, 0.066], [end, 0.004, 0.062])]
    out += moved(slab("throw", [0.085, 0.010, 0.19], "y"), [-0.27, 0.005, 0.0])
    out += moved(tumbler("glass", [0, 0, 0], 0.034, 0.105, "drink"), [0.20, 0, 0.16])
    return out


def beside_bed(k):
    """What is on a nightstand, under its lamp: that hangs at its middle, over z 0."""
    if k == 0:
        books, high = pile(["book-ink", "book-ochre"], [-0.14, 0, -0.10], 0.15, (0.20, 0.26))
        return [*books, *open_book([-0.14, high, -0.10], 0.35), *candle([0.21, 0, -0.18], 0.034, 0.078)]
    out = [*tumbler("glass", [-0.17, 0, -0.17], 0.033, 0.105, "glass")]
    out.append(lathe("glass", [-0.24, 0, -0.02], [[0.050, 0], [0.054, 0.006], [0.054, 0.10], [0.024, 0.155], [0.022, 0.20], [0.030, 0.215], [0.026, 0.215], [0.018, 0.20]], 20))
    out += moved(potted(fluted(0.062, 0.095, "glazed", 14), 0.095, fern(7, 0.15, 11)), [0.20, 0, -0.10])
    return out


def dresser():
    """On the console before the bed: from its middle 1.2 m to either side. -x is the end
    at the door."""
    out = [*moved(jug("glazed-dark", 0.095, 0.36) + moved(grasses(3, 0.62, 15), [0, 0.24, 0]), [0.86, 0, 0.02])]
    out += moved(tray(0.115, "marble"), [0.52, 0, -0.03])
    for k, (of, x, z, r_, high) in enumerate((("amber", 0.48, -0.06, 0.022, 0.085), ("rose", 0.55, -0.05, 0.018, 0.110), ("glass", 0.52, 0.02, 0.026, 0.070))):
        out += [lathe(of, [x, 0.010, z], [[r_ * 0.9, 0], [r_, 0.004], [r_, high * 0.66], [r_ * 0.4, high * 0.76], [r_ * 0.4, high * 0.80]], 14), lathe("gold", [x, 0.010 + high * 0.80, z], [[r_ * 0.6, 0], [r_ * 0.6, high * 0.2], [0, high * 0.2]], 12)]
    books, high = pile(["book-red", "book-cream", "book-jade"], [-0.88, 0, 0.0], 0.1)
    out += [*books, *moved(knot("glazed", 0.050, 0.013), [-0.88, high, 0.0])]
    out += moved(lidded("walnut", 0.22, 0.09, 0.15), [-0.50, 0, 0.0])
    return out


def media():
    """At the ends of the cupboard under the television, 1.86 m from its middle."""
    left = [*moved(jug("glazed-red", 0.090, 0.30) + moved(sprigs(9, 0.50, 9), [0, 0.20, 0]), [0, 0, 0])]
    books, high = pile(["book-cream", "book-ink", "book-red"], [0, 0, 0], 0.1)
    return left, [*books, *moved([dish("glazed-jade", 0.070, 0.050)], [0, high, 0])]


def deck_table(k):
    """What stands beside the lantern: `k` says for whom."""
    if k == 0:
        books, high = pile(["book-red", "book-cream"], [0.02, 0, -0.21], 0.4, (0.17, 0.22))
        return [*books, *tumbler("glass", [0.21, 0, 0.09], 0.034, 0.11), *tumbler("glass", [-0.21, 0, 0.06], 0.034, 0.11, "drink-green")]
    out = [*moved([dish("glazed", 0.075, 0.045)], [0.0, 0, -0.21])]
    for j in range(9):
        a, far = 2.4 * j, 0.040 * math.sqrt(j / 9)
        out.append(lathe("lime" if j % 3 else "book-brown", [far * math.sin(a), 0.016 + 0.014 * (1 - j / 9), -0.21 + far * math.cos(a)], [[0, 0], [0.012, 0.007], [0.012, 0.014], [0, 0.021]], 9))
    out += moved(stemmed(), [0.20, 0, 0.10]) + moved(stemmed(), [-0.20, 0, 0.08])
    out += [lathe("amber", [x, 0.090, z], [[0.012, 0], [0.027, 0.018], [0.0335, 0.043], [0, 0.0435]], 14) for x, z in ((0.20, 0.10), (-0.20, 0.08))]
    return out


def bound(w, d, top):
    """The edge of a rug that is so wide and so deep, sewn round it, with two lines
    woven in."""
    out = [pipe("piping", [[x, top - 0.017, z] for x, z in rounded(w, d, 0.02)], 0.019, 6)]
    for inside, wide in ((0.16, 0.030), (0.24, 0.012)):
        a, b = w / 2 - inside, d / 2 - inside
        out += [floor("rug-line", -a, s * b - wide / 2, a, s * b + wide / 2, top + 0.0015) for s in (-1, 1)]
        out += [floor("rug-line", s * a - wide / 2, -b + wide / 2, s * a + wide / 2, b - wide / 2, top + 0.0015) for s in (-1, 1)]
    return out


# ---- The cabin at Stillwater ----


def settee(many):
    """A sofa or an armchair of wood and wool, 0.78 to a place: eyes 1.14 m above the
    floor and 0.24 before this."""
    w = 0.78 * many
    out = [
        block("ash", [0, 0.205, 0.02], [w + 0.10, 0.075, 0.78], 0.012),
        block("flax", [0, 0.258, 0.0], [w - 0.01, 0.050, 0.72], 0.016),
        block("flax", [0, 0.530, 0.405], [w + 0.02, 0.600, 0.120], 0.045, 0.08),
    ]
    for s in (-1, 1):
        x = s * (w / 2 + 0.085)
        # Frames of wood round the arms, and what is stuffed between.
        out += [
            block("flax", [s * (w / 2 + 0.062), 0.415, 0.02], [0.105, 0.300, 0.74], 0.040),
            block("ash", [x, 0.275, -0.350], [0.052, 0.550, 0.050], 0.012),
            block("ash", [x, 0.275, 0.400], [0.052, 0.550, 0.050], 0.012),
        ]
        arm = [[x - s * 0.012, 0.572 + 0.012 * math.sin(math.pi * t), -0.405 + 0.86 * t] for t in (0, 0.06, 0.2, 0.4, 0.6, 0.8, 1.0)]
        out += plank("ash", arm, [0.084, 0.110, 0.122, 0.118, 0.104, 0.090, 0.074], 0.026)
    for i in range(many):
        x = (i - (many - 1) / 2) * 0.78
        out += spun(tufted("flax", [0.768, 0.125, 0.730], 0.030, 41 + i, "piping", 0.014), [x, 0.345, -0.055])
        out += spun(tufted("flax", [0.750, 0.120, 0.440], 0.042, 44 + i, "piping"), [x, 0.640, 0.285], tilt=-(math.pi / 2 - 0.16))
    if many > 1:
        out += spun(pillow("rust", 0.38, 0.36, 0.14, 21), [-0.70, 0.610, 0.090], turn=0.45, tilt=0.30)
        out += spun(pillow("jade", 0.34, 0.33, 0.13, 22), [0.69, 0.600, 0.085], turn=-0.40, tilt=0.30)
        out += moved(blanket("plaid", 0.46, 0.590, 0.36, 0.22, 6, 0.066), [w / 2 + 0.073, 0, 0.05])
    else:
        out += spun(pillow("plaid", 0.44, 0.26, 0.13, 23), [0.02, 0.545, 0.115], tilt=0.34)
    return out


def loaf(at, turn):
    rows = []
    for t in (0, 0.04, 0.15, 0.32, 0.5, 0.68, 0.85, 0.96, 1.0):
        far = math.sin(math.pi * min(0.999, max(0.001, t))) ** 0.30
        rows.append([[0.115 * (2 * t - 1), max(0.0, 0.026 + 0.036 * far * math.sin(a) * (1.25 if math.sin(a) > 0 else 0.7)), 0.048 * far * math.cos(a)] for a in (2 * math.pi * k / 14 for k in range(15))])
    return spun([closed(cloth("crust", rows))], at, turn)


def wildflowers(seed, high, many=13):
    rng = random.Random(seed)
    out = []
    for k in range(many):
        a, lean, long = 2.39996 * k, rng.uniform(0.10, 0.45), high * rng.uniform(0.6, 1.0)
        s, c = math.sin(a), math.cos(a)
        top = [long * lean * s, long, long * lean * c]
        out.append(pipe("leaf", [[0, 0, 0], [top[0] * 0.35, long * 0.55, top[2] * 0.35], top], 0.0018, 3))
        for j in range(2):
            b = a + 2.2 * j + 0.8
            out.append(blade("leaf", b, 0.7, 0.085, 0.010, 0.8, 3, 0.3, rng, [top[0] * 0.25 - 0.05 * math.sin(b), long * (0.38 + 0.2 * j), top[2] * 0.25 - 0.05 * math.cos(b)], foot=0.2, tip=0.1))
        out += blossom(top, [0.5 * s, 1, 0.5 * c], rng.uniform(0.018, 0.028), ("petal-white", "daisy", "iris")[k % 3])
    return out


def cabin_table():
    """On the low round one before the sofa."""
    books, high = pile(["book-brown", "book-jade"], [-0.10, 0, 0.13], 0.5, (0.17, 0.22))
    return [*open_book([-0.13, 0, -0.13], 0.7), *books, *cup([0.16, 0, -0.14], "glazed-red", 0.9), *moved(tray(0.092, "oak"), [0.17, 0, 0.13]), *candle([0.145, 0.009, 0.12], 0.030, 0.070), *moved([dish("glazed", 0.030, 0.022, 20)], [0.215, 0.009, 0.155])]


def cabin_dining():
    out = [*moved(jug("glazed", 0.058, 0.17) + moved(wildflowers(8, 0.24), [0, 0.13, 0]), [0.03, 0, 0.17])]
    for k, (x, z) in enumerate(((-0.215, -0.13), (0.215, -0.13))):
        out += [lathe("glazed", [x, 0, z], [[0.070, 0], [0.090, 0.004], [0.122, 0.014], [0.124, 0.017], [0.119, 0.017], [0.086, 0.008], [0, 0.007]], 36), *moved([dish("glazed-jade" if k else "glazed-red", 0.068, 0.044, 28)], [x, 0.012, z])]
        out += spun([pipe("chrome", [[0, 0.004, -0.06], [0, 0.003, 0.03], [0, 0.005, 0.07]], 0.0030, 5)], [x + 0.145, 0, z], 0.05)
    n = 24
    board = [[[far * math.sin(2 * math.pi * (k % n) / n), y, far * 0.62 * math.cos(2 * math.pi * (k % n) / n)] for k in range(n + 1)] for far, y in ((0.165, 0), (0.168, 0.006), (0.163, 0.015), (0, 0.015))]
    out += spun([closed(cloth("walnut", board))], [-0.20, 0, 0.14], 0.5) + loaf([-0.20, 0.015, 0.14], 0.35)
    return out + cup([0.27, 0, 0.09], "glazed-jade", 2.2, False)


def cabin_shelf(k):
    """What gathers on one of five shelves, 0.80 wide and 0.34 high."""
    if k == 0:
        return row_of_books(-0.38, 0.38, 61, falls=False)
    if k == 1:
        return [*row_of_books(-0.38, 0.0, 66), *moved(jug("glazed", 0.070, 0.20), [0.27, 0, 0])]
    if k == 2:
        return [*moved(basket(0.105, 0.17), [-0.25, 0, 0]), rolled("plaid", 0.17, 0.045, [-0.25, 0.18, 0], 0.5), *row_of_books(-0.10, 0.37, 72, falls=False)]
    if k == 3:
        books, high = pile(["book-ochre", "book-ink", "book-cream"], [-0.24, 0, 0], 0.1, (0.20, 0.24))
        return [*books, *moved([dish("glazed-jade", 0.055, 0.042, 24)], [-0.24, high, 0]), *row_of_books(-0.06, 0.30, 77)]
    return [*framed(0.20, 0.25, "book-jade", [-0.24, 0.002, 0.06], 0.1), *row_of_books(-0.08, 0.16, 85, (0.17, 0.24), False), *moved(potted(fluted(0.058, 0.090, "glazed-red", 14), 0.090, trailing(35, 0.40)), [0.28, 0, -0.045])]


def preserves(of, x, z, r_=0.036, high=0.105):
    return [lathe(of, [x, 0, z], [[r_ * 0.94, 0], [r_, 0.005], [r_, high * 0.76], [r_ * 0.80, high * 0.86]], 16), lathe("gold", [x, high * 0.84, z], [[r_ * 0.86, 0], [r_ * 0.86, high * 0.15], [r_ * 0.80, high * 0.16], [0, high * 0.16]], 16)]


def cabin_kitchen(k):
    """The four shelves by the window, 0.5 wide and 0.2 deep: low and high, left and right;
    mugs hang under the low ones."""
    if k == 0:
        out = []
        for j in range(3):
            out += [lathe("glazed", [-0.13, 0.013 * j, 0], [[0.050, 0], [0.066, 0.004], [0.088, 0.014], [0.086, 0.016], [0.060, 0.007], [0, 0.006]], 28)]
        for j in range(3):
            out += moved([dish("glazed" if j % 2 else "glazed-jade", 0.062, 0.042, 28)], [0.09, 0.016 * j, 0])
        return out
    if k == 1:
        return [*preserves("amber", -0.18, 0), *preserves("rose", -0.09, 0.015), *preserves("wax", 0.0, -0.01, 0.038, 0.125), *preserves("bottle", 0.09, 0.01), *preserves("coffee", 0.18, 0, 0.034, 0.12)]
    if k == 2:
        return [*moved(jug("glazed", 0.060, 0.19), [-0.12, 0, 0]), *moved(potted(fluted(0.050, 0.080, "clay", 14), 0.080, fern(9, 0.13, 10)), [0.11, 0, 0])]
    return [*moved(potted(fluted(0.052, 0.085, "clay", 14), 0.085, trailing(38, 0.30, 12, "leaf-light")), [0.10, 0, -0.03]), *moved(lidded("walnut", 0.16, 0.09, 0.12), [-0.11, 0, 0])]


def hung_mugs():
    out = []
    for k, of in enumerate(("glazed-red", "glazed", "glazed-jade")):
        x = -0.15 + 0.15 * k
        out += [pipe("iron", [[x, 0, 0], [x, -0.022, 0], [x, -0.034, -0.010], [x, -0.026, -0.018]], 0.0020, 4, False)]
        out += spun([closed(cloth(of, [[[far * math.sin(a), y, far * math.cos(a)] for a in (2 * math.pi * (i % 20) / 20 for i in range(21))] for far, y in ((0, -0.105), (0.032, -0.105), (0.038, -0.098), (0.040, -0.030), (0.036, -0.030), (0.034, -0.085), (0, -0.090))])), pipe(of, [[0, -0.040, -0.038], [0, -0.030, -0.062], [0, -0.062, -0.074], [0, -0.092, -0.058], [0, -0.092, -0.036]], 0.0050, 6, False)], [x, 0.0, 0.052], turn=0.12 * (k - 1), tilt=0.0)
    return out


def dish_towel(of="canvas"):
    """Over a pull that runs along x, at its middle."""
    rows = []
    for t in range(13):
        q = t / 12
        y, z = (-0.20 + 0.20 * min(1, q / 0.42), 0.007) if q < 0.42 else (0.007 * math.sin(math.pi * (q - 0.42) / 0.16) + 0.004, 0.007 * math.cos(math.pi * (q - 0.42) / 0.16)) if q <= 0.58 else (-0.30 * (q - 0.58) / 0.42, -0.009)
        low = max(0, -y) * 0.12
        rows.append([[0.105 * u * (1 - low), y, z - (0.05 if z < 0 else 0.0) * low * (1 + math.sin(7 * u + 1))] for u in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)])
    return [cloth(of, rows, [0, 1, 0], True)]


def cabin_rug(w, d):
    """The knots at both ends of a rug, and the cord along its sides."""
    out = [pipe("piping", [[-w / 2, 0.014, s * d / 2], [w / 2, 0.014, s * d / 2]], 0.013, 6) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(45):
            z = d * ((k + 0.5) / 45 - 0.5)
            x, bend = s * w / 2, 0.010 * math.sin(5.1 * k)
            out.append(pipe("cream", [[x - s * 0.01, 0.018, z], [x + s * 0.022, 0.012, z], [x + s * 0.075, 0.005, z + bend]], 0.0058, 4))
    return out


def cabin_plant(grows, r_=0.145, high=0.25, of="clay"):
    return potted(fluted(r_, high, of, 18), high, grows)


media_left, media_right = media()
things = {
    "deck-lounger": deck_lounger(),
    "deck-lounger-throw": deck_lounger(1),
    "deck-lounger-towels": deck_lounger(2),
    "deck-table-a": deck_table(0),
    "deck-table-b": deck_table(1),
    **{f"sofa-place-{k}": sofa_place(k) for k in range(3)},
    "sofa-arm": sofa_arm(1),
    "blanket": blanket("throw", 0.52, 0.745, 0.30, 0.42, 3, 0.1125),
    "pillow-jade": spun(pillow("jade", 0.46, 0.44, 0.17, 1), tilt=0.26),
    "pillow-rust": spun(pillow("rust", 0.40, 0.38, 0.15, 2), tilt=0.26),
    "pillow-sand": spun(pillow("sand", 0.48, 0.32, 0.14, 3), tilt=0.26),
    "bar-stool": bar_stool(),
    # Plants, by how they grow.
    "strelitzia": potted(fluted(0.36, 0.56), 0.56, broad(24, 1.55, 11, 3, 0.05, 0.095)),
    "strelitzia-indoors": potted(fluted(0.33, 0.52, "glazed"), 0.52, broad(31, 1.45, 10, 0, 0.0, 0.10)),
    "monstera": potted(fluted(0.36, 0.46), 0.46, monstera(6, 0.72, 13)),
    "grass": potted(fluted(0.34, 0.50, "clay"), 0.50, tufts(5, 0.85, 60)),
    "fig": potted(fluted(0.30, 0.44, "glazed-dark"), 0.44, fig(4, 1.35, 0.62)),
    "snake": potted(fluted(0.17, 0.26, "clay", 20), 0.26, tongues(3, 0.62)),
    **{f"shelf-{k}": shelf(k) for k in range(10)},
    "coffee-table": coffee_table(),
    "side-table": side_table(),
    "media-left": media_left,
    "media-right": media_right,
    "kettle": kettle(),
    "pan": pan(),
    "cutting-boards": boards(),
    "knives": knives(),
    "crock": crock(),
    "brewer": brewer(),
    "fruit-bowl": fruit(),
    "setting": setting(0),
    "island-vase": jug("glazed-red", 0.095, 0.30) + moved(sprigs(12, 0.52, 11), [0, 0.20, 0]),
    "nightstand-a": beside_bed(0),
    "nightstand-b": beside_bed(1),
    "dresser": dresser(),
    "settee": settee(2),
    "settee-one": settee(1),
    "cabin-table": cabin_table(),
    "cabin-dining": cabin_dining(),
    "cabin-nightstand": pile(["book-red", "book-ink", "book-cream"], [0, 0, 0], 0.1, (0.17, 0.23))[0],
    "cabin-rug": cabin_rug(2.7, 2.0),
    "cabin-fig": cabin_plant(fig(14, 0.82, 0.42, 4), of="glazed"),
    "cabin-fern": cabin_plant(fern(12, 0.42, 17)),
    "cabin-grass": cabin_plant(tufts(15, 0.62, 44)),
    "bench-cushion": tufted("rust", [1.46, 0.034, 0.41], 0.010, 51, "piping"),
    "dish-towel": dish_towel(),
    "hung-mugs": hung_mugs(),
    **{f"cabin-shelf-{k}": cabin_shelf(k) for k in range(5)},
    **{f"cabin-kitchen-{k}": cabin_kitchen(k) for k in range(4)},
    "rug-living": bound(3.68, 4.15, 0.046),
    "rug-bed": bound(3.76, 3.44, 0.040),
}
