"""What rooms are built with: shapes, what they are made of, and things of both that
stand in more than one of them. WavePool.py, SteveJobsTheater.py and furniture.py
make theirs with it, and docs/WORLDS.md in Veron says what the shapes mean.

Meters, x to the right, y up, z toward the back. A thing stands at 0 and faces -z.
"""
import json
import math
import random

# ---- Tools ----


def r(v):
    if isinstance(v, (list, tuple)):
        return [r(x) for x in v]
    return round(v, 4) if isinstance(v, float) else v


def minus(a, b):
    return [x - y for x, y in zip(a, b)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def mix(a, b, t):
    if isinstance(a, (list, tuple)):
        return [mix(x, y, t) for x, y in zip(a, b)]
    return a + (b - a) * t


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def block(of, at, size, round=0.0, rake=0.0):
    out = dict(shape="block", of=of, at=at, size=size)
    # What is that thin has edges nobody sees.
    if round > 0.0055:
        out["round"] = round
    if rake:
        out["rake"] = rake
    return out


def sides(of, at, size, seen, rake=0.0):
    """Those sides of a block that are seen: of x, y and z, and in capitals the ones
    that face to where those are more."""
    out, (w, h, d) = [], size
    for letter in seen:
        a, sign = "xyz".index(letter.lower()), 1 if letter.isupper() else -1
        b, c = (a + 1) % 3, (a + 2) % 3
        corner = lambda u, v: [at[i] + size[i] / 2 * (sign if i == a else u if i == b else v) for i in range(3)]
        q = [corner(-1, -1), corner(1, -1), corner(-1, 1)]
        for p in q:
            p[2] += rake * (p[1] - at[1])
        out.append(sheet(of, *q, [(sign if i == a else 0) for i in range(3)]))
    return out


def box(of, a, b, round=0.0):
    """A block by two of its corners."""
    return block(of, [(x + y) / 2 for x, y in zip(a, b)], [abs(y - x) for x, y in zip(a, b)], round)


def sheet(of, a, u, v, toward):
    """A flat surface from `a`, that is seen from where `toward` points."""
    if dot(cross(minus(v, a), minus(u, a)), toward) < 0:
        u, v = v, u
    return dict(shape="sheet", of=of, corners=[a, u, v])


def floor(of, x0, z0, x1, z1, y):
    return sheet(of, [x0, y, z0], [x1, y, z0], [x0, y, z1], [0, 1, 0])


def cloth(of, rows, toward=None, both=False):
    """A surface that is seen from where `toward` points."""
    if toward:
        mean = [0.0, 0.0, 0.0]
        for j in range(len(rows) - 1):
            for i in range(len(rows[0]) - 1):
                n = cross(minus(rows[j + 1][i], rows[j][i]), minus(rows[j][i + 1], rows[j][i]))
                mean = [x + y for x, y in zip(mean, n)]
        if dot(mean, toward) < 0:
            rows = rows[::-1]
    # A millimeter is fine enough.
    out = dict(shape="cloth", of=of, rows=[[[round(x, 3) for x in p] for p in row] for row in rows])
    if both:
        out["both"] = True
    return out


def pipe(of, path, r, cols=8, straight=True):
    out = dict(shape="pipe", of=of, path=path, r=r, cols=cols)
    if straight:
        out["straight"] = True
    return out


def lathe(of, at, edges, cols=12):
    return dict(shape="lathe", of=of, at=at, edges=edges, cols=cols)


def thing(name, at, turn=0.0, **more):
    out = dict(shape="thing", name=name, at=at)
    if turn:
        out["turn"] = turn
    return {**out, **more}


def turned(x, z, turn):
    s, c = math.sin(turn), math.cos(turn)
    return x * c - z * s, x * s + z * c


# ---- What there is to make things of ----


def print_(layer, tint=0.125, **more):
    return dict(layer=f"Print{layer}", tint=[tint] * 3 if isinstance(tint, float) else tint, **more)


def plain(tint, dull=True, **more):
    return dict(**(dict(kind="Dull") if dull else {}), layer="Marble", tint=tint, tile=10000, grain="Middle", **more)


def wood(tint, layer="Walnut", tile=1.4, dull=False, **more):
    return dict(**(dict(kind="Dull") if dull else {}), layer=layer, tint=tint, tile=tile, **more)


def glow(kind, tint, sheds):
    return dict(kind=kind, tint=tint, sheds=sheds)


materials = {
    # Furniture.
    "teak": wood([0.44, 0.255, 0.135], rough=1.2),
    "teak-dull": wood([0.42, 0.24, 0.125], dull=True),
    "timber": wood([0.33, 0.195, 0.115], tile=1.8, dull=True),
    "boards": wood([0.36, 0.215, 0.125], "Deck", 2.6, dull=True, grain="Wall"),
    "slats": wood([0.30, 0.17, 0.095], tile=1.2, dull=True, fine=0.6),
    "cream": dict(kind="Dull", layer="Linen", tint=[0.70, 0.655, 0.57], tile=0.4, sheen=0.15),
    "canvas": dict(kind="Dull", layer="Linen", tint=[0.76, 0.73, 0.66], tile=0.6, fine=0.7),
    "aqua": dict(kind="Dull", layer="Linen", tint=[0.07, 0.29, 0.31], tile=0.3, sheen=0.15),
    "terra": dict(kind="Dull", layer="Linen", tint=[0.50, 0.17, 0.085], tile=0.3, sheen=0.15),
    "clay": plain([0.42, 0.21, 0.13]),
    "bowl": plain([0.60, 0.56, 0.49]),
    "bronze": dict(layer="Metal", tint=[0.10, 0.075, 0.055], tile=0.6, metal=0.7, rough=1.4),
    "steel": dict(layer="Metal", tint=[0.5, 0.52, 0.54], tile=0.42, metal=1, rough=0.9),
    "black": dict(kind="Dull", tint=[0.006, 0.006, 0.007], tile=0.6),
    "glass": plain([0.30, 0.42, 0.40], False, rough=0.3),
    "bottle": plain([0.05, 0.16, 0.10], False, rough=0.3),
    "amber": plain([0.34, 0.13, 0.025], False, rough=0.3),
    "rose": plain([0.52, 0.17, 0.15], False, rough=0.3),
    "drink": plain([0.72, 0.30, 0.08], False, rough=0.4),
    "drink-green": plain([0.36, 0.48, 0.16], False, rough=0.4),
    "lime": plain([0.30, 0.46, 0.06], False, rough=0.8),
    "fruit": plain([0.78, 0.38, 0.05], False, rough=1.0),
    "husk": plain([0.27, 0.36, 0.10], False, rough=1.2),
    "jute": dict(kind="Dull", layer="Linen", tint=[0.50, 0.39, 0.25], tile=0.16),
    "rattan": dict(kind="Dull", layer="Linen", tint=[0.44, 0.29, 0.155], tile=0.10, fine=0.5),
    # Light, all of it warm.
    "lantern": glow("Guide", [1, 0.70, 0.38], 2.6),
    "shade": glow("Lamp", [1, 0.76, 0.48], 7.0),
    "bulb": glow("Guide", [1, 0.74, 0.42], 4.0),
    # What grows. How fine its light is kept is little: there is a lot of it.
    "leaf": dict(kind="Dull", tint=[0.115, 0.280, 0.066], tile=0.5, fine=0.25, thin=True),
    "leaf-light": dict(kind="Dull", tint=[0.220, 0.360, 0.090], tile=0.5, fine=0.25, thin=True),
    "leaf-blue": dict(kind="Dull", tint=[0.220, 0.350, 0.270], tile=0.5, fine=0.25, thin=True),
    "leaf-blue-b": dict(kind="Dull", tint=[0.260, 0.390, 0.250], tile=0.5, fine=0.25, thin=True),
    "leaf-beak": dict(kind="Dull", tint=[0.20, 0.17, 0.12], tile=0.5, fine=0.25, thin=True),
    "fern": dict(kind="Dull", tint=[0.150, 0.340, 0.060], tile=0.5, fine=0.2, thin=True),
    # Once over each leaf, so that its veins run as they should.
    "broad": dict(kind="Dull", layer="Leaf", grain="Whole", tint=[0.105, 0.265, 0.060], fine=0.3, thin=True),
    "broad-light": dict(kind="Dull", layer="Leaf", grain="Whole", tint=[0.215, 0.365, 0.085], fine=0.3, thin=True),
    "leaf-dark": dict(kind="Dull", layer="Teddy", tint=[0.035, 0.090, 0.022], tile=0.7, fine=0.3),
    "petal": dict(kind="Dull", tint=[0.95, 0.12, 0.38], tile=0.3, fine=0.3, thin=True),
    "petal-white": dict(kind="Dull", tint=[0.86, 0.80, 0.66], tile=0.3, fine=0.3, thin=True),
    "iris": dict(kind="Dull", tint=[0.10, 0.09, 0.50], tile=0.3, fine=0.3, thin=True),
    "flame": dict(kind="Dull", tint=[0.85, 0.27, 0.03], tile=0.3, fine=0.3, thin=True),
    "soil": dict(kind="Dull", layer="Teddy", tint=[0.060, 0.043, 0.030], tile=0.8, grain="Floor", fine=0.3),
}


# ---- Things ----


def spun(shape, at=(0, 0, 0), turn=0.0, tilt=0.0, roll=0.0):
    """Cloth and pipes, tilted toward the back, rolled to a side, turned and put there."""
    def f(p):
        x, y, z = p
        s, c = math.sin(roll), math.cos(roll)
        x, y = x * c - y * s, x * s + y * c
        s, c = math.sin(tilt), math.cos(tilt)
        y, z = y * c - z * s, y * s + z * c
        x, z = turned(x, z, turn)
        return [x + at[0], y + at[1], z + at[2]]

    if isinstance(shape, list):
        return [spun(q, at, turn, tilt, roll) for q in shape]
    out = dict(shape)
    if shape["shape"] == "cloth":
        out["rows"] = [[[round(v, 4) for v in f(p)] for p in row] for row in shape["rows"]]
    elif shape["shape"] == "pipe":
        out["path"] = [f(p) for p in shape["path"]]
    elif shape["shape"] == "sheet":
        out["corners"] = [f(p) for p in shape["corners"]]
    else:
        raise ValueError(shape["shape"])
    return out


def closed(c):
    """Something without a hole, seen from outside."""
    rows = c["rows"]
    all_ = [p for row in rows for p in row]
    mid = [sum(p[i] for p in all_) / len(all_) for i in range(3)]
    much = 0.0
    for j in range(len(rows) - 1):
        for i in range(len(rows[0]) - 1):
            n = cross(minus(rows[j + 1][i], rows[j][i]), minus(rows[j][i + 1], rows[j][i]))
            much += dot(n, minus(rows[j][i], mid))
    if much < 0:
        c["rows"] = rows[::-1]
    return c


def rounded(w, d, r_, arc=3, mids=2):
    """Round a rectangle whose corners are, once and back to the first place."""
    out = []
    for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(arc + 1):
            a = math.pi / 2 * (k + i / arc)
            out.append([sx * (w / 2 - r_) + r_ * math.cos(a), sz * (d / 2 - r_) + r_ * math.sin(a)])
        # Along the side to the next corner.
        nx, nz = ((-1, 1), (-1, -1), (1, -1), (1, 1))[k]
        a = math.pi / 2 * (k + 1)
        to = [nx * (w / 2 - r_) + r_ * math.cos(a), nz * (d / 2 - r_) + r_ * math.sin(a)]
        out += [mix(out[-1], to, (i + 1) / (mids + 1)) for i in range(mids)]
    return out + [out[0]]


def cushion(of, size, crown=0.03, seed=0, welt=True, dip=0.0):
    """Stuffed cloth that lies flat: a band round it, a top that swells, and a cord
    sewn along both of its edges."""
    rng = random.Random(seed)
    w, h, d = size
    ring = rounded(w, d, 0.055)
    phase = [rng.uniform(0, 6.28) for _ in range(3)]
    rows = []

    def row(share, y, bulge=0.0, top=0.0):
        line = []
        for x, z in ring:
            a = math.atan2(z / d, x / w)
            pinch = 0.004 * math.sin(7 * a + phase[0]) + 0.003 * math.sin(13 * a + phase[1])
            k = share * (1 + bulge + pinch * (1 if 0.2 < share else 0) / max(w, d))
            crease = top * 0.004 * math.sin(5 * a + phase[2])
            line.append([x * k, y + crease, z * k])
        rows.append(line)

    row(0.0, -h / 2 - crown * 0.2)
    row(0.90, -h / 2)
    row(1.0, -h / 2 + 0.014)
    row(1.0, 0, 0.018)
    row(1.0, h / 2 - 0.014)
    row(0.95, h / 2 + crown * 0.30, 0, 1)
    row(0.80, h / 2 + crown * 0.72, 0, 1)
    row(0.50, h / 2 + crown - dip * 0.6, 0, 1)
    row(0.0, h / 2 + crown - dip)
    out = [closed(cloth(of, rows))]
    if welt:
        for y in (-h / 2 + 0.010, h / 2 - 0.006):
            out.append(pipe(of, [[x * 1.008, y, z * 1.008] for x, z in ring], 0.0052, 4))
    return out


def pillow(of, w, h, thick, seed=0):
    """One that is thrown on a sofa: it stands in x and y, with its corners pulled out."""
    n, out = 8, []
    rng = random.Random(seed)
    a, b = rng.uniform(0, 6), rng.uniform(0, 6)
    for side in (-1, 1):
        rows = []
        for j in range(n + 1):
            v = math.sin(math.pi * (j / n - 0.5))
            row = []
            for i in range(n + 1):
                u = math.sin(math.pi * (i / n - 0.5))
                full = max(0.0, (1 - u**4) * (1 - v**4)) ** 0.5
                deep = thick / 2 * full * (1 + 0.10 * math.sin(4 * u + a) * math.sin(5 * v + b))
                row.append([w / 2 * u * (1 - 0.07 * (1 - v * v)), h / 2 * v * (1 - 0.07 * (1 - u * u)), side * deep])
            rows.append(row)
        out.append(cloth(of, rows, [0, 0, side]))
    return out


def plank(of, path, wide, high):
    """A board that is bent along a path, `wide` to the sides and `high` up."""
    lines = []
    for j, p in enumerate(path):
        a, b = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]
        way = unit(minus(b, a))
        side = unit(cross(way, [0, 1, 0]) if abs(way[1]) < 0.95 else [1, 0, 0])
        up = cross(side, way)
        w = wide[j] if isinstance(wide, (list, tuple)) else wide
        lines.append([[p[i] + side[i] * w / 2 * s + up[i] * high / 2 * t for i in range(3)] for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    out, mid = [], path[len(path) // 2]
    for k in range(4):
        rows = [[line[k] for line in lines], [line[(k + 1) % 4] for line in lines]]
        m = len(path) // 2
        way = minus(mix(rows[0][m], rows[1][m], 0.5), mid)
        out.append(cloth(of, rows, way))
    for line, other in ((lines[0], lines[1]), (lines[-1], lines[-2])):
        out.append(cloth(of, [[line[0], line[1]], [line[3], line[2]]], minus(line[0], other[0])))
    return out


def unit(a):
    long = math.sqrt(dot(a, a)) or 1.0
    return [x / long for x in a]


def rolled(of, long, r_, at, turn=0.0, seed=0, n=12):
    """A towel that is rolled up, whose end shows how."""
    rows = []
    for x, k in ((-long / 2 - 0.004, 0.0), (-long / 2 + 0.008, 0.45), (-long / 2 - 0.003, 0.58), (-long / 2 + 0.010, 1.0), (long / 2 - 0.010, 1.0), (long / 2 + 0.003, 0.58), (long / 2 - 0.008, 0.45), (long / 2 + 0.004, 0.0)):
        rows.append([[x, k * r_ * math.sin(2 * math.pi * (i % n) / n), k * r_ * math.cos(2 * math.pi * (i % n) / n)] for i in range(n + 1)])
    return spun(closed(cloth(of, rows)), at, turn)


def folded(of, at, turn=0.0, size=(0.34, 0.24), many=3, high=0.024):
    """Towels in a stack, each with its fold to the front."""
    out = []
    for k in range(many):
        dx = 0.006 * math.sin(5 * k + size[0] * 9)
        c = cushion(of[k % len(of)], [size[0], high, size[1]], 0.004, k, welt=False)
        out += spun(c, [at[0] + dx, at[1] + high * (k + 0.55), at[2]], turn + 0.05 * math.sin(3 * k))
    return out


SLOPE = math.atan(0.42)


def leaning(size, at, slope, of, seed, crown=0.03):
    """A cushion against a back that leans so much: wide, high along it, and thick."""
    w, high, thick = size
    return spun(cushion(of, [w, thick, high], crown, seed), at, tilt=-(math.pi / 2 - slope))


def lounger(towel=None):
    """A deep teak chair with cushions, which are soft for whoever sits there."""
    out = [
        *spun(cushion("cream", [0.565, 0.105, 0.64], 0.030, 1, dip=0.012), [0, 0.288, 0.0]),
        *leaning([0.555, 0.63, 0.090], [0, 0.628, 0.368], SLOPE, "cream", 2, 0.024),
        # For the neck, held by a strap.
        *leaning([0.44, 0.15, 0.045], [0, 0.835, 0.412], SLOPE, "cream", 3, 0.026),
    ]
    # What the cushions lie on.
    out.append(block("teak", [0, 0.206, 0.01], [0.62, 0.020, 0.60]))
    out += [
        block("teak", [0, 0.170, -0.292], [0.65, 0.070, 0.024], 0.005),
        block("teak", [0, 0.170, 0.318], [0.65, 0.060, 0.024], 0.005),
    ]
    for k in range(7):
        y = 0.335 + 0.083 * k
        out.append(block("teak", [0, y, 0.330 + 0.42 * (y - 0.335) + 0.02], [0.548, 0.054, 0.016], 0, 0.42))
    out.append(block("teak", [0, 0.905, 0.590], [0.62, 0.060, 0.030], 0.010, 0.42))
    for s in (-1, 1):
        arm = [[s * 0.352, 0.548 + 0.030 * math.sin(math.pi * min(1, t * 1.25)) - 0.022 * max(0, t - 0.72) / 0.28, -0.345 + 0.80 * t] for t in (0, 0.06, 0.2, 0.4, 0.6, 0.8, 1.0)]
        out += plank("teak", arm, [0.060, 0.084, 0.092, 0.090, 0.078, 0.062, 0.052], 0.024)
        out += [
            block("teak", [s * 0.347, 0.276, -0.275], [0.040, 0.552, 0.052], 0.008, -0.04),
            block("teak", [s * 0.347, 0.270, 0.340], [0.040, 0.540, 0.052], 0.008, 0.12),
            block("teak", [s * 0.347, 0.170, 0.02], [0.026, 0.066, 0.58], 0.005),
            block("teak", [s * 0.292, 0.565, 0.440], [0.034, 0.66, 0.030], 0.006, 0.42),
            # Brass where they are held together.
            *sides("bronze", [s * 0.367, 0.505, -0.284], [0.004, 0.016, 0.016], "X" if s > 0 else "x"),
            *sides("bronze", [s * 0.367, 0.505, 0.366], [0.004, 0.016, 0.016], "X" if s > 0 else "x"),
        ]
    return out


def sofa(of, other="cream"):
    """One place of a sofa."""
    out = [
        block("teak", [0, 0.172, -0.338], [0.86, 0.085, 0.030], 0.006),
        block("teak", [0, 0.172, 0.452], [0.86, 0.085, 0.030], 0.006),
        block("teak", [0, 0.86, 0.520], [0.86, 0.055, 0.032], 0.010, 0.16),
        block("teak", [0, 0.42, 0.440], [0.86, 0.045, 0.024], 0.006, 0.16),
    ]
    out += sides("teak", [0, 0.206, 0.06], [0.86, 0.020, 0.78], "yYxX")
    for k in range(6):
        out.append(block("teak", [-0.35 + 0.14 * k, 0.63, 0.484], [0.060, 0.46, 0.016], 0, 0.16))
    for x in (-0.385, 0.385):
        for z in (-0.318, 0.434):
            out.append(block("teak", [x, 0.107, z], [0.050, 0.214, 0.050], 0.008))
        out.append(block("teak", [x, 0.150, 0.06], [0.028, 0.050, 0.72], 0.005))
    out += spun(cushion("cream", [0.835, 0.155, 0.80], 0.040, 4, dip=0.016), [0, 0.298, 0.03])
    out += leaning([0.82, 0.47, 0.135], [0, 0.640, 0.370], 0.16, "cream", 5, 0.040)
    out += spun(pillow(of, 0.44, 0.42, 0.15, 6), [0.19, 0.60, 0.225], turn=-0.18, tilt=0.30, roll=0.10)
    out += spun(pillow(other, 0.38, 0.30, 0.12, 7), [-0.05, 0.545, 0.150], turn=0.14, tilt=0.38, roll=-0.06)
    return out


def tumbler(of, at, r_, high, fill="drink"):
    """A glass with what is in it."""
    x, y, z = at
    return [lathe(of, [x, y, z], [[r_ * 0.72, 0], [r_ * 0.82, 0.004], [r_, high], [r_ * 0.90, high], [r_ * 0.86, high * 0.82]], 12), lathe(fill, [x, y + high * 0.80, z], [[r_ * 0.88, 0], [0, 0.001]], 12)]


def coconut(at, turn=0.0):
    """One to drink from, with a straw and a small flower."""
    x, y, z = at
    s, c = math.sin(turn), math.cos(turn)
    return [
        lathe("husk", [x, y, z], [[0.028, 0], [0.058, 0.018], [0.070, 0.055], [0.062, 0.092], [0.040, 0.112], [0.036, 0.112], [0.034, 0.100], [0, 0.099]], 12),
        pipe("terra", [[x, y + 0.09, z], [x + 0.030 * s, y + 0.165, z + 0.030 * c], [x + 0.052 * s, y + 0.180, z + 0.052 * c]], 0.0035, 5),
        *blossom([x - 0.036 * s, y + 0.118, z - 0.036 * c], [-s * 0.6, 1, -c * 0.6], 0.034, "petal-white"),
    ]


def blossom(at, toward, wide, of="petal"):
    """Five petals round a small stem, as a hibiscus or a frangipani has."""
    n = unit(toward)
    a = unit(cross(n, [0.3, 0.2, 1.0]))
    b = cross(n, a)
    rows, cols = [], 10
    for far, up, notch in ((0.10, 0.0, 0.0), (0.66, 0.22, 0.22), (1.0, 0.14, 0.40)):
        row = []
        for k in range(cols + 1):
            t = 2 * math.pi * (k % cols) / cols
            f = wide * far * (1 - (notch if k % 2 else 0))
            row.append([at[i] + a[i] * f * math.cos(t) + b[i] * f * math.sin(t) + n[i] * wide * (up if k % 2 == 0 else up + 0.05) for i in range(3)])
        rows.append(row)
    return [cloth(of, rows, n), pipe("flame", [at, [at[i] + n[i] * wide * 0.65 for i in range(3)]], wide * 0.07, 4)]


def small_table(kind=0):
    """Of slats in a ring, on three legs."""
    out = [lathe("teak", [0, 0.417, 0], [[0.212, 0], [0.226, 0.004], [0.226, 0.029], [0.220, 0.033], [0.206, 0.033], [0.206, 0]], 28)]
    for k in range(7):
        x = -0.174 + 0.058 * k
        half = math.sqrt(0.209**2 - x * x)
        out.append(block("teak", [x, 0.434, 0], [0.051, 0.020, 2 * half], 0.003))
    out.append(block("teak", [0, 0.412, 0], [0.38, 0.022, 0.05], 0.004))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        s, c = math.sin(a), math.cos(a)
        out.append(pipe("teak", [[0.12 * s, 0.42, 0.12 * c], [0.185 * s, 0.0, 0.185 * c]], 0.016, 8))
        b = a + 2 * math.pi / 3
        out.append(pipe("teak", [[0.158 * s, 0.17, 0.158 * c], [0.158 * math.sin(b), 0.17, 0.158 * math.cos(b)]], 0.009, 6))
    top = 0.445
    out += [
        lathe("bowl", [-0.085, top, -0.05], [[0.045, 0], [0.052, 0.006], [0.052, 0.012], [0.040, 0.010], [0, 0.009]], 16),
        lathe("lantern", [-0.085, top + 0.010, -0.05], [[0.030, 0], [0.035, 0.03], [0.034, 0.06], [0.026, 0.085], [0.020, 0.087], [0, 0.080]], 12),
        lathe("bronze", [-0.085, top + 0.092, -0.05], [[0.024, 0], [0.024, 0.010], [0.012, 0.018], [0, 0.020]], 10),
    ]
    if kind == 0:
        out += coconut([0.085, top, 0.045], 0.8)
        out += book([0.03, top, -0.13], 0.5)
    elif kind == 1:
        out += tumbler("glass", [0.08, top, 0.06], 0.036, 0.125)
        out += [pipe("cream", [[0.075, top + 0.05, 0.055], [0.10, top + 0.19, 0.075]], 0.003, 4)]
        out += tumbler("glass", [0.10, top, -0.055], 0.036, 0.125, "drink-green")
        out += [lathe("lime", [0.108, top + 0.118, -0.083], [[0, 0], [0.020, 0.012], [0.020, 0.018], [0, 0.030]], 10)]
    else:
        out += folded(["aqua", "cream"], [0.075, top, 0.03], 0.4, (0.20, 0.15), 2, 0.020)
        out += tumbler("glass", [-0.02, top, 0.13], 0.034, 0.12)
    return out


def book(at, turn):
    x, y, z = at
    pages, cover = [0.108, 0.018, 0.158], [0.114, 0.003, 0.165]
    out = []
    for of, dy, size in (("terra", 0.0015, cover), ("bowl", 0.012, pages), ("terra", 0.0225, cover)):
        w, h, d = size
        for k, way in enumerate(([0, 1, 0], [0, 0, 1], [0, 0, -1], [1, 0, 0], [-1, 0, 0])):
            u = [0, 0, 1] if way[0] else [1, 0, 0]
            v = [0, 1, 0] if not way[1] else [0, 0, 1]
            half = [w / 2, h / 2, d / 2]
            mid = [way[i] * half[i] for i in range(3)]
            rows = [[[mid[i] + a * u[i] * half[i] + b * v[i] * half[i] for i in range(3)] for a in (-1, 1)] for b in (-1, 1)]
            out.append(spun(cloth(of, rows, way), [x, y + dy, z], turn))
    return out


def woven(at, edges, ribs, inside, of="rattan"):
    """A lamp in a cage: ribs along `edges`, hoops round them, and a light within."""
    out = []
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        out.append(pipe(of, [[at[0] + r_ * math.sin(a), at[1] + y, at[2] + r_ * math.cos(a)] for r_, y in edges], 0.0042, 4))
    n = 2 * ribs
    for r_, y in edges:
        out.append(pipe(of, [[at[0] + r_ * math.sin(2 * math.pi * k / n), at[1] + y, at[2] + r_ * math.cos(2 * math.pi * k / n)] for k in range(n + 1)], 0.0055, 4))
    low, high = edges[0][1], edges[-1][1]
    out.append(lathe(inside, at, [[0, low + 0.01], [0.62 * max(e[0] for e in edges), mix(low, high, 0.35)], [0.62 * max(e[0] for e in edges), mix(low, high, 0.65)], [0, high - 0.01]], 12))
    return out


def lantern(at, high):
    """Panes in a frame of dark metal, with a candle."""
    x, y, z = at
    w = high * 0.42
    out = [block("bronze", [x, y + 0.012, z], [w, 0.024, w], 0.004), block("bronze", [x, y + high * 0.74, z], [w, 0.020, w], 0.004)]
    for a in (-1, 1):
        for b in (-1, 1):
            out.append(block("bronze", [x + a * w * 0.46, y + high * 0.37, z + b * w * 0.46], [0.012, high * 0.72, 0.012]))
    out += [
        lathe("bronze", [x, y + high * 0.75, z], [[w * 0.52, 0], [w * 0.28, high * 0.10], [w * 0.22, high * 0.12], [w * 0.20, high * 0.16], [0, high * 0.17]], 8),
        pipe("bronze", [[x - w * 0.2, y + high * 0.90, z], [x - w * 0.18, y + high * 1.0, z], [x, y + high * 1.05, z], [x + w * 0.18, y + high * 1.0, z], [x + w * 0.2, y + high * 0.90, z]], 0.005, 5),
        lathe("bowl", [x, y + 0.024, z], [[w * 0.22, 0], [w * 0.22, high * 0.24], [w * 0.16, high * 0.255], [0, high * 0.245]], 12),
        lathe("lantern", [x, y + 0.024 + high * 0.25, z], [[0.005, 0], [0.012, 0.018], [0.006, 0.040], [0, 0.052]], 8),
    ]
    return out


def outward(c):
    """Turned so that something round is seen from outside, going by its last rows."""
    row, next_ = c["rows"][-2:]
    middle = [sum(p[i] for p in row[:-1]) / (len(row) - 1) for i in range(3)]
    if dot(cross(minus(next_[0], row[0]), minus(row[1], row[0])), minus(row[0], middle)) < 0:
        c["rows"] = c["rows"][::-1]
    return c


def frond(of, from_, turn, rises, long, falls, leaves, wide, droop, rng, across=(-1.0, -0.5, 0.0, 0.5, 1.0), gap=0.03, twist=0.0, sweep_=0.62, per=2):
    """A leaf of a palm or a fern: a rib that bends down, with narrow leaves to both
    sides of it. `gap` is how far the leaf goes between two of them."""
    s, c = math.sin(turn), math.cos(turn)
    n = per * leaves
    at, up, spine = list(from_), rises, []
    for j in range(n + 1):
        spine.append((list(at), up))
        by = long / n
        at = [at[0] + s * math.cos(up) * by, at[1] + math.sin(up) * by, at[2] + c * math.cos(up) * by]
        up -= falls / n * (0.45 + 1.1 * j / n)
    rows = []
    for j, (p, up) in enumerate(spine):
        t = j / n
        ahead = [s * math.cos(up), math.sin(up), c * math.cos(up)]
        flat = [c, 0.0, -s]
        over = cross(ahead, flat)
        if over[1] < 0:
            over = [-x for x in over]
        # It turns about itself on the way out, as the wind and its weight have it.
        q = twist * t
        side = [flat[i] * math.cos(q) + over[i] * math.sin(q) for i in range(3)]
        over = [over[i] * math.cos(q) - flat[i] * math.sin(q) for i in range(3)]
        full = wide * math.sin(math.pi * min(1, 0.12 + 0.84 * t)) ** 0.6
        row = []
        for x in across:
            out = full * rng.uniform(0.86, 1.08) * (1 if j % per == 1 else 0.74) if j % per else min(gap, full)
            # Those of an old one are torn here and there.
            if per == 2 and j % 2 and rng.random() < 0.03:
                out *= 0.55
            far = abs(x) * out
            sweep = far * (sweep_ + 0.75 * t)
            down = droop * far * abs(x) * rng.uniform(0.85, 1.2) + 0.10 * far
            row.append([p[i] + side[i] * x * out * 0.86 + ahead[i] * sweep + over[i] * 0.16 * far * (1 - abs(x)) - (down if i == 1 else 0) for i in range(3)])
        rows.append(row)
    return cloth(of, rows, [0, 1, 0])


def blade(of, turn, rises, long, wide, falls, rows_, fold, rng, from_=(0.0, 0.0, 0.0), across=(-1.0, 0.0, 1.0), torn=0.0, wave=0.0, foot=0.16, tip=0.15, twist=0.0):
    """One long leaf, creased down its middle. It may be `torn` by the wind from its
    edges, and `wave` along them."""
    s, c = math.sin(turn), math.cos(turn)
    at, up, rows = [from_[0] + 0.05 * s, from_[1], from_[2] + 0.05 * c], rises, []
    phase = rng.uniform(0, 6)
    for j in range(rows_ + 1):
        t = j / rows_
        w = wide * (math.sin(math.pi * (foot + (0.96 - foot) * t)) ** 0.8) * (1 if j < rows_ else tip)
        row = []
        for x in across:
            v = w
            if torn and 0 < j < rows_ and abs(x) == 1 and rng.random() < torn:
                v = w * rng.uniform(0.45, 0.75)
            lift = abs(x) * v * fold + wave * w * x * x * math.sin(9 * t + phase + 2 * x)
            q = twist * t
            ox, oy = x * v * math.cos(q) - lift * math.sin(q), x * v * math.sin(q) + lift * math.cos(q)
            row.append([at[0] + c * ox - s * math.sin(up) * oy, at[1] + math.cos(up) * oy, at[2] - s * ox - c * math.sin(up) * oy])
        rows.append(row)
        by = long / rows_
        at = [at[0] + s * math.cos(up) * by, at[1] + math.sin(up) * by, at[2] + c * math.cos(up) * by]
        up -= falls / rows_ * (0.5 + t)
    return cloth(of, rows, [0, 1, 0])


def agave(seed, k_=1.0):
    rng = random.Random(seed)
    out = []
    for k in range(24):
        t = k / 23
        out.append(blade("leaf-blue" if k % 4 else "leaf-blue-b", 2.39996 * k, mix(1.42, 0.28, t), k_ * rng.uniform(0.60, 0.76) * (0.8 + 0.2 * t), k_ * 0.060, mix(0.1, 0.45, t), 5, 0.55, rng, foot=0.30, tip=0.04))
    return out


def tufts(seed, high=1.0, many=34):
    """Grass that hangs over."""
    rng = random.Random(seed)
    return [blade(rng.choice(["leaf-light", "leaf-light", "leaf"]), rng.uniform(0, 7), rng.uniform(0.85, 1.50), high * rng.uniform(0.60, 1.05), 0.011, rng.uniform(1.3, 2.6), 4, 0.35, rng, foot=0.35, tip=0.1, twist=rng.uniform(-0.8, 0.8)) for _ in range(many)]


def mat(seed, wide, high, spikes=17):
    """Low grass that covers the ground, in one piece."""
    rng = random.Random(seed)
    out = []
    for ring, (share, lift) in enumerate(((1.0, 1.0),)):
        cols, rows = 2 * spikes, [[], [], []]
        for k in range(cols + 1):
            a = 2 * math.pi * (k % cols) / cols + 0.6 * ring
            if k == cols:
                for row in rows:
                    row.append(row[0])
                break
            long = share * wide * rng.uniform(0.75, 1.1)
            for row, (far, up) in zip(rows, ((0.10, 0.0), (0.55, 0.95), (1.0, 0.45)) if k % 2 else ((0.08, 0.0), (0.14, 0.12), (0.17, 0.14))):
                y = high * lift * up * rng.uniform(0.8, 1.15)
                row.append([long * far * math.sin(a), y, long * far * math.cos(a)])
        out.append(cloth("leaf-light" if ring else "leaf", rows, [0, 1, 0]))
    return out


def broad(seed, high, many, flowers, torn=0.0, wide=0.105, fine=True):
    """Large leaves on stalks, as bananas and birds of paradise have."""
    rng = random.Random(seed)
    out = []
    across = (-1.0, -0.5, 0.0, 0.5, 1.0) if fine else (-1.0, 0.0, 1.0)
    for k in range(many):
        turn, rises = 2.39996 * k + rng.uniform(-0.25, 0.25), mix(1.46, 0.85, k / many) + rng.uniform(-0.06, 0.06)
        stalk = high * rng.uniform(0.34, 0.62)
        s, c = math.sin(turn), math.cos(turn)
        # The stalk bends before the leaf does.
        path = [[0.05 * s, 0, 0.05 * c]]
        for q in (0.5, 1.0):
            lean = rises - 0.18 * q
            path.append([path[0][0] + stalk * q * math.cos(lean) * s, stalk * q * math.sin(lean), path[0][2] + stalk * q * math.cos(lean) * c])
        foot = path[-1]
        out.append(pipe("leaf", path if fine else [path[0], path[-1]], 0.012, 5 if fine else 4))
        of = ("broad" if k % 3 else "broad-light")
        out.append(blade(of, turn, rises - 0.25, high * rng.uniform(0.48, 0.66), high * wide * rng.uniform(0.85, 1.1), rng.uniform(1.0, 1.7), 11 if fine else 6, 0.42, rng, minus(foot, [0.05 * s, 0, 0.05 * c]), across, torn, 0.16, twist=rng.uniform(-0.7, 0.7), tip=0.05))
    # One that has not opened yet.
    out.append(pipe("broad-light", [[0.02, 0, 0], [0.03, high * 0.35, 0.01], [0.05, high * 0.62, 0.02]], 0.014, 5))
    for k in range(flowers):
        # The fourth would stand in the first.
        turn = 2.1 * k + 0.7 + (0.5 if k > 2 else 0)
        s, c = math.sin(turn), math.cos(turn)
        top = [0.20 * s, high * 0.90, 0.20 * c]
        out.append(pipe("leaf", [[0.05 * s, 0, 0.05 * c], [0.13 * s, high * 0.5, 0.13 * c], top], 0.009, 5))
        # A beak, and what stands up out of it.
        out.append(blade("leaf-beak", turn, 0.10, 0.20, 0.022, 0.1, 4, 1.1, rng, minus(top, [0.05 * s, 0, 0.05 * c]), foot=0.30, tip=0.03))
        for j in range(5):
            out.append(blade("flame" if j % 3 else "iris", turn + 0.12 * (j - 2), 0.55 + 0.24 * j, 0.17, 0.018, 0.15, 3, 0.5, rng, minus(top, [0.03 * s, 0, 0.03 * c]), tip=0.05))
    return out


def fern(seed, wide, many=13):
    """Arching leaves, each of many small ones."""
    rng = random.Random(seed)
    out = []
    for k in range(many):
        t = k / many
        out.append(frond(rng.choice(["fern", "leaf-light", "fern"]), [0, 0.02, 0], 2.39996 * k + rng.uniform(-0.2, 0.2), mix(1.35, 0.55, t), wide * rng.uniform(0.95, 1.2), mix(1.5, 1.9, t), 8, 0.17 * wide, 0.15, rng, (-1.0, 0.0, 1.0), 0.012, rng.uniform(-0.3, 0.3), 0.25))
    return out


def monstera(seed, wide, many=11):
    """Leaves as wide as they are long, cut deep from their edges."""
    rng = random.Random(seed)
    out = []
    for k in range(many):
        t = k / many
        turn, rises = 2.39996 * k + rng.uniform(-0.2, 0.2), mix(1.35, 0.45, t)
        stalk = wide * mix(0.75, 0.62, t) * rng.uniform(0.9, 1.1)
        s, c = math.sin(turn), math.cos(turn)
        foot = [stalk * math.cos(rises) * s, stalk * math.sin(rises) + 0.03, stalk * math.cos(rises) * c]
        out.append(pipe("leaf", [[0, 0, 0], [foot[0] * 0.45, foot[1] * 0.62, foot[2] * 0.45], foot], 0.009, 5))
        size = wide * rng.uniform(0.42, 0.55)
        out.append(frond("broad" if k % 4 else "broad-light", foot, turn, rng.uniform(-0.35, 0.05), size, 0.7, 5, size * 0.50, 0.30, rng, (-1.0, -0.55, 0.0, 0.55, 1.0), size * 0.17, rng.uniform(-0.3, 0.3), 0.35, 3))
    return out


def bush(seed, of, wide, high, cols=12, rows_=7):
    rng = random.Random(seed)
    lumps = [(rng.uniform(0, 6.28), rng.uniform(0.2, 1.2), rng.uniform(0.10, 0.24)) for _ in range(10)]
    rows = []
    for j in range(rows_ + 1):
        up = math.pi / 2 * (1 - j / rows_)
        row = []
        for k in range(cols + 1):
            a = 2 * math.pi * (k % cols) / cols
            far = 1 + sum(m * math.exp(-8 * ((math.cos(a - b) - 1) ** 2 + (up - e) ** 2)) for b, e, m in lumps) + 0.07 * math.sin(5 * a + 9 * up)
            row.append([wide * far * math.cos(up) * math.sin(a), high * far * math.sin(up) + 0.0, wide * far * math.cos(up) * math.cos(a)])
        rows.append(row)
    return cloth(of, rows, None)


def leafy(seed, wide, high, twigs, flowers=0, of=("leaf", "leaf", "leaf-light"), petals="petal", leaves=5):
    """A shrub: a dark heart, twigs with leaves to both sides all over it, and flowers
    at the ends of some."""
    rng = random.Random(seed)
    out = [outward(bush(seed, "leaf-dark", wide * 0.50, high * 0.58, 9, 4))]
    for k in range(twigs):
        t = (k + 0.5) / twigs
        a, up = 2.39996 * k + rng.uniform(-0.2, 0.2), math.asin(min(0.99, 1 - 0.94 * t))
        way = [math.cos(up) * math.sin(a), math.sin(up), math.cos(up) * math.cos(a)]
        p = [wide * 0.42 * way[0], high * 0.44 * way[1] + 0.02, wide * 0.42 * way[2]]
        long = rng.uniform(0.50, 0.64) * mix(wide, high, way[1])
        out.append(frond(rng.choice(of), p, a, min(1.45, up + rng.uniform(0.0, 0.4)), long, rng.uniform(0.4, 1.0), leaves, rng.uniform(0.105, 0.140), 0.20, rng, (-1.0, 0.0, 1.0), 0.016, rng.uniform(-0.8, 0.8), 0.30, 3))
    for k in range(flowers):
        a, up = 2.39996 * k + 0.4, math.asin(rng.uniform(0.15, 0.97))
        way = [math.cos(up) * math.sin(a), math.sin(up), math.cos(up) * math.cos(a)]
        far = rng.uniform(0.90, 1.0)
        out += blossom([wide * far * way[0], high * far * way[1], wide * far * way[2]], [way[0], way[1] + 0.4, way[2]], rng.uniform(0.050, 0.070), petals)
    return out


def leaflet(at, way, long, wide, rng, fold=0.30, falls=0.25, creased=True):
    """The rows of one small leaf from `at` along `way`: it begins and ends in a point, so
    that many of them make one cloth."""
    way = unit(way)
    side = unit(cross(way, [0, 1, 0]) if abs(way[1]) < 0.97 else [1, 0, 0])
    over = cross(side, way)
    q = rng.uniform(-0.6, 0.6)
    side, over = ([side[i] * math.cos(q) + over[i] * math.sin(q) for i in range(3)], [over[i] * math.cos(q) - side[i] * math.sin(q) for i in range(3)])
    rows = []
    for t, w in ((0.0, 0.0), (0.38, 1.0), (0.74, 0.72), (1.0, 0.0)) if creased else ((0.0, 0.0), (0.42, 1.0), (1.0, 0.0)):
        mid = [at[i] + way[i] * long * t - (falls * long * t * t if i == 1 else 0) for i in range(3)]
        across = (-1, 0, 1) if creased else (-1, 1)
        rows.append([[mid[i] + side[i] * x * w * wide / 2 + over[i] * abs(x) * w * wide * fold / 2 for i in range(3)] for x in across])
    return rows


def leaves(of, all_):
    """Leaves as one cloth. An odd number of them, so that its middle is in a leaf and it is
    as wide in the picture of the light as they are."""
    return cloth(of, [row for one in all_[: len(all_) - 1 + len(all_) % 2] for row in one], None)


def shrub(seed, wide, high, many, flowers=0, of=("leaf", "leaf", "leaf-light"), petals="petal", size=0.15):
    """A shrub of single leaves, all over it and down to the ground, dark within."""
    rng = random.Random(seed)
    out = [outward(bush(seed, "leaf-dark", wide * 0.34, high * 0.42, 9, 4))]
    each = 9
    twigs = max(4, round(many / each))
    for k in range(twigs):
        t = (k + 0.5) / twigs
        a, up = 2.39996 * k + rng.uniform(-0.2, 0.2), math.asin(1 - 0.97 * t)
        some = []
        for _ in range(each):
            b, e = a + rng.uniform(-0.62, 0.62) / max(0.35, math.cos(up)), max(-0.02, up + rng.uniform(-0.30, 0.30))
            way = [math.cos(e) * math.sin(b), math.sin(e), math.cos(e) * math.cos(b)]
            far, long = rng.uniform(0.40, 0.86), size * rng.uniform(0.75, 1.25)
            at = [wide * far * way[0], high * far * way[1] + 0.03, wide * far * way[2]]
            toward = [way[0] + rng.uniform(-0.5, 0.5), way[1] + rng.uniform(-0.15, 0.55), way[2] + rng.uniform(-0.5, 0.5)]
            some.append(leaflet(at, toward, long, long * rng.uniform(0.46, 0.60), rng))
        out.append(leaves(rng.choice(of), some))
    for k in range(flowers):
        a, up = 2.39996 * k + 0.4, math.asin(rng.uniform(0.15, 0.97))
        way = [math.cos(up) * math.sin(a), math.sin(up), math.cos(up) * math.cos(a)]
        far = rng.uniform(0.96, 1.04)
        out += blossom([wide * far * way[0], high * far * way[1], wide * far * way[2]], [way[0], way[1] + 0.4, way[2]], rng.uniform(0.050, 0.070), petals)
    return out


def sword_fern(seed, wide, many=15, pairs=12):
    """Arching ribs, with narrow leaves to both sides that grow shorter to the tip."""
    rng = random.Random(seed)
    out = []
    for k in range(many):
        t = k / many
        turn, up = 2.39996 * k + rng.uniform(-0.2, 0.2), mix(1.35, 0.60, t)
        s, c = math.sin(turn), math.cos(turn)
        long, falls = wide * rng.uniform(0.95, 1.2), mix(1.5, 1.9, t)
        at, some, rib = [0.0, 0.02, 0.0], [], [[0.0, 0.0, 0.0]]
        for j in range(pairs):
            q = (j + 1) / pairs
            by = long / pairs
            at = [at[0] + s * math.cos(up) * by, at[1] + math.sin(up) * by, at[2] + c * math.cos(up) * by]
            ahead = [s * math.cos(up), math.sin(up), c * math.cos(up)]
            up -= falls / pairs * (0.45 + 1.1 * q)
            if j % 4 == 3:
                rib.append(list(at))
            if j == 0:
                continue
            full = wide * 0.27 * math.sin(math.pi * min(1, 0.22 + 0.74 * q)) ** 0.7
            for x in (-1, 1):
                way = [c * x + ahead[0] * 0.45, ahead[1] * 0.45, -s * x + ahead[2] * 0.45]
                some.append(leaflet(at, way, full * rng.uniform(0.88, 1.08), wide * 0.062, rng, 0.0, 0.18, False))
        some.append(leaflet(at, [s * math.cos(up), math.sin(up), c * math.cos(up)], wide * 0.12, wide * 0.05, rng, 0.0, 0.1, False))
        out += [leaves(rng.choice(["fern", "leaf-light", "fern"]), some), pipe("fern", rib, 0.004, 3)]
    return out


def ground_cover(seed, wide, high, many=39):
    """Small leaves close to the ground, in three cloths."""
    rng = random.Random(seed)
    out = []
    for of in ("leaf", "leaf-light", "leaf"):
        some, turn = [], rng.uniform(0, 6.28)
        for k in range(many // 3):
            a, far = turn + 2 * math.pi * k / (many // 3), rng.uniform(0.05, 0.72)
            at = [wide * far * math.sin(a), high * rng.uniform(0.0, 0.55) * (1 - 0.6 * far), wide * far * math.cos(a)]
            long = rng.uniform(0.075, 0.125)
            some.append(leaflet(at, [math.sin(a) + rng.uniform(-0.5, 0.5), rng.uniform(0.25, 1.1), math.cos(a) + rng.uniform(-0.5, 0.5)], long, long * 0.52, rng, falls=0.5, creased=of == "leaf-light"))
        out.append(leaves(of, some))
    return out


def urn(r_, high, of="clay"):
    """A large pot, thrown on a wheel."""
    edges = [[0.62, 0], [0.66, 0.02], [0.84, 0.22], [0.97, 0.48], [1.0, 0.66], [0.93, 0.82], [0.80, 0.90], [0.80, 0.93], [0.90, 0.95], [0.92, 0.985], [0.88, 1.0], [0.78, 0.985], [0.76, 0.90]]
    return [lathe(of, [0, 0, 0], [[a * r_, b * high] for a, b in edges], 28), lathe("soil", [0, high * 0.91, 0], [[0.775 * r_, 0], [0, 0.01]], 16)]


def stool():
    out = [
        *spun(cushion("cream", [0.35, 0.045, 0.33], 0.018, 8), [0, 0.755, 0]),
        block("teak", [0, 0.715, 0], [0.37, 0.028, 0.35], 0.006),
    ]
    for a in (-1, 1):
        for b in (-1, 1):
            out.append(pipe("teak", [[a * 0.145, 0.71, b * 0.135], [a * 0.195, 0.0, b * 0.185]], 0.016, 7))
        out.append(pipe("bronze", [[a * 0.178, 0.24, -0.168], [a * 0.178, 0.24, 0.168]], 0.009, 6))
        out.append(pipe("bronze", [[-0.178, 0.24, a * 0.168], [0.178, 0.24, a * 0.168]], 0.009, 6))
    # Its back, low and bent.
    bend = [[0.185 * math.sin(q), 0.965, -0.02 + 0.215 * math.cos(q)] for q in (-1.35, -0.9, -0.45, 0, 0.45, 0.9, 1.35)]
    out += [pipe("teak", bend, 0.015, 7), pipe("teak", [[p[0], 0.875, p[2] - 0.004] for p in bend], 0.009, 6)]
    for k in (1, 3, 5):
        out.append(pipe("teak", [[bend[k][0] * 0.94, 0.72, bend[k][2] * 0.80], [bend[k][0], 0.96, bend[k][2]]], 0.010, 6))
    return out


def bottle(kind):
    """What stands on the shelves of a bar."""
    of, label, edges, sleeve = [
        ("bottle", "bowl", [[0.036, 0], [0.038, 0.01], [0.038, 0.170], [0.030, 0.200], [0.014, 0.225], [0.013, 0.285], [0.016, 0.287], [0.016, 0.302], [0, 0.302]], [0.05, 0.14]),
        ("glass", "aqua", [[0.032, 0], [0.034, 0.01], [0.034, 0.205], [0.014, 0.235], [0.013, 0.270], [0.017, 0.272], [0.017, 0.298], [0, 0.298]], [0.06, 0.16]),
        ("amber", "bowl", [[0.045, 0], [0.047, 0.01], [0.047, 0.115], [0.036, 0.145], [0.015, 0.160], [0.015, 0.195], [0.022, 0.197], [0.022, 0.225], [0, 0.227]], [0.03, 0.10]),
        ("clay", "bowl", [[0.040, 0], [0.043, 0.02], [0.040, 0.150], [0.020, 0.185], [0.015, 0.215], [0.018, 0.230], [0, 0.232]], [0.05, 0.11]),
        ("rose", "bowl", [[0.034, 0], [0.036, 0.01], [0.034, 0.160], [0.018, 0.215], [0.013, 0.300], [0.015, 0.315], [0, 0.317]], [0.04, 0.12]),
    ][kind]
    wide = max(e[0] for e in edges) + 0.0024
    out = [lathe(of, [0, 0, 0], edges, 10), lathe(label, [0, sleeve[0], 0], [[wide, 0], [wide, sleeve[1] - sleeve[0]]], 10)]
    return out


def stemmed(at=(0, 0, 0)):
    """A wine glass."""
    return [lathe("glass", list(at), [[0.032, 0], [0.030, 0.003], [0.004, 0.008], [0.004, 0.080], [0.024, 0.100], [0.036, 0.135], [0.030, 0.185], [0.028, 0.185]], 10)]


def basket(r_, high, of="rattan", n=24):
    """Woven: cords that go round, each a little off the one below."""
    out = []
    levels = max(5, round(high / 0.022))
    rows = []
    for j in range(2 * levels + 1):
        t = j / (2 * levels)
        far = r_ * (0.82 + 0.22 * math.sin(math.pi * min(1, 0.15 + 0.6 * t))) + (0.006 if j % 2 else 0)
        rows.append([[far * (1 + 0.012 * (1 if (k + j // 2) % 2 else -1)) * math.sin(2 * math.pi * (k % n) / n), high * t, far * (1 + 0.012 * (1 if (k + j // 2) % 2 else -1)) * math.cos(2 * math.pi * (k % n) / n)] for k in range(n + 1)])
    c = outward(cloth(of, rows))
    c["both"] = True
    out.append(c)
    far = math.hypot(rows[-1][0][0], rows[-1][0][2])
    out.append(pipe(of, [[far * math.sin(2 * math.pi * k / n), high, far * math.cos(2 * math.pi * k / n)] for k in range(n + 1)], 0.010, 6))
    return out


def draped(of, wide, seed):
    """A towel over the back of a chair, from its front over its top and down behind."""
    rng = random.Random(seed)
    a = rng.uniform(0, 6)
    path = [[-0.012 - 0.06, -0.36], [-0.075, -0.18], [-0.070, -0.04], [-0.040, 0.012], [0.0, 0.030], [0.030, 0.010], [0.042, -0.10], [0.046, -0.28], [0.052, -0.47]]
    rows = []
    for j, (z, y) in enumerate(path):
        row = []
        for i in range(11):
            u = i / 10 - 0.5
            low = max(0, -y - 0.05)
            fold = 0.030 * low * math.sin(9 * u + a) + 0.018 * low * math.sin(17 * u + 2 * a)
            row.append([u * wide * (1 - 0.05 * low) + 0.02 * low, y + 0.02 * u * low, z + (fold - 0.004 if z < 0 else fold + 0.012)])
        rows.append(row)
    out = [cloth(of, rows, [0, 1, 0])]
    # The other side of what hangs down.
    out[0]["both"] = True
    return out


def sandals(at, turn):
    out = []
    for s in (-1, 1):
        n = 16
        sole = [[0.040 * math.sin(2 * math.pi * k / n) * (1.0 + 0.14 * math.cos(2 * math.pi * k / n)), 0.128 * math.cos(2 * math.pi * k / n)] for k in range(n + 1)]
        rows = [[[0, 0.022, 0]] * (n + 1), [[x * 0.96, 0.022, z * 0.98] for x, z in sole], [[x, 0.018, z] for x, z in sole], [[x, 0.0, z] for x, z in sole]]
        one = [closed(cloth("jute", rows)), pipe("aqua", [[-0.036, 0.018, -0.005], [-0.018, 0.046, -0.050], [0, 0.026, -0.082]], 0.005, 5), pipe("aqua", [[0.036, 0.018, -0.005], [0.018, 0.046, -0.050], [0, 0.026, -0.082]], 0.005, 5)]
        out += spun(one, [s * 0.055, 0, 0.02 * s], 0.12 * s)
    return spun(out, at, turn)


def hat(at, turn=0.0):
    n = 28
    rows = []
    for far, y in ((0.0, 0.112), (0.062, 0.108), (0.088, 0.085), (0.096, 0.030), (0.102, 0.016), (0.15, 0.010), (0.205, 0.004)):
        rows.append([[far * math.sin(2 * math.pi * (k % n) / n), y + (0.012 * math.sin(3 * 2 * math.pi * (k % n) / n) if far > 0.12 else 0), far * 1.06 * math.cos(2 * math.pi * (k % n) / n)] for k in range(n + 1)])
    c = cloth("jute", rows, [0, 1, 0])
    band = pipe("terra", [[0.099 * math.sin(2 * math.pi * k / 20), 0.032, 0.105 * math.cos(2 * math.pi * k / 20)] for k in range(21)], 0.008, 5)
    return spun([c, band], at, turn)


def bag():
    """For the beach, with what sticks out of it."""
    out = basket(0.19, 0.30, "jute", 40)
    for s in (-1, 1):
        out.append(pipe("terra", [[-0.09, 0.27, s * 0.18], [-0.08, 0.39, s * 0.16], [0, 0.45, s * 0.14], [0.08, 0.39, s * 0.16], [0.09, 0.27, s * 0.18]], 0.010, 6))
    out += [rolled("aqua", 0.34, 0.065, [0.05, 0.285, 0.05], 0.5, n=20), rolled("canvas", 0.30, 0.055, [-0.06, 0.33, -0.06], 0.7, n=20)]
    return out


# ---- Written down ----


def corners(shapes_):
    """Places on the outside of these, none of them farther out than they are."""
    out = []
    for q in shapes_:
        if q["shape"] == "cloth":
            out += [p for row in q["rows"] for p in row]
        elif q["shape"] == "block":
            (x, y, z), (w, h, d) = q["at"], q["size"]
            out += [[x + a * w / 2, y + b * h / 2, z + c * d / 2 + q.get("rake", 0) * b * (h / 2 - q.get("round", 0))] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
        elif q["shape"] == "pipe":
            out += [[x + a * q["r"], y, z + b * q["r"]] for x, y, z in q["path"] for a in (-1, 1) for b in (-1, 1)]
        elif q["shape"] == "lathe":
            x, y, z = q["at"]
            out += [[x + a * far, y + h, z + b * far] for far, h in q["edges"] for a in (-1, 1) for b in (-1, 1)]
    return out


def written(v):
    """One thing or shape to a line, so that a change shows as one."""
    short = lambda x: json.dumps(r(x), separators=(",", ":"))
    lines = []
    for key, value in v.items():
        if isinstance(value, dict) and key in ("materials", "things", "chairs"):
            each = ",\n".join(f"    {json.dumps(k)}: {short(x)}" for k, x in value.items())
            lines.append(f"  {json.dumps(key)}: {{\n{each}\n  }}")
        elif isinstance(value, list) and key in ("shapes", "seats", "floors", "parts"):
            each = ",\n".join(f"    {short(x)}" for x in value)
            lines.append(f"  {json.dumps(key)}: [\n{each}\n  ]")
        else:
            lines.append(f"  {json.dumps(key)}: {short(value)}")
    return "{\n" + ",\n".join(lines) + "\n}\n"
