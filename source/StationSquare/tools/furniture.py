from base import *

screens = [
    (320, 51, 1495, 134, pi / 2),
    (-344, 51, 1169, 119, pi / 2),
    (-340, 75, 1853, 113, 0),
]
hearts = [[207, 16, 1495], [-439, 16, 1169], [-347, 18, 1968]]


def district(q):
    x, y, z = q.T
    return np.where((x < -185) & (z >= 1530), 2, np.where(x < -185, 1, 0))


def sign(c, width, text, yaw=0, style=0, h=7):
    key = "@" + text
    signs[key] = (text, style, width / h)
    R = rot(yaw)
    block(c + [0, 0, -0.85] @ R, [width + 1.2, h + 1.2, 1.25], ":brass", yaw)
    quad(c, [width, 0, 0] @ R, [0, h, 0], key)


def row(x, y, z, count, turn=0, part=None, kind="club", space=11):
    R = rot(turn)
    mid = np.array([x, y, z])
    at = []
    for k in range(count):
        c = mid + [(k - (count - 1) / 2) * space, 0, 0] @ R
        at.append(c[[0, 2]])
        if kind == "park":
            for j in range(5):
                block(
                    c + [0, 4.5, 1.29 * (j - 2)] @ R, [7.4, 0.66, 1.17], "stone", turn
                )
            for j in range(4):
                block(
                    c + [0, 5.72 + j * 1.48, 3 + j * 0.19] @ R,
                    [7.4, 1.29, 0.64],
                    "stone",
                    turn,
                )
            if k != 1:
                for u in [-2.4, 2.4]:
                    block(c + [0, 2.2, u] @ R, [0.77, 4.5, 0.81], ":iron", turn)
                block(c + [0, 7, 3.66] @ R, [0.9, 7.7, 0.78], ":iron", turn)
                block(c + [0, 3.84, 0] @ R, [0.55, 0.6, 7], ":iron", turn)
            continue

        def b(u, v, w, W, H, D, m):
            block(c + [u, v, w] @ R, [W, H, D], m, turn, 780)

        seat = [":velvet", ":cherry", ":teal"][part or 0]
        for side in [-1, 1]:
            b(3.4 * side, 1.6, 0, 0.7, 3.2, 6.7, ":iron")
            b(4.2 * side, 5.2, 0, 0.8, 3.9, 6.7, ":walnut")
            b(4.2 * side, 7.35, 0, 1.03, 0.46, 7.2, ":brass")
        b(0, 3.2, 0, 8.5, 0.7, 7.2, ":walnut")
        b(0, 4.2, -0.36, 7.64, 1.55, 6.8, seat)
        b(0, 7.5, 3.1, 8.4, 7.45, 1.26, ":walnut")
        b(0, 8, 2.48, 7.55, 5.85, 1.15, seat)
        b(0, 10.96, 3, 8.5, 0.36, 1.8, ":brass")
    seats.append(
        dict(
            chair=kind,
            row=chr(65 + len(seats)),
            turn=turn,
            part=int(district(mid[None, :])[0]) if part is None else part,
            at=xz(at),
        )
    )


def lampstand(x, y, z):
    c = np.array([x, y, z])
    post(
        c,
        [(0, 2), (1, 2), (2, 1.35), (5, 1.1), (6, 0.72), (31, 0.48), (32, 2.25)],
        ":iron",
    )
    post(c, [(4, 1.25), (4.75, 1.25), (5, 1)], ":brass")
    post(c, [(32, 2.25), (37, 2.62), (38, 0)], "!ivory", 8)
    post(c, [(37, 2.85), (38, 2.85), (39.6, 0.6), (41, 0)], ":iron", 8)
    lamp(c + [0, 34, 0], [1, 0.65, 0.31], 10)
    wall(x, z, 3.5, 3.5)


green = np.random.default_rng(481)


def sprays(c, r, mat, count):
    # The outer leaf clusters catch the sun and soften the perimeter of each canopy.
    n = green.normal(size=(count, 3))
    n /= np.linalg.norm(n, axis=1)[:, None]
    u = np.cross(n, green.normal(size=n.shape))
    u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(n, u)
    # Leaves that lie over each other, each of two halves with a crease between them.
    size = r * green.uniform(0.44, 0.74, (count, 1))
    wide = size * green.uniform(0.24, 0.34, (count, 1))
    root = c + r * n * green.uniform(0.86, 0.98, (count, 1))
    top = root + size * (v * 0.9 + n * green.uniform(0.05, 0.5, (count, 1)))
    half = (root * 0.55 + top * 0.45) + n * size * 0.1
    points = np.stack(
        [np.stack([root, half + wide * u, top], 1), np.stack([root, top, half - wide * u], 1)], 1
    ).reshape(-1, 3, 3)
    flip = (norm(points) * np.repeat(n, 2, 0)).sum(-1) < 0
    points[flip] = points[flip, ::-1]
    add(points, np.tile([[0, 0], [1, 0], [0.5, 1]], (count * 2, 1, 1)), mat)


