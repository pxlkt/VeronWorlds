from station import *
from furniture import *
from polish import finish

rng = np.random.default_rng(708)


def strip(F, x, y, z, w, h, d, m, ends=True, edges=True):
    # A moulding on a wall: all of it but its back.
    F.face(x, y, z, w, h, m)
    for s in [-1, 1] if ends else []:
        quad(
            F(x + w * 0.5 * s, y, z - d * 0.5), [0, 0, -d * s] @ F.R, [0, h, 0], m
        )
    for s in [-1, 1] if edges else []:
        # Nobody gets to look down on the high ones.
        if s > 0 and F(x, y, z)[1] > 125:
            continue
        quad(
            F(x, y + h * 0.5 * s, z - d * 0.5), [w * s, 0, 0] @ F.R, [0, 0, -d] @ F.R, m
        )


def frontage(
    c, a, w, levels, m, trim="stone", awning=None, shop=True, pitch=27, depth=20
):
    F = Frame(c, a)
    B = F.box
    bays = max(2, round(w / pitch))
    pitch = w / bays
    h = 43 + levels * 33
    B(0, h * 0.5, -depth * 0.5, w, h, depth, m)
    for y, t, d, mat in [
        (3, 6, 1.6, "plinth"),
        (37, 2, 2, trim),
        (40, 3, 3, trim),
        (42, 0.6, 4, "ashlar"),
        (h - 4, 4, 3, trim),
        (h, 3, 5, trim),
        (h + 2, 1, 6, "stone"),
    ]:
        strip(F, 0, y, d, w, t, d, mat)
    for j in range(levels):
        y = 59 + j * 33
        strip(F, 0, y - 15.7, 1.35, w, 1.65, 1.35, trim)
        if j < 2:
            strip(F, 0, y - 14.4, 1.4, w, 0.57, 1.4, "stone")
    for i in range(bays):
        x = (i - (bays - 1) * 0.5) * pitch
        door = shop and i == bays // 2
        F.face(
            x,
            18.5,
            0.27,
            pitch - 3,
            34,
            "door" if door else "store" if shop else "windows",
            (0.5, 0.5) if shop and not door else (1, 1),
            (i * 7 + int(c[0])) % 4,
        )
        for s in [-1, 1]:
            B(x + s * (pitch / 2 - 1.2), 18, 1, 1.8, 36, 2.2, m)
        if door:
            B(x, 1, 2, pitch - 3, 2, 5, "stone")
            for s in [-1, 1]:
                B(x + 1.7 * s, 14, 0.75, 0.53, 4.3, 1, ":brass")
        else:
            B(x, 4, 1, pitch - 2, 6, 2.5, m)
            B(x, 7, 1, pitch - 2, 1, 3, trim)
        if shop and not door:
            for y in [7.7, 27.9, 35]:
                B(
                    x,
                    y,
                    0.61,
                    pitch - 3,
                    0.58,
                    0.91,
                    "silver" if m == "ivory" else "mahogany",
                )
            if m in ["goldbrick", "brick", "brownbrick"]:
                B(x, 4, 2.56, pitch * 0.57, 3.65, 0.4, "night")
                for y in [2.6, 3.35, 4.1, 4.85, 5.6]:
                    B(x, y, 2.91, pitch * 0.54, 0.29, 0.46, "olive")
            if m == "brick":
                F.arch(x, 29, 2, pitch * 0.39, 0.87, "stone", 16, 0.55, 2)
                for j in range(11):
                    a = j * pi / 10
                    F.rod(
                        (x, 29, 0.6),
                        (x + pitch * 0.39 * cos(a), 29 + pitch * 0.216 * sin(a), 0.6),
                        0.23,
                        "terracotta",
                        5,
                    )
        if i % 2 == 0 and shop:
            lamp(F(x, 25, 7), [1, 0.62, 0.32], 6)
        for j in range(levels):
            y = 59 + j * 33
            width = pitch * (0.76 if m in ("pink", "ivory", "goldbrick") else 0.64)
            material = [
                "sash",
                "windows",
                "sash",
                "room",
                "sash",
                "windows",
                "sash",
                "room",
            ][(i * 43 + j * 17 + int(sum(c))) % 8]
            if m == "pink":
                material = "sash"
            F.face(x, y, 0.26, width, 21, material)
            strip(F, x, y - 10.7, 2.35, width + 2, 1.3, 2.35, trim, j < 5)
            strip(F, x, y + 11, 1.5, width + 2, 1.15, 1.5, trim, j < 5)
            for s in [-1, 1]:
                strip(F, x + s * (width * 0.5 + 0.45), y, 1, 0.98, 21, 1, trim, True, False)
            if m == "pink":
                for s in (-1, 1):
                    F.face(x + s * (width * 0.5 + 2.1), y, 0.51, 2.3, 21, "marble")
            if m == "goldbrick":
                B(x - 1, y, 1, 0.77, 21, 1, "mahogany")
        if awning and (not door or bays < 4):
            for k in range(8):
                xx = x + pitch * ((k + 0.5) / 8 - 0.5)
                mat = awning[k % 2]
                quad(F(xx, 31, 5.5), [pitch / 8, 0, 0] @ F.R, [0, 7, -11] @ F.R, mat)
                F.face(xx, 26.2, 11, pitch / 8, 2.6, mat)
            B(x, 25, 11, pitch - 0.3, 0.49, 0.53, trim)
    if m == "pink":
        B(0, 33.5, 8, w, 3, 17, "porcelain")
        B(0, 36, 8, w, 2.2, 16, "pink")
        for y in [32, 36.9]:
            B(0, y, 16.55, w, 0.7, 1.3, "silver")
    if m in ["slate", "ivory"]:
        for x in np.linspace(-w / 2, w / 2, bays + 1):
            B(x, h / 2 + 22, 1.2, 2.4, h - 43, 3, trim)
    F.fence(-w / 2, 2, w / 2, 2, 3)


