#!/usr/bin/env python3
"""The Penthouse: the apartment itself is Penthouse.json, written by hand, and this
builds the city round it. Writes build/Penthouse.json.

Avenues go along z and streets along x, on the grid that src/city.glsl in Veron draws
roads and traffic on. Buildings keep to lots of 3 m and storeys of 3.5 m, as that has
windows there. A wall's `style` is which of its eight kinds it is, and by what is left of
that one differs from the next.
"""
import json
import math
import random
from pathlib import Path

from kit import block

HERE = Path(__file__).parent
PITCH, FIRST, WALK = (90, 72), (30, -24), (15, 9)
GROUND, STOREY = -105.0, 3.5
# The sky begins at 1000.
EDGE = 960
MASONRY, CURTAIN, RIBBON, PIERS, BALCONY, FRAME = range(6)
rng = random.Random(8)

world = json.loads((HERE / "Penthouse.json").read_text())
shapes = []
# What each is of: walls, by name and how much light they give back, and all else.
WALLS = {
    "brick-red": [0.235, 0.088, 0.055], "brick-brown": [0.155, 0.088, 0.060], "brick-buff": [0.46, 0.35, 0.23],
    "brick-white": [0.60, 0.58, 0.53], "limestone": [0.56, 0.50, 0.41], "sandstone": [0.44, 0.32, 0.21],
    "granite": [0.25, 0.24, 0.235], "concrete-pale": [0.50, 0.49, 0.46], "precast": [0.38, 0.35, 0.31],
    "white": [0.72, 0.72, 0.70], "bronze-dark": [0.085, 0.060, 0.042], "graphite": [0.085, 0.088, 0.095],
}
GLASS = {
    "glass-blue": [0.30, 0.41, 0.50], "glass-green": [0.29, 0.43, 0.40], "glass-silver": [0.46, 0.49, 0.51],
    "glass-dark": [0.14, 0.17, 0.20], "glass-bronze": [0.34, 0.26, 0.18],
}
PLAIN = {
    "roof-gray": [0.20, 0.20, 0.195], "roof-black": [0.055, 0.055, 0.058], "roof-white": [0.58, 0.58, 0.56], "roof-tan": [0.33, 0.29, 0.23],
    "plant": [0.33, 0.34, 0.34], "plant-dark": [0.11, 0.115, 0.12], "cedar": [0.20, 0.11, 0.06], "pool-tiles": [0.05, 0.40, 0.46],
    "path": [0.42, 0.38, 0.31], "water-dark": [0.03, 0.06, 0.07], "trunk": [0.09, 0.065, 0.045], "yellow-paint": [0.60, 0.40, 0.03],
}
LEAVES = {
    "lawn": ([0.085, 0.145, 0.035], 0.35), "tree-a": ([0.075, 0.150, 0.030], 1.0), "tree-b": ([0.050, 0.110, 0.028], 1.0),
    "tree-c": ([0.125, 0.165, 0.035], 1.0), "hedge": ([0.040, 0.085, 0.022], 1.0),
}
SHINE = {
    "warning": [1.0, 0.05, 0.03], "crown-warm": [0.95, 0.70, 0.42], "crown-cool": [0.62, 0.78, 1.0],
}
made = world["materials"]
for name, tint in {**WALLS, **GLASS}.items():
    made[name] = {"kind": "Tower", "layer": "Print0", "tint": tint}
for name, tint in PLAIN.items():
    made[name] = {"kind": "City", "layer": "Print0", "tint": tint}
for name, (tint, leaves) in LEAVES.items():
    made[name] = {"kind": "City", "layer": "Print0", "sheen": leaves, "tint": tint}
for name, tint in SHINE.items():
    made[name] = {"kind": "Beacon", "tint": tint}
made["mast"] = {"kind": "City", "layer": "Print0", "tint": [0.10, 0.10, 0.10]}
made["streets"] = {"kind": "Streets", "layer": "Print0", "tint": [1.0, 1.0, 1.0]}


# ---- What it is built with ----

def snap(x):
    return 3 * round(x / 3)


def away(x, z):
    return math.hypot(x, z)


def box(of, x0, x1, low, high, z0, z1, top=None, style=None):
    """From one corner to the other, with `low` and `high` over the ground. Its underside
    is never seen."""
    if x1 - x0 < 0.02 or z1 - z0 < 0.02 or high - low < 0.02:
        return
    one = block(of, [round((x0 + x1) / 2, 3), round(GROUND + (low + high) / 2, 3), round((z0 + z1) / 2, 3)], [round(x1 - x0, 3), round(high - low, 3), round(z1 - z0, 3)])
    if top and top != of:
        one["faces"] = [of, of, of, top, of, of]
    if style is not None:
        one["style"] = style
    shapes.append(one)


