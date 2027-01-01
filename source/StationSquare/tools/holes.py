"""Look every way from everywhere one can stand, and say what is wrong with what is seen.

back: a surface seen from behind. It isn't drawn, so one looks through it.
flicker: two surfaces so close together that they take turns being in front.
alike: the same, of one material and flat, where only the light on them differs.
void: a look that leaves the world below the horizon.
loose: something that touches nothing which stands on the ground.

Each is counted by the lines that built it, with a place to go and see it:
where the eyes are, and what they look at, as `render.sh` has them."""

import collections
import sys
import traceback

import base
from base import *

made, sizes = [], []
plain = base.add


def add(p, t, m, tag=0):
    plain(p, t, m, tag)
    lines = [
        Path(f.filename).stem + ":" + str(f.lineno)
        for f in traceback.extract_stack(limit=10)[:-1]
        if Path(f.filename).stem not in ("base", "holes")
    ]
    made.append(" < ".join(lines[::-1][:3]))
    sizes.append(len(p))


# Before the others take it from there.
base.add = add
import bay

RAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 400
EACH = int(sys.argv[2]) if len(sys.argv) > 2 else 40


def places():
    """Where one can stand, with eyes that are up, seated and low."""
    Z, X = np.mgrid[161:2150:2, -729:1120:2]
    allowed = np.asarray(Image.open("allowed.png")) > 0
    for (a, b), (c, d) in solids:
        allowed &= ~((X > a) & (X < c) & (Z > b) & (Z < d))
    for row in seats:
        for x, z in row["at"]:
            allowed &= np.maximum(abs(X - x / S), abs(Z - z / S - 1300)) > 7
    # Only what one can walk to from the plaza.
    part = ndi.label(allowed)[0]
    allowed = part == part[(1495 - 160) // 2, (249 + 730) // 2]
    allowed &= (X // 2 % 5 == 0) & (Z // 2 % 5 == 0)
    q = np.stack([X[allowed], np.full(allowed.sum(), 100), Z[allowed]], 1)
    i, r = cast(q, np.broadcast_to([0, -1, 0], q.shape))
    q = q[i >= 0] - [0, 1, 0] * r[i >= 0, 2:]
    return np.concatenate([q + [0, h / S, 0] for h in (1.65, 1.05, 0.5)])


def looks(p, m, own, eyes):
    n = norm(p)
    both = np.isin(m, BOTH)
    rng = np.random.default_rng(5)
    found = {k: {} for k in ("back", "flicker", "alike", "void")}
    count = collections.Counter()
    total = 0

    def tell(kind, keys, o, at, far):
        for k, a, b, d in zip(keys, o, at, far):
            count[kind, k] += 1
            if k not in found[kind] or d < found[kind][k][2]:
                found[kind][k] = a, b, d

    for part in np.array_split(eyes, max(1, len(eyes) * RAYS // 2_000_000)):
        o = np.repeat(part, RAYS, 0)
        v = rng.normal(size=o.shape) * [1, 0.7, 1]
        v /= np.linalg.norm(v, axis=1)[:, None]
        i, r = cast(o, v)
        d = r[:, 2].astype(float)
        total += len(o)
        sky = (i < 0) | (m[i] == ":sky")
        b = sky & (v[:, 1] < -0.004)
        tell(
            "void",
            ["%.0f %.0f" % tuple(q) for q in np.round(o[b][:, [0, 2]] / 100) * 100],
            o[b],
            (o + v * 400)[b],
            v[b, 1],
        )
        o, v, i, d = o[~sky], v[~sky], i[~sky], d[~sky]
        at = o + v * d[:, None]
        # What is right behind it?
        j, r2 = cast(o + v * (d + 0.002 + d * 2e-6)[:, None], v)
        d2 = r2[:, 2] + 0.003 + d * 2e-6
        face = (n[i] * v).sum(1)
        face2 = (n[j] * v).sum(1)
        there = (j >= 0) & (own[i] != own[j])
        shown = (face < 0) | both[i]
        shown2 = there & ((face2 < 0) | both[j])
        b = ~shown & ~(shown2 & (d2 < 0.01))
        tell("back", [made[k] + "  " + str(x) for k, x in zip(own[i[b]], m[i[b]])], o[b], at[b], d[b])
        gap = abs(face) * d2 * S
        level = abs(n[i]).max(1) > 0.9999
        b = shown & shown2 & (gap < 0.0015 + 2e-6 * (d * S) ** 2)
        b &= abs((n[i] * n[j]).sum(1)) > 0.995
        alike = (m[i] == m[j]) & level
        keys = [
            " / ".join(sorted([made[x] + "  " + str(m[a]), made[y] + "  " + str(m[c])]))
            for x, y, a, c in zip(own[i[b]], own[j[b]], i[b], j[b])
        ]
        for kind, k in [("flicker", ~alike[b]), ("alike", alike[b])]:
            tell(kind, [x for x, y in zip(keys, k) if y], o[b][k], at[b][k], d[b][k])
    return found, count, total


def loose(p, m, own):
    """Follow what touches what, from edge to face."""
    a = p.reshape(-1, 3)
    b = np.roll(p, -1, 1).reshape(-1, 3)
    who = np.repeat(own, 3)
    v = b - a
    far = np.linalg.norm(v, axis=1)
    k = far > 1e-4
    a, v, far, who = a[k], v[k] / far[k, None], far[k], who[k]
    o = a - v * 0.13
    far = far + 0.26
    links = [np.empty((0, 2), int)]
    while len(o):
        i, r = cast(o, v)
        k = (i >= 0) & (r[:, 2] < far)
        o, v, far, who, i, d = o[k], v[k], far[k], who[k], i[k], r[k, 2]
        links.append(np.unique(np.c_[who, own[i]], axis=0))
        o = o + v * (d + 0.004)[:, None]
        far = far - d - 0.004
    # What shares a corner holds together as well.
    spot = np.unique(np.rint(p.reshape(-1, 3) * 50).astype(int), axis=0, return_inverse=True)[1]
    order = np.argsort(spot.ravel(), kind="stable")
    same = np.diff(spot.ravel()[order]) == 0
    who = np.repeat(own, 3)[order]
    links.append(np.c_[who[:-1][same], who[1:][same]])
    links = np.concatenate(links)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    N = len(made)
    _, part = connected_components(
        coo_matrix((np.ones(len(links)), links.T), shape=(N, N)), directed=False
    )
    main = np.bincount(part).argmax()
    places = collections.defaultdict(list)
    middle = np.stack(
        [np.bincount(own, p.mean(1)[:, k], N) for k in range(3)], 1
    ) / np.maximum(1, np.bincount(own, minlength=N))[:, None]
    for k in np.unique(own):
        if part[k] != main:
            places[made[k]].append(middle[k])
    return places


if __name__ == "__main__":
    p, t, m, g, _ = bay.city()
    # As city() leaves some out.
    q, _, mats, tags = [np.concatenate(x) for x in zip(*geometry)]
    own = np.repeat(np.arange(len(sizes)), sizes)
    keep = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 0.001
    keep &= ~((mats == "pooltile") & (tags == 100))
    own = own[keep]
    assert len(own) == len(p)
    stand = np.isin(g, [100, 101, 102, 105, 110, 111, 773, 774]) & (norm(p)[:, 1] > 0.72)
    load(p[stand])
    eyes = places()
    load(p)
    found, count, total = looks(p, m, own, eyes)
    f = lambda q: " ".join("%.0f" % x for x in q)
    for kind in found:
        mine = [(c, k) for (a, k), c in count.items() if a == kind]
        print(f"{kind}: {100 * sum(c for c, _ in mine) / total:.4f}% of {total} looks, {len(mine)} kinds")
        for c, k in sorted(mine, reverse=True)[:EACH]:
            a, b, d = found[kind][k]
            print(f"  {c:6} {k}   from {f(a)} at {f(b)}, {d * S:.1f} m")
    load(p[m != ":sky"])
    own = own[m != ":sky"]
    p, m = p[m != ":sky"], m[m != ":sky"]
    places = loose(p, m, own)
    print(f"loose: {sum(map(len, places.values()))} pieces, {len(places)} kinds")
    for k, v in sorted(places.items(), key=lambda x: -len(x[1]))[: EACH * 2]:
        print(f"  {len(v):6} {k}   at {'; '.join(f(x) for x in v[:3])}")