def corner(c, a, levels, m, trim):
    # The pilaster where two fronts meet, which their mouldings end against.
    F = Frame(c, a)
    top = 43 + levels * 33
    F.box(0, top / 2, 0, 3.4, top, 3.4, m)
    for y, h, w in [(3, 6, 5), (38.5, 7, 6.6), (top - 3, 5, 7.4), (top + 1, 3, 10)]:
        F.box(0, y, 0, w, h, w, trim)


def hall():
    # Red brick civic court, low enclosing brick wall and paired hipped roofs.
    F = Frame([263, 0, 214])
    B = F.box
    floor(101, 214, 425, 532, 0.52, "gravel")
    for s in [-1, 1]:
        A = Frame(F(139 * s, 0, 0), s * pi / 2)
        frontage(A(148 * s, 0, 0), A.a, 296, 5, "civic", "mahogany", None, False, 21)
        for y, h, m in [
            (37, 8, "limestone"),
            (191, 4, "limestone"),
            (210, 9, "limestone"),
            (218, 5, "stone"),
        ]:
            A.box(148 * s, y, 3, 296, h, 9, m)
        # Entrance wall with capped gate posts and brick bands.
        x = 104 * s
        B(x, 20, 307, 142, 40, 9, "redbrick")
        F.fence(s * 33, 307, s * 175, 307, 9)
        for y, h, d, mat in [
            (2, 4, 11, "plinth"),
            (6, 4, 12, "stone"),
            (34, 2, 11, "ashlar"),
            (39, 4, 13, "limestone"),
            (42, 2, 14, "stone"),
        ]:
            B(x, y, 307, 142, h, d, mat)
        for u in [42, 163]:
            B(u * s, 24, 307, 19, 48, 19, "redbrick")
            for y, w, h, mat in [
                (3, 22, 5, "stone"),
                (8, 21, 3, "ashlar"),
                (44, 22, 3, "ashlar"),
                (48, 24, 4, "limestone"),
                (51, 20, 2, "stone"),
            ]:
                B(u * s, y, 307, w, h, w, mat)
        for u in [61, 95, 129]:
            lamp(F(u * s, 33, 320), [1, 0.6, 0.3], 11)
    frontage(F(0, 0, 0), 0, 290, 5, "civic", "mahogany", None, False, 21)
    for y, h, d, mat in [
        (37, 7, 7, "limestone"),
        (191, 4, 8, "limestone"),
        (210, 8, 9, "limestone"),
        (217, 5, 11, "stone"),
    ]:
        B(0, y, 1, 292, h, d, mat)
    B(0, 242, -16, 61, 84, 67, "redbrick")
    for y in [236, 250, 265, 278]:
        B(0, y, -16, 64, 2, 70, "terracotta")
    for y, r in [(218, 29), (282, 48)]:
        B(0, y, -16, 2 * r, 4, 2 * r, "ashlar")
        for i in range(15):
            size = 2 * r * (1 - i / 15)
            B(0, y + 3 + i * r / 12, -16, size, r / 12 + 0.1, size, "roof")
    B(0, 18, 2, 48, 36, 3, "limestone")
    F.face(0, 16, 4, 34, 32, "door")
    F.fence(-139, 3, 139, 3, 3)