def looks(kind):
    return round((kind + rng.uniform(0.04, 0.96)) / 8, 4)


def rim(of, x0, x1, high, z0, z1, rise=1.1, thick=0.4, out=0.0):
    """What goes round a roof."""
    x0, x1, z0, z1 = x0 - out, x1 + out, z0 - out, z1 + out
    thick += out
    for a, b, c, d in ((x0, x1, z0, z0 + thick), (x0, x1, z1 - thick, z1), (x0, x0 + thick, z0 + thick, z1 - thick), (x1 - thick, x1, z0 + thick, z1 - thick)):
        box(of, a, b, high - out * 2, high + rise, c, d)


def lathe(of, x, z, low, edges, cols):
    shapes.append(dict(shape="lathe", of=of, at=[round(x, 2), round(GROUND + low, 3), round(z, 2)], edges=edges, cols=cols))


def tank(x, z, high):
    """Of cedar, on legs, for the water of an older house."""
    r = rng.uniform(1.5, 2.0)
    for a in (-1, 1):
        for b in (-1, 1):
            box("mast", x + a * r * 0.62 - 0.1, x + a * r * 0.62 + 0.1, high, high + 2.6, z + b * r * 0.62 - 0.1, z + b * r * 0.62 + 0.1)
    lathe("cedar", x, z, high + 2.6, [[r, 0], [r * 1.01, 1.7], [r * 0.96, 3.4]], 9)
    lathe("roof-black", x, z, high + 6.0, [[r * 1.06, 0], [0.02, 1.25]], 9)


def mast(x, z, high, tall):
    box("mast", x - 0.45, x + 0.45, high, high + tall * 0.45, z - 0.45, z + 0.45)
    box("mast", x - 0.2, x + 0.2, high + tall * 0.45, high + tall, z - 0.2, z + 0.2)
    box("warning", x - 0.4, x + 0.4, high + tall, high + tall + 0.8, z - 0.4, z + 0.4)


def clutter(x0, x1, high, z0, z1, old=False, lush=False):
    """What stands on a roof: where the lift and the stairs end, fans, ducts and tanks."""
    wide, deep = x1 - x0, z1 - z0
    if min(wide, deep) < 7:
        return
    taken = []

    def free(w, d):
        for _ in range(14):
            x, z = rng.uniform(x0 + 1.2, x1 - 1.2 - w), rng.uniform(z0 + 1.2, z1 - 1.2 - d)
            if all(x + w < a - 0.5 or x > b + 0.5 or z + d < c - 0.5 or z > e + 0.5 for a, b, c, e in taken):
                taken.append((x, x + w, z, z + d))
                return x, z
        return None

    w, d = min(wide * 0.45, rng.uniform(4, 8)), min(deep * 0.45, rng.uniform(4, 7))
    if at := free(w, d):
        x, z = at
        house = rng.uniform(2.8, 4.6)
        box("plant" if not old else rng.choice(["brick-brown", "brick-buff"]), x, x + w, high, high + house, z, z + d, "roof-gray", None if not old else looks(6))
        if old and rng.random() < 0.55:
            tank(x + w / 2, z + d / 2, high + house)
    if old and rng.random() < 0.6 and (at := free(4, 4)):
        tank(at[0] + 2, at[1] + 2, high)
    for _ in range(round((2 if old else 3) + wide * deep / (160 if old else 110))):
        w, d, h = rng.uniform(1.6, 3.4), rng.uniform(1.4, 2.4), rng.uniform(1.0, 2.0)
        if at := free(w, d):
            x, z = at
            box("plant", x, x + w, high + 0.25, high + h, z, z + d)
            if away(x, z) < 210:
                # A fan in the top of each.
                lathe("plant-dark", x + w / 2, z + d / 2, high + h, [[min(w, d) * 0.38, 0.03], [0.02, 0.14]], 8)
    if rng.random() < 0.7 and (at := free(wide * 0.5, 0.8)):
        x, z = at
        box("plant", x, x + wide * 0.5, high + 0.3, high + 1.0, z, z + 0.8)
    if lush and (at := free(min(9, wide * 0.5), min(6, deep * 0.5))):
        # Somewhere to sit, with planters round it.
        x, z = at
        w, d = min(9, wide * 0.5), min(6, deep * 0.5)
        box("path", x, x + w, high, high + 0.2, z, z + d)
        box("hedge", x, x + w, high, high + 1.1, z, z + 0.8)
        box("hedge", x, x + 0.8, high, high + 1.1, z + 0.8, z + d)


