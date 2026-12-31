"""Sweep the standing player's centre line through the visible mesh, independently of the walk mask."""

from plan import *

load(xyz(p))
info = json.load(open("world.json"))
fails = []
for line in Path("routes.txt").read_text().splitlines():
    name, *path = line.split()
    nodes = np.asarray(path, float).reshape(-1, 2)
    v = np.concatenate(
        [
            np.linspace(a, b, int(np.linalg.norm(b - a) / 0.045) + 2)[:-1]
            for a, b in zip(nodes, nodes[1:])
        ]
    )
    y = np.zeros(len(v))
    for f in info["floors"]:
        a, b = np.array(f["area"])
        y[np.all((v >= a) & (v <= b), axis=1)] = f["height"]
    # The player's head, shoulders and belt all need an open route.
    for delta in (1.6, 1.16, 0.78):
        q = np.c_[v[:, 0], y + delta, v[:, 1]]
        j, r = cast(q[:-1], np.diff(q, axis=0))
        b = (j >= 0) & (r[:, 2] < 1.001)
        if b.any():
            loc = (q[:-1][b] / S + [0, -2.5, 1300]).round(1).tolist()
            print(name, delta, len(loc), loc[:5], set(m[j[b]].tolist()))
            fails.append(name)
print("Routes intersecting visible geometry", sorted(set(fails)))
assert len(fails) == 0
