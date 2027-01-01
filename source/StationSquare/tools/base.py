import numpy as np, os, collections, pickle, ctypes as ct, json, math, struct, gzip, sys, cv2
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from math import sin, cos, pi
from scipy import ndimage as ndi

out = Path("baked")
out.mkdir(exist_ok=True)
lib = ct.CDLL("./trace.so")


# What is drawn from both sides. All else is only there from its front.
BOTH = [
    ":sky",
    "lime",
    "laurel",
    ":leaves",
    "skylight",
    "wine",
    "scarlet",
    "lemon",
    "saffron",
    "bottle",
    "ochre",
    ":teal",
    "patina",
    "ocean",
    "sand",
    "copper",
    ":brass",
]


def ptr(a):
    return ct.c_void_p(a.ctypes.data)


def load(p):
    p = np.ascontiguousarray(p, np.float32)
    lib.load(len(p), ptr(p))


def cast(o, v):
    o = np.ascontiguousarray(np.broadcast_to(o, v.shape), np.float32)
    v = np.ascontiguousarray(v, np.float32)
    i = np.empty(v.shape[:-1], np.int32)
    uv = np.empty(v.shape, np.float32)
    lib.cast(i.size, ptr(o), ptr(v), ptr(i), ptr(uv))
    return i, uv


def norm(p):
    a = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    return a / np.maximum(np.linalg.norm(a, axis=1)[:, None], 1e-9)


S = 0.09


def xyz(p):
    return np.round((np.array(p) - [0, -2.5, 1300]) * S, 5)


def xz(p):
    return np.round((np.array(p) - [0, 1300]) * S, 5)


def rot(u):
    return np.array([[cos(u), 0, sin(u)], [0, 1, 0], [-sin(u), 0, cos(u)]])


ang = -math.atan(0.5)
# At the upper end of the station steps.
st = np.array([28, 26, 1386])
parts = []
geometry = []
lights = []
solids = []
seats = []
signs = {}
sources = []


def add(p, t, m, tag=0):
    p = np.array(p, float)
    t = np.array(t, float)
    geometry.append((p, t, np.broadcast_to(m, len(p)), np.broadcast_to(tag, len(p))))


def quad(c, u, v, m, repeat=(1, 1), tag=0, shift=(0, 0)):
    c = np.array(c)
    u = np.array(u) * 0.5
    v = np.array(v) * 0.5
    q = [c - u - v, c + u - v, c + u + v, c - u + v]
    k = [[0, 1, 2], [0, 2, 3]]
    add(
        np.array(q)[k],
        (np.array([[0, 1], [1, 1], [1, 0], [0, 0]]) * repeat + shift)[k],
        m,
        tag,
    )


def block(c, size, m, yaw=0, tag=0):
    w, h, d = np.diag(size) @ rot(yaw)
    for a, b, z in [(w, h, d), (d, h, -w), (w, -d, h)]:
        for side in [-1, 1]:
            quad(c + z * side / 2, a * side, b, m, tag=tag)


def post(c, rings, m, cols=12, lids=True):
    # Ordered pairs of height and radius. An end that isn't a point has a lid.
    if lids and rings[0][1]:
        rings = [(rings[0][0], 0), *rings]
    if lids and rings[-1][1]:
        rings = [*rings, (rings[-1][0], 0)]
    a = np.arange(cols + 1) * 2 * pi / cols
    q = (
        np.array(
            [
                np.stack([np.cos(a) * r, np.full_like(a, h), np.sin(a) * r], 1)
                for h, r in rings
            ]
        )
        + c
    )
    f = np.arange((len(rings) - 1) * (cols + 1)).reshape(-1, cols + 1)[:, :-1].flatten()
    ind = (
        f[:, None, None] + np.array([[0, cols + 1, 1], [1, cols + 1, cols + 2]])
    ).reshape(-1, 3)
    add(
        q.reshape(-1, 3)[ind],
        np.broadcast_to([[0, 0], [0, 1], [1, 0]], (len(ind), 3, 2)),
        m,
    )


def lamp(c, color, power):
    lights.append([*xyz(c), *color, power])


def wall(x, z, w, d):
    solids.append([[x - w / 2, z - d / 2], [x + w / 2, z + d / 2]])


def gather():
    p, t, m, g = [np.concatenate(q) for q in zip(*geometry)]
    b = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 0.001
    return p[b], t[b], m[b], g[b], round_normals(p, geometry)[b]