def roof(of, x0, x1, high, z0, z1, near, old=False, lush=False, cornice=False):
    if near > 420:
        return
    rim(of, x0, x1, high, z0, z1, rise=1.1, out=0.45 if cornice else 0.0)
    if near < 330:
        clutter(x0, x1, high, z0, z1, old, lush)


ROOFS = ["roof-gray", "roof-gray", "roof-black", "roof-white", "roof-tan"]


# ---- Kinds of buildings ----

def prewar(x0, x1, z0, z1, floors, near):
    of = rng.choice(["brick-red", "brick-red", "brick-brown", "brick-buff", "brick-buff", "brick-brown", "limestone", "sandstone", "brick-white"])
    style, top, old = looks(MASONRY), rng.choice(ROOFS), True
    high = floors * STOREY
    if floors > 13 and min(x1 - x0, z1 - z0) >= 18:
        # It steps back from the street as it goes up, as the law had it.
        steps = rng.randint(2, 3)
        main = round(floors * rng.uniform(0.55, 0.7)) * STOREY
        box(of, x0, x1, 0, main, z0, z1, top, style)
        roof(of, x0, x1, main, z0, z1, near + 400 if near > 200 else near + 340, old, cornice=near < 200)
        low = main
        for k in range(steps):
            x0, x1, z0, z1 = x0 + 3, x1 - 3, z0 + 3, z1 - 3
            if min(x1 - x0, z1 - z0) < 9:
                break
            up = high if k == steps - 1 else low + round((high - low) / STOREY * 0.5) * STOREY
            if up - low < STOREY:
                break
            box(of, x0, x1, low, up, z0, z1, top, style)
            low = up
        roof(of, x0, x1, low, z0, z1, near, old)
        return low
    box(of, x0, x1, 0, high, z0, z1, top, style)
    roof(of, x0, x1, high, z0, z1, near, old, lush=rng.random() < 0.3, cornice=rng.random() < 0.6)
    return high


def office(x0, x1, z0, z1, floors, near):
    """Ribbons of windows, or a frame of concrete with glass deep in it."""
    kind = rng.choice([RIBBON, RIBBON, FRAME])
    of = rng.choice(["concrete-pale", "precast", "precast", "granite", "granite", "limestone", "graphite", "bronze-dark", "white"])
    style, top, high = looks(kind), rng.choice(ROOFS), floors * STOREY
    if floors > 16 and min(x1 - x0, z1 - z0) >= 24:
        low = rng.randint(3, 6) * STOREY
        box(of, x0, x1, 0, low, z0, z1, top, style)
        roof(of, x0, x1, low, z0, z1, near, lush=True)
        x0, x1, z0, z1 = x0 + 3, x1 - 6, z0 + 6, z1 - 3
        box(of, x0, x1, low, high, z0, z1, top, style)
    else:
        box(of, x0, x1, 0, high, z0, z1, top, style)
    roof(of, x0, x1, high, z0, z1, near)
    return high


def curtain(x0, x1, z0, z1, floors, near):
    """A tower all of glass, of one or two volumes."""
    of, style, high = rng.choice(list(GLASS)), looks(CURTAIN), floors * STOREY
    low = rng.randint(3, 5) * STOREY
    if min(x1 - x0, z1 - z0) >= 27 and floors > 14:
        box(of, x0, x1, 0, low, z0, z1, "roof-gray", style)
        roof("plant-dark", x0, x1, low, z0, z1, near, lush=True)
        x0, x1, z0, z1 = x0 + 3, x1 - 3, z0 + 3, z1 - 3
    else:
        low = 0
    if floors > 24 and rng.random() < 0.6 and x1 - x0 >= 21:
        # Two slabs that slid past each other.
        mid = snap((x0 + x1) / 2)
        less = round(floors * rng.uniform(0.78, 0.92)) * STOREY
        a, b = (x0, mid), (mid, x1)
        if rng.random() < 0.5:
            a, b = b, a
        box(of, *a, low, high, z0, z1 - 3, "roof-gray", style)
        box(of, *b, low, less, z0 + 3, z1, "roof-gray", style)
        roof("plant-dark", *b, less, z0 + 3, z1, near)
        x0, x1, z1 = *a, z1 - 3
    else:
        box(of, x0, x1, low, high, z0, z1, "roof-gray", style)
    # Louvers round what cools it.
    if near < 700 and min(x1 - x0, z1 - z0) >= 9:
        box("plant-dark", x0 + 1.5, x1 - 1.5, high, high + 5, z0 + 1.5, z1 - 1.5, "roof-black")
        if near < 330:
            clutter(x0 + 1.5, x1 - 1.5, high + 5, z0 + 1.5, z1 - 1.5)
        rim("plant-dark", x0, x1, high, z0, z1, rise=1.4, thick=0.25)
    if floors > 38:
        mast((x0 + x1) / 2, (z0 + z1) / 2, high + 5, rng.uniform(14, 30))
    return high


