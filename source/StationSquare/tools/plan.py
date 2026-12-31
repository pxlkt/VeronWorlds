from furniture import *

p, t, m, g, rows, walls, _, _ = pickle.load(open("scene.pkl", "rb"))
n = norm(p)
step = 2
Z, X = np.mgrid[160 + 1 : 2150 : step, -730 + 1 : 1120 : step]


def at(x, z):
    return (int((z - 160) // step), int((x + 730) // step))


def rect(x, z, b, d):
    return (X >= x) & (Z >= z) & (X < b) & (Z < d)


def coords(x, z):
    return [int((x + 730) // step), int((z - 160) // step)]


def boxes(grid, skip):
    # Run-length strips, merging repeated scans into rectangles.
    active = {}
    for y, line in enumerate(grid):
        starts = np.r_[0, np.flatnonzero(np.diff(line) != 0) + 1, len(line)]
        nxt = {}
        for l, r in zip(starts, starts[1:]):
            k = line[l]
            if k != skip:
                key = (l, r, k)
                nxt[key] = active.pop(key, y)
        for (l, r, k), start in active.items():
            yield [l, start, r, y, k]
        active = nxt
    for (l, r, k), start in active.items():
        yield [l, start, r, len(grid), k]


def converted(l, r):
    return xz(np.array([l, r]) * 2 + [-730, 160])


def plain(obj):
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, np.generic):
        return obj.item()
    raise ValueError(type(obj))


def world():
    select = (n[:, 1] > 0.72) & np.isin(g, [100, 101, 102, 105, 110, 111, 773, 774])
    load(p[select])
    ix, u = cast(
        np.stack([X, 0 * X + 100, Z], 2), np.broadcast_to([0, -1, 0], (*X.shape, 3))
    )
    h = np.round(100 - u[:, :, 2], 1)
    valid = ix >= 0
    # Remove the edge of the concourse where the steps are the only way down.
    for axis in [0, 1]:
        edges = (abs(np.diff(h, axis=axis)) > 7) & (
            np.diff(valid.astype(int), axis=axis) == 0
        )
        if axis == 0:
            valid[:-1] &= ~edges
        else:
            valid[:, :-1] &= ~edges
    valid[rect(-445, 1867, -235, 1974)] = True
    # Sidewalls, door jambs and dead ends.
    valid[rect(381, 1755, 387, 1787)] = False
    valid[rect(926, 1755, 935, 1787)] = False

    valid[rect(-426, 1785, -406, 1794)] = False
    valid[rect(-348, 1785, -234, 1794)] = False
    valid[rect(997, 884, 1053, 890)] = False
    # Resolve overhangs, trim, raised platforms and the bottom edges of screens.
    # Cast vertically through the occupied body volume and across thin walls.
    load(p[~np.isin(g, [780, 782])])
    walkers = np.stack([X[valid], h[valid], Z[valid]], 1)
    hits = np.zeros(len(walkers), bool)
    for start, delta in [
        ([0, 4, 0], [0, 14.2, 0]),
        ([-1.1, 12, 0], [2.2, 0, 0]),
        ([0, 12, -1.1], [0, 0, 2.2]),
    ]:
        ids, uv = cast(walkers + start, np.broadcast_to(delta, walkers.shape))
        hits |= (ids >= 0) & (uv[:, 2] <= 1)
    valid[valid] = ~hits
    print("Removed obstructed grid samples", hits.sum())
    floors = [dict(area=[[-100, -110], [110, 100]], height=0.225, tread="Tile")]
    for l, b, r, d, y in boxes(np.where(valid, np.round(h * 2) / 2, 0), 0):
        area = converted([l, b], [r, d])
        floors.append(
            dict(
                area=area,
                height=round((float(y) + 2.5) * S, 5),
                tread="Boards" if y < -150 else "Tile",
            )
        )
    obstacles = [xz(k) for k in walls]
    for l, b, r, d, _ in boxes(~valid, False):
        obstacles.append(converted([l, b], [r, d]))
    # Connected streets form the outline. Use the inner walls for the islands.
    curves = cv2.findContours(
        valid.astype("uint8"), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE
    )[0]
    outlines = []
    for c in sorted(curves, key=cv2.contourArea, reverse=True):
        if cv2.contourArea(c) < 95:
            continue
        q = cv2.approxPolyDP(c, 3, True)[:, 0, :]
        outlines.append(xz(q * 2 + [-729, 161]))
    inside = [[a, b] for q in outlines[1:] for a, b in zip(q, np.roll(q, 1, axis=0))]
    parts = []
    for i, (x, y, z, w, a) in enumerate(screens):
        facing = rot(a)
        s = dict(
            center=xyz([x, y, z]), angles=[a, 0, 0], half=[w * S / 2, w * S * 9 / 32]
        )
        stage = xz(
            (
                np.array([x, 0, z])
                + np.array(
                    [[-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, 0, 26], [-w / 2, 0, 26]]
                )
                @ facing
            )[:, [0, 2]]
        )
        parts.append(
            dict(
                screen=s,
                area=xz(
                    [
                        [[-185, -500], [1400, 2800]],
                        [[-1400, -500], [-185, 1530]],
                        [[-1400, 1530], [-185, 2800]],
                    ][i]
                ),
                stage=stage,
                label=[
                    ["Central Station", "Casinopolis", "Hotel pool"][i],
                    xz([[210, 1382], [-464, 1227], [-340, 1919]][i]),
                ],
            )
        )

    def chair(park):
        width = 0.31 if park else 0.423
        return dict(
            thing="bench" if park else "club",
            eyes=1.19,
            rest=dict(
                cushion=0.76,
                back=0.21,
                lean=0.11,
                front=0.31,
                feet=1.19,
                lying=False,
                arms=None
                if park
                else dict(apart=0.328, wide=0.094, top=0.51, front=0.3),
            ),
            shape=[[-width, -0.338], [width, -0.338], [width, 0.36], [-width, 0.36]],
        )

    light = dict(
        walls=[
            [[-16.65, -23, -103], [110, 64, 82]],
            [[-72, -1, -45], [-16.65, 50, 20.7]],
            [[-74, -3, 20.7], [-16.65, 34, 85]],
        ],
        hearts=xyz(hearts),
        kept=[1] * 4,
        much=[0.92, 1, 1],
        lamps=[0.52, 1.3],
        lit=[0.19, 0.75, 1],
        film=[0.68, 1.52, 2.7],
    )
    sounds = [
        dict(
            name=k,
            size=[w, 30, d],
            ears=[w / 2, 1.6, d * 0.6],
            walls=[[0.22, 0.18], [0.44, 0], [0.15, 0.21]],
            times=[0, 0, 0],
            wet=wet,
            open=True,
            ambience=k,
        )
        for k, w, d, wet in [
            ("boulevard", 46, 64, 0.053),
            ("arcade", 28, 41, 0.076),
            ("seaside", 36, 38, 0.043),
        ]
    ]
    water = dict(
        area=xz([[-440, 1870], [-240, 1970]]),
        shore=64.0,
        slope=1.0,
        deep=1.035,
        high=0.085,
        every=4,
        sets=48,
    )
    info = dict(
        name="Station Square",
        sky=True,
        chairs={"park": chair(True), "club": chair(False)},
        home=10,
        seats=rows,
        parts=parts,
        floors=floors,
        walls=obstacles,
        outline=outlines[0],
        inside=inside,
        light=light,
        sounds=sounds,
        pool=water,
    )
    from polish import item

    item(info)
    from ticket import layout

    layout(info)
    Path("world.json").write_text(json.dumps(info, default=plain, allow_nan=False))
    print(
        "floors, walls, seats",
        len(floors),
        len(obstacles),
        sum(len(row["at"]) for row in rows),
    )
    Image.fromarray(valid.astype("uint8") * 255).save("allowed.png")


if __name__ == "__main__":
    world()
