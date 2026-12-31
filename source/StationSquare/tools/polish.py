from furniture import *

tubes = [[-470, 0, 1956], [-484, 0, 1956], [-470, 0, 1970]]


def tube(x, y, z):
    a, b = np.mgrid[0:33, 0:11]
    a = a * pi / 16
    b = b * pi / 5
    r = 4.5 + 1.38 * np.cos(b)
    p = np.stack(
        [x + r * np.cos(a), y + 1.38 * np.sin(b), z + r * np.sin(a)], 2
    ).reshape(-1, 3)
    k = np.arange(32 * 11).reshape(-1, 11)[:, :-1].flatten()
    triangles = (k[:, None, None] + [[[0, 1, 11], [1, 12, 11]]]).reshape(-1, 3)
    mats = np.where((k // 11) % 8 < 2, ":bone", ":tangerine")
    add(
        p[triangles],
        np.tile([[0, 0], [0, 1], [1, 0]], (len(triangles), 1, 1)),
        np.repeat(mats, 2),
        782,
    )


def finish():
    for x, y, z in tubes:
        for j in range(4):
            tube(x, 1.42 + j * 2.68, z)
    # Deco brass on each bank of chairs and the aisle lights directly underneath it.
    for row in seats[:8]:
        for j, (x, z) in enumerate(row["at"]):
            o = np.array([x / S, 0, z / S + 1300])
            a = row["turn"]
            R = rot(a)
            for u in [-3.6, 3.6]:
                block(o + [u, 7.9, 3.84] @ R, [0.28, 5.5, 0.25], ":brass", a, 780)
            block(
                o + [0, 7.9, 3.82] @ R,
                [6.7, 4.86, 0.26],
                [":velvet", ":cherry", ":teal"][row["part"]],
                a,
                780,
            )
            block(o + [0, 3.3, 3.63] @ R, [3, 0.21, 0.18], "!ivory", a, 780)
            if j % 2 == 0:
                lamp(o + [0, 2.8, 4.4] @ R, [1, 0.42, 0.12], 0.33)
    # Cylindrical night markers for the pool coping, and pale stone coping blocks.
    for z in [1868.8, 1971.2]:
        for j in range(20):
            x = -435 + j * 10
            block([x, 0.24, z], [9.9, 0.52, 2.36], ":bone")
            if j % 4 == 1:
                block([x, 0.55, z], [4.7, 0.16, 0.63], "!ice")
                lamp([x, 0.93, z + (-2 if z > 1900 else 2)], [0.08, 0.86, 1], 1.22)
    for x in [-441.2, -238.8]:
        for j in range(10):
            block([x, 0.24, 1875 + j * 10], [2.36, 0.52, 9.9], ":bone")
    # Light grazes the station columns, from below.
    for x, y, z in [
        (10, 28, 1448),
        (89, 28, 1409),
        (-24, 11, 1473),
        (118, 10, 1402),
        (53, 101, 1463),
    ]:
        lamp([x, y, z], [1, 0.58, 0.24], 18)
    for x, z in [
        (235, 580),
        (299, 580),
        (215, 802),
        (311, 802),
        (-512, 1223),
        (-396, 1204),
        (249, 1104),
        (305, 1280),
    ]:
        lamp([x, 42, z], [1, 0.68, 0.34], 9)
    for x in [-594, -569, -541]:
        lamp([x, 35, 1021], [1, 0.135, 0.31], 21)
    for x in [-560, -446, -335]:
        lamp([x, 28, 1470], [0.26, 0.58, 1], 14)
    for x in [267, 287, 307]:
        lamp([x, 20, 1056], [1, 0.48, 0.18], 6)
    for z in [629, 755, 885]:
        for x in [126, 402]:
            lamp([x, 23, z], [1, 0.42, 0.11], 11)
    for z in [1180, 1280, 1370, 1562]:
        lamp([338, 32, z], [0.31, 0.68, 1], 13)
    for x in [-394, -285]:
        lamp([x, 24, 1840], [0.14, 0.85, 1], 9)
    for u in [0, 1, 2]:
        x, y, z, w, a = screens[u]
        R = rot(a)
        for side in [-1, 1]:
            for j in range(8):
                block(
                    [x, y, z]
                    + [side * (w * 0.5 + 3.06), (j - 3.5) * w * 0.064, 1.3] @ R,
                    [0.84, 1.28, 0.52],
                    "!ivory",
                    a,
                )
    # Gilded metal and illuminated glass crown the platform clock.
    for x, y, z in [
        (-94, 103, 1271),
        (-4, 105, 1220),
        (25, 66, 1375),
        (-150, 103, 1299),
    ]:
        lamp([x, y, z], [1, 0.75, 0.43], 22)
    for x, z in [(-345, 975), (-521, 1136), (-365, 1310), (-521, 1390), (-364, 1425)]:
        planter(x, 0, z)


def item(info):
    shapes = []
    mats = ["sunset", "porcelain"]
    for j in range(4):
        for i, (a, b) in enumerate([(0, 2), (2, 8)]):
            rows = []
            for u in np.arange(a, b + 1) + 8 * j:
                theta = u * pi / 16
                row = []
                for v in range(11):
                    phi = v * pi / 5
                    r = (4.5 + 1.38 * cos(phi)) * S
                    row.append([r * cos(theta), 1.38 * sin(phi) * S, r * sin(theta)])
                rows.append(row)
            shapes.append(dict(shape="cloth", of=mats[1 - i], rows=rows, both=True))
    info.update(
        items=[
            dict(
                name="Life ring",
                take="Take a Ring",
                leave="Return Ring",
                thing="float",
                piles=[[*xz([x, z]), 0.535] for x, _, z in tubes],
                high=0.98,
                floats=0.69,
            )
        ],
        things={"float": shapes},
        materials={
            "sunset": dict(tint=[0.94, 0.094, 0.016]),
            "porcelain": dict(tint=[0.94, 0.87, 0.71]),
        },
    )