def deco(x0, x1, z0, z1, floors, near):
    """Piers of limestone that go all the way up, and steps to a point."""
    of, style = rng.choice(["limestone", "limestone", "sandstone", "granite", "brick-buff"]), looks(PIERS)
    high, low = floors * STOREY, 0
    shares = [0.30, 0.62, 0.84, 0.95, 1.0]
    for k, share in enumerate(shares):
        up = round(floors * share) * STOREY
        if up <= low or min(x1 - x0, z1 - z0) < 6:
            continue
        box(of, x0, x1, low, up, z0, z1, "roof-tan", style)
        if near < 420:
            rim(of, x0, x1, up, z0, z1, rise=1.2, thick=0.5)
        if k == 0 and near < 330:
            clutter(x0, x1, up, z0, z0 + 7.5, True)
        low = up
        x0, x1, z0, z1 = x0 + 3, x1 - 3, z0 + 3, z1 - 3
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    if floors > 28:
        box("crown-warm", x0 - 2.9, x1 + 2.9, low - 0.5, low, z0 - 2.9, z1 + 2.9)
        half = max(1.5, min(x1 - x0, z1 - z0) / 2)
        lathe("plant-dark", x, z, low, [[half * 1.3, 0], [half * 0.9, 5], [half * 0.3, 11], [0.3, 17]], 8)
        mast(x, z, low + 16, rng.uniform(12, 22))
    return high