def round_normals(p, pieces):
    """What was added as one piece is round where its faces meet at less than 50 degrees."""
    a = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n = a / np.maximum(np.linalg.norm(a, axis=1)[:, None], 1e-9)
    own = np.repeat(np.arange(len(pieces)), [len(q[0]) for q in pieces])
    key = np.c_[np.repeat(own, 3), np.rint(p.reshape(-1, 3) * 100)].astype(int)
    _, spot, size = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    spot = spot.ravel()
    order = np.argsort(spot, kind="stable")
    start = np.r_[0, np.cumsum(size)[:-1]]
    out = np.repeat(n, 3, 0)
    for k in np.unique(size[size > 1]):
        ids = order[start[size == k][:, None] + np.arange(k)]
        for ids in np.array_split(ids, 1 + len(ids) * k * k // 4_000_000):
            A, N = a[ids // 3], n[ids // 3]
            near = (N @ N.transpose(0, 2, 1)) > 0.64
            out[ids] = near @ A
    out /= np.maximum(np.linalg.norm(out, axis=1)[:, None], 1e-9)
    return out.reshape(-1, 3, 3)


def beam(a, b, r, m, cols=8, lids=True):
    a = np.array(a)
    b = np.array(b)
    k = b - a
    k = k / np.linalg.norm(k)
    u = np.cross(k, [0, 1, 0] if abs(k[1]) < 0.88 else [0, 0, 1])
    u /= np.linalg.norm(u)
    v = np.cross(k, u)
    t = np.arange(cols + 1) * 2 * pi / cols
    ring = (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v) * r
    pts = np.concatenate([ring + a, ring + b])
    indices = (
        np.arange(cols)[:, None, None]
        + np.array([[0, 1, cols + 1], [1, cols + 2, cols + 1]])
    ).reshape(-1, 3)
    tex = np.array([[0, 0], [0.25, 0], [0, 1], [0.25, 1]])[[[0, 1, 2], [1, 3, 2]]]
    add(pts[indices], np.tile(tex, (cols, 1, 1)), m)
    if lids:
        i = np.arange(1, cols - 1)
        fan = np.stack([0 * i, i, i + 1], 1)
        fan = np.concatenate([fan[:, ::-1], fan + cols + 1])
        flat = np.stack([np.cos(t), np.sin(t)], 1) * 0.12 + 0.12
        add(pts[fan], np.tile(flat, (2, 1))[fan], m)


laid = []


def floor(x0, z0, x1, z1, y=0, m="paving", tag=100):
    # Where paving of one kind is laid over some at nearly the same height, only
    # what is new of it is laid.
    for a, b, c, d, h, kind in laid:
        x, z, u, v = max(x0, a), max(z0, b), min(x1, c), min(z1, d)
        if kind == (m, tag) and abs(h - y) < 0.07 and x < u and z < v:
            for q in [(x0, z0, x1, z), (x0, v, x1, z1), (x0, z, x, v), (u, z, x1, v)]:
                if q[2] - q[0] > 1e-6 and q[3] - q[1] > 1e-6:
                    floor(*q, y, m, tag)
            return
    laid.append((x0, z0, x1, z1, y, (m, tag)))
    quad(
        [(x0 + x1) / 2, y, (z0 + z1) / 2], [x1 - x0, 0, 0], [0, 0, z0 - z1], m, tag=tag
    )


def barrier(a, b, width=1.6):
    a = np.array(a)
    b = np.array(b)
    n = max(1, math.ceil(min(abs(b - a)) / 2))
    for v in (np.arange(n) + 0.5) / n:
        x, z = a + (b - a) * v
        w, d = abs(b - a) / n + width
        wall(x, z, w, d)


class Frame:
    def __init__(self, c, a=0):
        self.a = a
        self.o = np.array(c)
        self.R = rot(a)

    def __call__(self, x, y, z):
        return self.o + np.array([x, y, z]) @ self.R

    def box(self, x, y, z, w, h, d, m, tag=0):
        block(self(x, y, z), [w, h, d], m, self.a, tag)

    def face(self, x, y, z, w, h, m, repeat=(1, 1), quarter=0):
        # A quarter is one of the four pictures in a print.
        shift = np.array([quarter % 2, quarter // 2]) * 0.5
        quad(self(x, y, z), [w, 0, 0] @ self.R, [0, h, 0], m, repeat, shift=shift)

    def floor(self, x, y, z, w, d, m="paving", tag=100):
        quad(self(x, y, z), [w, 0, 0] @ self.R, [0, 0, -d] @ self.R, m, tag=tag)

    def fence(self, x, z, b, d, w=1.6):
        barrier(self(x, 0, z)[[0, 2]], self(b, 0, d)[[0, 2]], w)

    def rod(self, a, b, r, m, cols=8, lids=True):
        beam(self(*a), self(*b), r, m, cols, lids)

    def text(self, x, y, z, w, h, text, style=0):
        key = "@" + text
        signs[key] = (text, style, w / h)
        self.face(x, y, z, w, h, key)

    def pane(self, x, y, z, r, rise, below, m):
        # Glass that fills an arch and goes on under it.
        t = np.linspace(0, pi, 13)
        pts = [(-r, -below), (r, -below), *[(cos(a) * r, sin(a) * r * rise) for a in t]]
        pts = np.array([self(x + u, y + v, z) for u, v in pts])
        i = np.arange(1, len(pts) - 1)
        f = np.stack([0 * i, i, i + 1], 1)
        add(pts[f], np.tile([[0, 0], [1, 0], [1, 1]], (len(f), 1, 1)), m)

    def arch(self, x, y, z, r, width, m, steps=24, rise=1, depth=0):
        # With a depth it goes back to what it stands on.
        if depth:
            t = np.linspace(0, pi, steps + 1)
            for rad, s in [(r, -1), (r + width, 1)]:
                q = [(x + cos(a) * rad, y + sin(a) * rad * rise) for a in t]
                for (a, b), (c, d) in zip(q, q[1:]):
                    quad(
                        self((a + c) / 2, (b + d) / 2, z - depth / 2),
                        [(a - c) * s, (b - d) * s, 0] @ self.R,
                        [0, 0, -depth] @ self.R,
                        m,
                    )
            for s in [-1, 1]:
                quad(
                    self(x + s * (r + width / 2), y, z - depth / 2),
                    [width, 0, 0] @ self.R,
                    [0, 0, depth] @ self.R,
                    m,
                )
        t = np.linspace(0, pi, steps + 1)
        for j in range(steps):
            pts = [
                self(x + cos(t[k]) * rad, y + sin(t[k]) * rad * rise, z)
                for k, rad in [(j, r), (j, r + width), (j + 1, r + width), (j + 1, r)]
            ]
            f = [[0, 1, 2], [0, 2, 3]]
            add(np.array(pts)[f], np.array([[0, 1], [1, 1], [1, 0], [0, 0]])[f], m)


def raised(F, x, y, z, w, h, word, depth, mat, side):
    """Cast metal letters with separate faces and edge returns."""
    import mapbox_earcut

    font = ImageFont.truetype("/usr/share/fonts/noto/NotoSans-Bold.ttf", 188)
    image = Image.new("L", (int(font.getlength(word)) + 20, 300))
    ImageDraw.Draw(image).text((8, 4), word, font=font, fill=255)
    image = image.crop(image.getbbox())
    outlines, tree = cv2.findContours(
        (np.array(image) > 127).astype("uint8"), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE
    )
    for i, (_, _, _, parent) in enumerate(tree[0]):
        if parent != -1:
            continue
        rings = []
        for j in [i, *np.where(tree[0, :, 3] == i)[0]]:
            path = cv2.approxPolyDP(outlines[j], 0.93, True)[:, 0, :]
            points = (path / np.array(image.size) - 0.5) * [w, -h]
            rings.append(points)
            for a, b in zip(points, np.roll(points, 1, axis=0)):
                center = (a + b) * 0.5
                quad(
                    F(x + center[0], y + center[1], z + depth * 0.5),
                    [*(a - b), 0] @ F.R,
                    [0, 0, depth] @ F.R,
                    side,
                )
        points = np.concatenate(rings)
        ends = np.cumsum([len(r) for r in rings], dtype=np.uint32)
        ids = mapbox_earcut.triangulate_float64(points, ends).reshape(-1, 3)
        a = np.array([F(x + u, y + v, z + depth) for u, v in points])[ids]
        add(a, np.tile([[0, 0], [1, 0], [1, 1]], (len(ids), 1, 1)), mat)