def avenue():
    hall()
    floor(94, 520, 430, 1340, 0, "asphalt")
    floor(96, 522, 150, 1015, 0.6, "paving")
    floor(376, 522, 431, 758, 0.6, "paving")
    floor(376, 906, 432, 1015, 0.6, "paving")
    floor(151, 532, 375, 566, 0.6, "paving")
    floor(103, 966, 428, 1016, 0.62, "paving")
    floor(218, 643, 306, 897, 0.53, "turf")
    for z in [649, 887]:
        for x in [222, 302]:
            block([x, 1, z], [2, 1.25, 10], "stone")
    floor(217, 790, 307, 816, 0.7, "paving")
    for x in [151, 377, 217, 307]:
        spans = (
            [(643, 897)]
            if x in (217, 307)
            else [(564, 968)]
            if x == 151
            else [(564, 754), (908, 968)]
        )
        for a, b in spans:
            block([x, 0.33, (a + b) / 2], [2, 1.05, b - a], "curb")
    for z in [642, 898, 565, 966]:
        block([262, 0.38, z], [90 if z in [642, 898] else 225, 1.16, 2], "curb")
    for x in [153, 307]:
        for i in range(7):
            floor(x + i * 9, 792, x + i * 9 + 5.9, 816, 0.13, "paint", 0)
    # Narrow beds at either end of the green.
    for z in (650, 890):
        block([262.5, 0.8, z], [86, 1, 9], "plinth")
        for i in range(90):
            x = rng.uniform(220, 305)
            q = z + rng.uniform(-3, 3)
            sprays(np.array([x, 1.7, q]), 1.5, "lime", 14)
            beam([x, 0.5, q], [x + 0.1, 3.2, q], 0.09, "laurel", 4, False)
            post(
                [x, 3, q],
                [(0, 0), (0.74, 0.65), (0.91, 0)],
                "saffron" if i % 3 else "lemon",
                5,
            )
    frontage(
        [100, 0, 656],
        -pi / 2,
        266,
        6,
        "goldbrick",
        "cobalt",
        ("scarlet", "saffron"),
        pitch=34,
    )
    frontage(
        [100, 0, 900],
        -pi / 2,
        222,
        6,
        "goldbrick",
        "cobalt",
        ("scarlet", "saffron"),
        pitch=33,
    )
    frontage([425, 0, 641], pi / 2, 235, 7, "ivory", "olive", None, pitch=26)
    A = Frame([425, 0, 682], pi / 2)
    # A striped canopy in an arch over the corner shop.
    for j in range(18):
        mat = "scarlet" if j % 2 else "saffron"
        q = [(cos(k * pi / 18), sin(k * pi / 18)) for k in (j, j + 1)]
        for r0, z0, r1, z1 in [(23, 0, 23, 9), (23, 9, 20.6, 9.2)]:
            pts = [
                A(r * u, 23 + r * 0.48 * v, z)
                for r, z, (u, v) in [
                    (r0, z0, q[0]), (r1, z1, q[0]), (r1, z1, q[1]), (r0, z0, q[1])
                ]
            ]
            f = [[0, 1, 2], [0, 2, 3]]
            add(np.array(pts)[f], np.array([[0, 1], [1, 1], [1, 0], [0, 0]])[f], mat)
    A.arch(0, 23, 9.5, 22.6, 0.8, ":brass", 36, 0.48, 0.5)
    frontage(
        [425, 0, 965],
        pi / 2,
        112,
        5,
        "redbrick",
        "stone",
        ("scarlet", "lemon"),
        pitch=24,
    )
    # The road turns east at the benches and rejoins the station approach.
    floor(430, 755, 702, 1124, 0.03, "asphalt")
    floor(421, 720, 700, 777, 0.56, "paving")
    floor(420, 875, 577, 970, 0.61, "paving")
    floor(284, 1037, 702, 1180, 0.08, "asphalt")
    floor(647, 1125, 701, 1174, 0.59, "paving")
    floor(647, 772, 701, 1125, 0.59, "paving")
    frontage([565.5, 0, 725], 0, 277, 6, "brick", "stone", ("bottle", "lemon"))
    frontage([701, 0, 949], pi / 2, 456, 6, "brownbrick", "stone", None, False)
    frontage([502.25, 0, 878], pi, 146.5, 5, "redbrick", "slate", ("scarlet", "lemon"))
    frontage([576, 0, 953], -pi / 2, 149, 5, "redbrick", "slate", None)
    for z in (878, 1028):
        corner([576, 0, z], 0, 5, "redbrick", "slate")
    frontage([524.5, 0, 1028], 0, 102, 5, "redbrick", "slate")
    frontage([185, 0, 1015], pi, 172, 5, "brick", "bottle", None)
    frontage([375, 0, 1015], pi, 208, 5, "slate", "olive", ("lemon", "saffron"))
    frontage([314, 0, 1040], 0, 325, 5, "brownbrick", "stone", ("wine", "lemon"))
    wall(338, 1027, 475, 24)
    wall(502, 950, 143, 140)
    floor(155, 1040, 192, 1340, 0.63, "paving")
    floor(160, 1040, 576, 1081, 0.54, "paving")
    floor(352, 1163, 366, 1340, 0.57, "paving")
    frontage(
        [156, 0, 1167],
        -pi / 2,
        275,
        3,
        "goldbrick",
        "olive",
        ("saffron", "lemon"),
        pitch=31,
    )
    frontage(
        [531, 0, 1173],
        pi,
        346,
        7,
        "redbrick",
        "stone",
        ("scarlet", "saffron"),
        pitch=30,
    )
    frontage([364, 0, 1252], pi / 2, 158, 7, "slate", "stone", None, False)
    # Ends of blocks that one sees from the street.
    frontage([357.4, 0, 1183], pi / 2, 20, 7, "redbrick", "stone", None, False, 10, 1)
    frontage([435, 0, 759.1], 0, 20, 7, "ivory", "olive", None, False, 10, 1)
    frontage([446, 0, 741.7], -pi / 2, 33.4, 7, "ivory", "olive", None, False, 16, 1)
    frontage([428.4, 0, 893.5], pi / 2, 31, 5, "redbrick", "slate", None, False, 15, 6)
    frontage([146, 0, 1305.1], 0, 20, 3, "goldbrick", "olive", None, False, 10, 1)
    for x, w in [(106, 38), (415, 30)]:
        block([x, 104, 516.5], [w, 208, 14], "civic")
    for x in [169, 283]:
        for i in range(8):
            floor(x + i * 9, 1193, x + i * 9 + 5.6, 1219, 0.2, "paint", 0)