def homes(x0, x1, z0, z1, floors, near):
    """Flats with a balcony to each."""
    of, style = rng.choice(["white", "concrete-pale", "precast", "brick-brown", "brick-red", "graphite"]), looks(BALCONY)
    # Its bays are of 6 m.
    x0, x1, z0, z1 = 6 * math.ceil(x0 / 6), 6 * math.floor(x1 / 6), 6 * math.ceil(z0 / 6), 6 * math.floor(z1 / 6)
    if x1 - x0 < 12 or z1 - z0 < 12:
        return 0
    high = floors * STOREY
    box(of, x0, x1, 0, high, z0, z1, rng.choice(ROOFS), style)
    if near < 260:
        # Those on its two sides toward us stand out from it.
        for k in range(2, floors):
            y = k * STOREY
            z, s = (z1, 1) if z1 < 0 else (z0, -1)
            for a in range(int(x0), int(x1), 6):
                if (a // 6 + k * (1 if style * 800 % 1 < 0.5 else 0)) % 2 == 0:
                    box("white" if of != "white" else "concrete-pale", a + 0.5, a + 5.5, y - 0.12, y + 0.12, min(z, z + s * 1.5), max(z, z + s * 1.5))
                    box("glass-silver", a + 0.5, a + 5.5, y + 0.12, y + 1.1, min(z + s * 1.42, z + s * 1.5), max(z + s * 1.42, z + s * 1.5), style=looks(7))
    roof(of, x0, x1, high, z0, z1, near, lush=True)
    if rng.random() < 0.3 and near < 420 and z1 - z0 > 15:
        box("path", x0 + 1, x1 - 1, high, high + 0.3, z0 + 1, z0 + 7)
        box("pool-tiles", x0 + 2.5, min(x1 - 2.5, x0 + 13), high + 0.3, high + 0.34, z0 + 2, z0 + 5.5)
    return high


# ---- Trees ----

def tree(x, z, high=0.0, size=1.0):
    near = away(x, z)
    r, tall = size * rng.uniform(1.9, 2.9), size * rng.uniform(5.2, 7.6)
    of = rng.choice(["tree-a", "tree-a", "tree-b", "tree-c"])
    if near < 170:
        box("trunk", x - 0.13, x + 0.13, high, high + tall * 0.4, z - 0.13, z + 0.13)
        edges, cols = [[r * 0.25, tall * 0.28], [r * 0.9, tall * 0.42], [r, tall * 0.62], [r * 0.72, tall * 0.86], [r * 0.05, tall]], 8
    elif near < 300:
        edges, cols = [[r * 0.4, tall * 0.25], [r, tall * 0.5], [r * 0.75, tall * 0.85], [r * 0.05, tall]], 6
    else:
        edges, cols = [[r * 0.8, tall * 0.25], [r * 0.9, tall * 0.7], [r * 0.05, tall]], 5
    lathe(of, x, z, high, [[round(a, 2), round(b, 2)] for a, b in edges], cols)
    if near < 150:
        # No crown is one ball.
        turn = rng.uniform(0, 6.28)
        for k in range(3):
            a, b = turn + k * 2.1, rng.uniform(0.5, 0.68)
            lathe(of, x + math.cos(a) * r * 0.62, z + math.sin(a) * r * 0.62, high + tall * rng.uniform(0.16, 0.34), [[round(u * b, 2), round(v * b, 2)] for u, v in edges[1:]], 6)


def avenues():
    """Along the walks, but not at the crossings."""
    for i in range(-6, 7):
        for j in range(-7, 7):
            x, z = FIRST[0] + PITCH[0] * i, FIRST[1] + PITCH[1] * j
            for s in (-1, 1):
                for k in range(6):
                    a = x + s * 12.1, z + 15 + k * 8.4 + rng.uniform(-0.8, 0.8)
                    if away(*a) < 400 and rng.random() < 0.72:
                        tree(*a)
                for k in range(6):
                    a = x + 21 + k * 9.6 + rng.uniform(-0.8, 0.8), z + s * 6.9
                    if away(*a) < 330 and rng.random() < 0.55:
                        tree(*a, size=0.85)


def garden(x0, x1, z0, z1):
    """A square with a fountain, and paths to it from its corners."""
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    box("path", x0 - 1.5, x1 + 1.5, 0, 0.12, z0 - 1.5, z1 + 1.5)
    for a, b, c, d in ((x0, x - 11, z0, z - 2.5), (x + 11, x1, z0, z - 2.5), (x0, x - 11, z + 2.5, z1), (x + 11, x1, z + 2.5, z1), (x - 8, x - 2, z0, z - 11), (x + 2, x + 8, z0, z - 11), (x - 8, x - 2, z + 11, z1), (x + 2, x + 8, z + 11, z1)):
        box("lawn", a, b, 0, 0.35, c, d)
        for _ in range(round((b - a) * (d - c) / 42)):
            tree(rng.uniform(a + 1, b - 1), rng.uniform(c + 1, d - 1), 0.3, rng.uniform(0.95, 1.5))
        box("hedge", a, b, 0.3, 1.1, c, c + 0.7)
    lathe("limestone", x, z, 0, [[6.6, 0], [6.6, 0.75], [6.0, 0.75], [6.0, 0.4]], 24)
    lathe("water-dark", x, z, 0.45, [[6.0, 0], [0.02, 0.01]], 24)
    lathe("limestone", x, z, 0.4, [[0.9, 0], [0.5, 1.6], [2.0, 2.2], [0.02, 2.3]], 12)


# ---- The plan ----

def height(x, z):
    """How many storeys are usual there. Downtown is ahead and to the left, and there is
    another middle to the right of it."""
    a = math.exp(-((x + 150) ** 2 + (z + 400) ** 2) / 210**2)
    b = math.exp(-((x - 350) ** 2 + (z + 190) ** 2) / 130**2)
    c = math.exp(-((x + 420) ** 2 + (z - 120) ** 2) / 150**2)
    return 8 + 30 * a + 22 * b + 14 * c


def allowed(x0, x1, z0, z1):
    """No higher than leaves a view from up here, and the sun where it sets."""
    near = math.hypot(max(x0, -x1, 0), max(z0, -z1, 0))
    most = 62
    if near < 40:
        most = 17
    elif near < 90:
        most = 24
    elif near < 160:
        most = 33
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1), ((x0 + x1) / 2, (z0 + z1) / 2)):
        if abs(math.atan2(x, -z) - math.atan2(-0.72, 1.0)) < 0.15:
            most = min(most, int((105 + 0.085 * away(x, z)) / STOREY))
    return most