def planter(x, y, z):
    c = np.array([x, y, z])
    post(c, [(0, 3.8), (1, 4.1), (6, 5.1), (6.6, 5.1), (6.7, 0)], ":stone")
    post(c, [(5.5, 5.15), (6.1, 5.28)], ":brass")
    post(c, [(6.5, 0.85), (18, 0.64)], ":walnut", 7)
    post(c, [(6.7, 4.5), (6.9, 4.4), (7, 0)], "plinth", 16)
    for i in range(6):
        a = i * 2.4 + x
        r = green.uniform(4.3, 5.7)
        o = c + [cos(a) * i * 1.1, 25 - i * 1.19, sin(a) * i * 1.1]
        mat = ["lime", ":leaves", ":leaves", "laurel", ":leaves", "laurel"][i]
        beam(c + [0, 11, 0], o, 0.42, ":walnut", 6)
        post(
            o,
            [
                (-r * 0.87, 0),
                (-r * 0.55, r * 0.72),
                (0.15 * r, r),
                (r * 0.75, r * 0.69),
                (r, 0),
            ],
            mat,
            12,
        )
        sprays(o, r, mat, 60)
    for i in range(9):
        a = i * pi * 2 / 9
        sprays(c + [cos(a) * 3, 7.45, sin(a) * 3], 1.9, "lime", 14)
    wall(x, z, 8, 8)


def furniture():
    for i, (x, y, z, w, a) in enumerate(screens):
        R = rot(a)
        c = np.array([x, y, z])
        h = w * 9 / 16

        def face(u, v, s, W, H, D, m):
            block(c + [u, v, s] @ R, [W, H, D], m, a)

        face(0, 0, -2.55, w + 6, h + 6, 4.6, ":iron")
        for side in [-1, 1]:
            face(0, side * (h / 2 + 1.6), -0.55, w + 5, 0.75, 1.7, ":brass")
            face(
                0,
                side * (h / 2 + 2.4),
                -0.5,
                w + 6,
                0.63,
                1.65,
                ["!ice", "!rose", "!ice"][i],
            )
            face(side * (w / 2 + 2), 0, -0.55, 1.3, h + 5, 1.5, ":brass")
            face(side * (w / 2 + 5), 0, -1.5, 4, h + 11, 5, ":iron")
            face(
                side * (w / 2 + 5),
                0,
                1.25,
                1,
                h + 9,
                0.62,
                ["!ice", "!rose", "!ice"][i],
            )
            if i != 2:
                q = c + [side * (w / 2 - 6), -y / 2 - 1.25, -3] @ R
                block(q, [4, y + 2.5, 4], ":iron", a)
                wall(q[0], q[2], 5, 5)
            else:
                face(side * 43, 0, -32, 3, 4, 61, ":iron")
            lamp(
                c + [side * 0.47 * w, -h / 2, 3] @ R,
                [[0.22, 0.66, 1], [1, 0.14, 0.25], [0.15, 0.9, 1]][i],
                5,
            )
        sign(
            c + [0, h / 2 + 8.3, -0.4] @ R,
            w * 0.78,
            ["STATION  SQUARE", "CASINOPOLIS", "HOTEL  •  POOLSIDE"][i],
            a,
            i,
            10,
        )
    for u in (222, 200, 185):
        row(u, 0, 1495, 7, pi / 2, 0, space=12)
    for v in (-442, -459):
        row(v, 0, 1169, 7, pi / 2, 1)
    for u in (-392, -340, -288):
        row(u, 0, 1987, 3, 0, 2)
    for z in [774, 833]:
        row(252.4, 0, z, 3, -pi / 2, kind="park", space=7.4)
        row(274, 0, z, 3, pi / 2, kind="park", space=7.4)
    row(511, 50, 1779, 2, 0, space=11)
    row(919, -220, 966, 2, -pi / 2, space=11)
    row(-55, 66, 1289, 3, -0.46)
    row(275, 0, 477, 3)
    row(1025, -193, 731, 2, pi / 2)
    for x, z in [
        (313, 1577),
        (10, 1582),
        (-106, 1764),
        (-574, 1021),
        (-518, 1190),
        (-408, 1280),
        (-515, 1430),
        (-405, 1457),
        (-460, 1859),
        (-218, 1875),
        (-459, 1988),
        (-213, 1987),
    ]:
        lampstand(x, 0, z)
    for x, z in [
        (171, 1561),
        (234, 1568),
        (173, 1422),
        (226, 1425),
        (-518, 1102),
        (-364, 1084),
        (-518, 1080),
        (-364, 1252),
        (-450, 1985),
        (-231, 1985),
        (-463, 1861),
        (-221, 1857),
    ]:
        planter(x, 0, z)
    # Light strips on the sea tunnel and maintenance route.
    for x in [448, 499, 550, 601, 652, 839, 884]:
        block([x, 79.6, 1771], [5, 1, 12], "!ice")
        lamp([x, 74, 1771], [0.52, 0.86, 1], 3.8)
    for z in range(836, 1265, 61):
        block([915, -185.5, z], [11, 1.5, 3], "!ivory")
        lamp([915, -191, z], [1, 0.66, 0.38], 9)
    for z in range(680, 880, 50):
        lamp([1025, -171, z], [0.45, 0.8, 1], 8)
    for c in [
        [-370, 28, 1672],
        [-310, 28, 1683],
        [-375, 21, 1794],
        [24, 62, 1382],
        [-20, 94, 1300],
        [-150, 95, 1300],
        [-241, 74, 1270],
        [56, 111, 1240],
        [70, 36, 1460],
        [120, 36, 1420],
        [8, 36, 1473],
        [418, 71, 1750],
    ]:
        lamp(c, [1, 0.73, 0.42], 10)