def palm(x, z, h):
    c = np.array([x, 0, z])
    post(c, [(0, 2.3), (h * 0.9, 1.33), (h, 2.1)], ":walnut", 10)
    wall(x, z, 4, 4)
    for j in range(17):
        a = j * 2.4
        u = np.array([cos(a), 0, sin(a)])
        v = np.array([-sin(a), 0, cos(a)])
        r = rng.uniform(0.33, 0.62) * h

        def axis(t):
            return (
                c
                + u * r * t
                + [0, h + r * (0.63 * t - 0.87 * t * t + 0.42 * (j % 3) * t), 0]
            )

        for k in range(8):
            t = k / 8
            t2 = (k + 1) / 8
            w = sin(pi * (t + 0.055)) ** 0.6 * r * 0.158
            for side in [-1, 1]:
                q = [
                    axis(t),
                    axis(t2),
                    axis(t2) + v * w * side + u * w * 0.8 - [0, w * 0.59, 0],
                    axis(t) + v * w * side + u * w * 0.87 - [0, w * 0.53, 0],
                ]
                f = [[0, 1, 2], [0, 2, 3]]
                add(
                    np.array(q)[f],
                    np.array([[0, 0], [1, 0], [1, 1], [0, 1]])[f],
                    ["laurel", ":leaves", "lime"][j % 3],
                )