def lots(x0, x1, z0, z1, near):
    """A block as it was sold: some whole, most in two rows back to back."""
    wide = x1 - x0
    if rng.random() < (0.10 if near < 250 else 0.16):
        return [(x0, x1, z0, z1)]
    out = []
    for c, d in ((z0, z0 + 27), (z0 + 27, z1)):
        x = x0
        while x < x1:
            left = x1 - x
            w = rng.choice([15, 18, 18, 21, 24, 30] if near < 600 else [24, 30, 30, 36])
            w = left if left - w < 15 else w
            out.append((x, x + w, c, d))
            x += w
    return out


def build(lot, near):
    x0, x1, z0, z1 = lot
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    usual, most = height(x, z), allowed(*lot)
    floors = max(4, min(most, round(usual * math.exp(rng.gauss(0, 0.42)))))
    wide = min(x1 - x0, z1 - z0)
    # What is thin is not tall.
    floors = min(floors, int(wide * 1.5)) if wide < 27 else floors
    if wide < 27 and floors < 20 and rng.random() < 0.35:
        # A yard behind it.
        z0, z1 = (z0, z1 - 6) if z < (z0 + z1) / 2 + 1 and rng.random() < 0.5 else (z0, z1)
    roll = rng.random()
    if floors < 14:
        make = prewar if roll < 0.66 else homes if roll < 0.80 else office
    elif floors < 26:
        make = prewar if roll < 0.30 else office if roll < 0.56 else homes if roll < 0.78 else curtain if roll < 0.93 else deco
    else:
        make = curtain if roll < 0.52 else deco if roll < 0.74 else office if roll < 0.88 else homes
    make(x0, x1, z0, z1, floors, near)


def landmark(x0, x1, z0, z1):
    """The one all others are told from: of glass, that steps in as it turns to a point."""
    style, of, low = looks(CURTAIN), "glass-blue", 0
    box("limestone", x0, x1, 0, 14, z0, z1, "roof-gray", looks(FRAME))
    x, z, half = snap((x0 + x1) / 2), snap((z0 + z1) / 2), 18
    low = 14
    for up in (91, 140, 178.5, 203, 220.5):
        box(of, x - half, x + half, low, up, z - half, z + half, "roof-gray", style)
        box("crown-cool", x - half - 0.1, x + half + 0.1, up - 0.35, up, z - half - 0.1, z + half + 0.1)
        low, half = up, half - 3
    mast(x, z, low, 42)


OWN, SQUARE, LANDMARK = (-1, 0), (-2, -1), (-3, -6)
for i in range(-11, 11):
    for j in range(-14, 14):
        x0, z0 = FIRST[0] + PITCH[0] * i + WALK[0], FIRST[1] + PITCH[1] * j + WALK[1]
        x1, z1 = x0 + PITCH[0] - 2 * WALK[0], z0 + PITCH[1] - 2 * WALK[1]
        if max(abs(x0), abs(x1)) > EDGE or max(abs(z0), abs(z1)) > EDGE:
            continue
        near = math.hypot(max(x0, -x1, 0), max(z0, -z1, 0))
        if (i, j) == SQUARE:
            garden(x0, x1, z0, z1)
        elif (i, j) == LANDMARK:
            landmark(x0, x1, z0, z1)
        elif (i, j) == OWN:
            # The house this is on top of, and what shares its block.
            own = looks(CURTAIN)
            box("glass-dark", -6, 6, 0, 103.7, -3, 9, "roof-gray", own)
            box("limestone", -12, 15, 0, 21, -15, 15, "roof-gray", looks(FRAME))
            roof("limestone", -12, 15, 21, -15, -3, 0, lush=True)
            prewar(x0, -27, -15, 12, 12, 30)
            prewar(-27, -12, -15, 12, 8, 20)
            homes(x0, -18, 15, 39, 15, 40)
            office(-15, 15, 18, 39, 11, 20)
        else:
            for lot in lots(x0, x1, z0, z1, near):
                build(lot, near)
avenues()

shapes.append(block("streets", [0.0, GROUND - 0.5, 0.0], [1990.0, 1.0, 1990.0]))
world["shapes"] += shapes
out = HERE / "build"
out.mkdir(exist_ok=True)
(out / "Penthouse.json").write_text(json.dumps(world, separators=(",", ":")))
print(len(shapes), "pieces of city")