def hotel_wing(c, a, w, opening=None, ground=True):
    # Continuous ribbon windows with pale stone piers between dark wooden sashes.
    F = Frame(c, a)
    B = F.box
    n = round(w / 32)
    pitch = w / n
    B(0, 135, -9, w, 200, 18, "pink")
    for j in range(4):
        y = 65 + j * 53
        for k in range(n):
            x = (k + 0.5) * pitch - w / 2
            F.face(x, y, 0.4, pitch - 4, 26, "sash")
            for dx in [-pitch / 2 + 1, pitch / 2 - 1]:
                B(x + dx, y, 1.5, 2, 29, 3.5, "marble")
        for dy, h, d, mat in [
            (-18, 1.5, 4, "cobalt"),
            (-15, 4, 5, "stone"),
            (14, 2, 3, "stone"),
            (17, 2, 4, "slate"),
        ]:
            strip(F, 0, y + dy, d, w, h, d, mat)
    for lo, hi in (
        [(-w / 2, opening[0]), (opening[1], w / 2)] if opening else [(-w / 2, w / 2)]
    ):
        if hi - lo < 1:
            continue
        x = (lo + hi) / 2
        B(x, 18, -8, hi - lo, 36, 16, "pink")
        B(x, 2, 1, hi - lo, 4, 2, "stone")
        k = int((hi - lo) / 32) if ground else 0
        for i in range(k):
            u = lo + (i + 0.5) * (hi - lo) / k
            F.face(u, 17, 0.3, 21, 22, "sash")
            for y, d in [(5.4, 1.9), (28.6, 1.5)]:
                strip(F, u, y, d, 24, 1.4, d, "stone")
            for s in [-1, 1]:
                strip(F, u + s * 11, 17, 1.2, 1.3, 22, 1.2, "stone", True, False)
        F.fence(lo, 1, hi, 1, 3)
    for y, h, d, mat in [
        (34, 3, 11, "marble"),
        (37, 3, 12, "pink"),
        (39, 1, 13, "slate"),
        (239, 3, 4, "stone"),
        (242, 2, 6, "marble"),
    ]:
        B(0, y, 2, w, h, d, mat)


def plaza():
    floor(-175, 1410, 378, 1766, 0, "asphalt")
    floor(68, 1290, 377, 1415, 0.05, "asphalt")
    floor(-175, 1410, -122, 1766, 0.43, "paving")
    floor(336, 1300, 378, 1765, 0.35, "paving")
    F = Frame([36, 0, 1395], ang)
    F.floor(0, 0.68, 40, 257, 96, "paving", 100)
    F.floor(0, 0.55, 94, 257, 12, "paving", 100)
    F.box(0, 0.34, 100, 257, 1.04, 2, "curb")
    for x in range(-4, 5):
        F.floor(x * 8.7, 0.16, 143, 5.4, 81, "paint", 0)
    for s in [-1, 1]:
        F.box(s * 129, 0.34, 47, 2, 1.05, 107, "curb")
    # Tall office building with a recessed ground storey, across from the station.
    frontage([373, 0, 1432], pi / 2, 257, 8, "slate", "stone", None, False, 23)
    A = Frame([373, 0, 1432], pi / 2)
    for y, h, d, mat in [
        (47, 7, 17, "silver"),
        (52, 2, 18, "night"),
        (64, 19, 15, "stone"),
        (75, 3, 16, "mahogany"),
        (79, 4, 18, "ashlar"),
    ]:
        A.box(0, y, 5, 257, h, d, mat)
    for i in range(-5, 6):
        A.box(i * 21, 62, 13, 15, 9, 1, "night")
    hotel_wing([-175, 0, 1655], -pi / 2, 270, (-60, 0))
    frontage([-175, 0, 1470], -pi / 2, 101, 4, "slate", "silver", None, False, 27)
    frontage([-106, 0, 1414], 0.16, 143, 4, "slate", "silver", None, False, 27, 15)
    # A single long gold brick corner returns into the station approach.
    floor(130, 1301, 215, 1412, 0.13, "paving")
    # The shop wraps the end of the block. Its two returns share the corner.
    frontage(
        [174.06, 0, 1368.86],
        -0.74,
        65.44,
        3,
        "goldbrick",
        "olive",
        ("scarlet", "lemon"),
        pitch=22,
        depth=20,
    )
    frontage(
        [178.77, 0, 1323.73],
        -2.27,
        60.3,
        3,
        "goldbrick",
        "olive",
        ("scarlet", "lemon"),
        pitch=20,
        depth=16,
    )
    corner([198.1, 0, 1346.7], -1.505, 3, "goldbrick", "olive")
    wall(175, 1348, 45, 19)
    floor(-174, 1716, 380, 1814, 0.66, "paving")

    for x in range(-170, 380, 16):
        post([x, 0, 1812], [(0, 1.1), (12, 0.9), (12.5, 0)], ":iron", 7)
    for y in [4, 8, 12]:
        block([100, y, 1812], [550, 0.81, 0.81], ":brass")
    # Ocean, sand and the headlands.
    for a, b, c, d in [
        (-7900, 1756, 7900, 7900),
        (-7900, 1508, 899, 1756),
        (931, 1508, 7900, 1756),
    ]:
        floor(a, b, c, d, -17, "ocean", 0)
    quad([150, -14.5, 1935], [580, 0, 0], [0, 0, -276], "sand")
    block([32, -9, 1811], [698, 19, 6], "plinth")
