from streets import *
from land import land


def casino():
    floor(-636, 890, -310, 1518, 0, "asphalt")
    floor(-636, 890, -593, 1102, 0.58, "paving")
    floor(-595, 891, -310, 936, 0.59, "paving")
    floor(-551, 1101, -517, 1518, 0.57, "paving")
    floor(-373, 929, -309, 1517, 0.58, "paving")
    floor(-550, 1470, -325, 1517, 0.6, "paving")
    for x, z, d in [(-593, 1019, 166), (-518, 1286, 366), (-374, 1200, 543)]:
        block([x, 0.37, z], [2, 1.04, d], "curb")
    block([-556, 0.37, 1102], [76, 1.04, 2], "curb")
    block([-445, 0.37, 1470], [146, 1.04, 2], "curb")
    # The casino wraps around the north-west corner. Two returns frame the
    # projecting drum, with stepped fans and red and gold tube lights.
    F = Frame([-600, 0, 925], -pi / 4)
    B = F.box
    B(0, 82, -18, 101, 164, 37, "limestone")
    F.fence(-52, 2, 52, 2, 4)
    for s in [-1, 1]:
        A = Frame(F(s * 49, 0, 0), -pi / 4 + s * pi / 4)
        u = 38 * s
        A.box(u, 79, -12, 76, 158, 24, "limestone")
        A.fence(0, 1, 76 * s, 1, 3)
        for k in range(4):
            x = s * (10 + 19 * k)
            A.face(x, 14, 0.3, 18, 25, "door")
            for j in range(4):
                A.face(x, 53 + 27 * j, 0.3, 13, 24, "sash")
                strip(A, x, 53 + 27 * j + 12.5, 1.2, 15, 1.3, 1.2, "stone")
                strip(A, x, 53 + 27 * j - 12.5, 1.8, 15, 1.3, 1.8, "stone")
            A.box(x - 9, 85, 1, 3, 144, 6, "marble")
            A.box(x - 9, 101, 4, 1.25, 106, 1, "!rose")
            A.box(x - 9, 15, 3, 5, 31, 8, "ashlar")
        for y, h, d, m in [
            (27, 4, 8, "limestone"),
            (31, 3, 9, ":brass"),
            (35, 2, 8, "mahogany"),
            (65, 2, 4, "stone"),
            (92, 2, 4, "stone"),
            (119, 2, 4, "stone"),
            (152, 3, 5, "ashlar"),
            (158, 5, 9, "limestone"),
        ]:
            A.box(u, y, 0, 76, h, d * 2, m)
        for k in range(5):
            A.arch(
                37 * s, 36, 7, 14 + 4 * k, 2.4, "terracotta" if k % 2 else "marble", 24
            )
        for k in range(23):
            t = k * pi / 22
            A.rod(
                (u, 36, 7.5),
                (u + 31 * cos(t), 36 + 31 * sin(t), 7.5),
                0.48,
                ":brass",
                5,
            )
        for x, h in [(s * 43, 133), (s * 54, 116)]:
            B(x, h / 2 + 12, 14, 2, h, 2, "!red")
            B(x + 1.5, h / 2 + 12, 14, 1, h, 1, "!gold")
            F.arch(x - s * 5, h / 2 + 12 + h / 2, 14, 5, 2, "!red", 14)
            B(x - s * 10, h + 5, 14, 1.6, 15, 1.6, "!gold")
        B(s * 39, 14, 5, 16, 28, 16, "ashlar")
        lamp(F(s * 43, 48, 20), [1, 0.07, 0.02], 28)
    for x in [-20, 0, 20]:
        F.face(x, 13, 1, 20, 26, "door")
        B(x - 10, 13, 2, 1.7, 26, 3, ":brass")
    for y, h, r, m in [
        (26, 3, 52, "stone"),
        (29, 2, 52, ":brass"),
        (32, 4, 50, "mahogany"),
        (36, 5, 47, "limestone"),
        (99, 3, 43, "stone"),
        (102, 2, 44, ":brass"),
        (130, 6, 43, "stone"),
        (158, 6, 42, "limestone"),
    ]:
        post(F(0, y, -14), [(0, 0), (0, r), (h, r), (h, 0)], m, 48)
    post(F(0, 37, -14), [(0, 39), (123, 39)], "limestone", 48)
    for i in range(-4, 5):
        a = i * 0.29
        for y, h in [(40, 59), (105, 25), (136, 23)]:
            c = F(sin(a) * 39, y, -14 + 39 * cos(a))
            post(c, [(0, 1.25), (h, 1.25)], "stone", 8)
        for y in [69, 97, 134]:
            lamp(F(42 * sin(a), y, -14 + 42 * cos(a)), [1, 0.7, 0.3], 2)
    # Individual letters follow the curve of the cornice.
    for j, ch in enumerate("CASINO"):
        a = (j - 2.5) * 0.322
        T = Frame(F(42 * sin(a), 59, -14 + 42 * cos(a)), F.a - a)
        raised(
            T, 0, 0, -3.5, 10.5 if ch != "I" else 3.3, 19, ch, 4.7, "night", "cobalt"
        )
    for k in range(39):
        a = (k - 19) * 0.061
        post(
            F(51.6 * sin(a), 25.5, -14 + 51.6 * cos(a)),
            [(-0.8, 0), (-0.57, 0.57), (0, 0.8), (0.57, 0.57), (0.8, 0)],
            "!gold",
            10,
        )
    lamp(F(0, 22, 31), [1, 0.56, 0.09], 19)
    # The theatre's gridded tower and paired arches stand closer to the road.
    frontage([-408, 0, 890], 0, 166, 5, "brownbrick", "stone", None, False)
    frontage([-332, 0, 1097], pi / 2, 415, 5, "brownbrick", "stone", None, False)
    frontage([-332, 0, 1433], pi / 2, 165, 5, "ivory", "cobalt", ("scarlet", "saffron"))
    frontage(
        [-550, 0, 1355], -pi / 2, 324, 5, "goldbrick", "bottle", ("scarlet", "saffron")
    )
    hotel_wing([-441, 0, 1515], pi, 220, (-101, -41))
    A = Frame([-551, 0, 1113], -pi / 2)
    A.box(0, 79, -43, 161, 158, 86, "brownbrick")
    A.fence(-81, 1, 81, 1, 3)
    A.fence(81, 1, 81, -87, 2)
    for T, w in [(A, 160), (Frame([-593, 0, 1032.5], pi), 85)]:
        for x in np.arange(-w / 2 + 12, w / 2, 25):
            T.face(x, 14, 0.3, 20, 24, "sash")
            for dx in [-10.6, 10.6]:
                T.box(x + dx, 14, 0.9, 1.4, 24, 1.8, "stone")
            for y in range(37, 142, 27):
                T.pane(x, y + 6, 0.3, 10.2, 1.5, 9, "ticketglass")
                T.arch(x, y + 6, 2, 10, 1.6, "limestone", 14, 1.5, 2)
                T.box(x, y - 3.4, 1.4, 25, 1.4, 2.8, "limestone")
                for dx, h in [(-10.8, 9), (0, 23), (10.8, 9)]:
                    bar = (1.6, h, 2) if dx else (0.8, h, 1.2)
                    T.box(x + dx, y - 3 + h / 2, 0.9, *bar, "stone")
                T.box(x, y + 6, 0.85, 20, 0.8, 1.1, "stone")
        for y, h, mat in [
            (4, 7, "plinth"),
            (25, 4, "stone"),
            (29, 2, "turquoise"),
            (32, 1, "!ice"),
            (35, 2, "patina"),
            (145, 5, "mahogany"),
            (151, 5, "stone"),
            (156, 3, "limestone"),
        ]:
            T.box(0, y, 2, w, h, 6, mat)
    # Portal onto the west stair.
    F = Frame([-331, 0, 1329], -pi / 2)
    F.box(0, 91, -9, 91, 119, 23, "ivory")
    F.face(0, 61, 3, 85, 34, "ticketglass", (3, 1))
    # The side toward the casino is a front like those next to it.
    G = Frame([-351.5, 0, 1329], pi / 2)
    G.face(0, 61, 0.3, 85, 34, "ticketglass")
    for x in np.linspace(-42.5, 42.5, 6):
        G.box(x, 61, 0.7, 1.6, 34, 1.6, "stone")
    for y, h, d in [(33, 3, 3), (43, 1.2, 1.5), (79.5, 3, 3), (114, 1.6, 1.4)]:
        strip(G, 0, y, d, 91, h, d, "limestone")
    for y, h, d in [(147, 4, 3), (151, 3, 5), (153, 1.4, 6)]:
        G.box(0, y, d / 2 - 2, 91, h, d + 4, "limestone")
    for i in range(4):
        x = (i - 1.5) * 22
        for y in [97, 130]:
            G.face(x, y, 0.3, 15, 24, "sash")
            strip(G, x, y - 12.7, 2.2, 18, 1.4, 2.2, "cobalt")
            strip(G, x, y + 12.5, 1.5, 18, 1.2, 1.5, "cobalt")
            for s in [-1, 1]:
                strip(G, x + s * 8, y, 1, 1, 24, 1, "cobalt")
    for x in [-40, -14, 14, 40]:
        F.box(x, 61, 4, 2, 37, 3, "stone")
        for s in [-1, 1]:
            F.rod((x - 12, 61 + s * 16, 4), (x + 12, 61 - s * 16, 4), 0.65, "limestone")
    for s in [-1, 1]:
        F.box(30 * s, 16, 0, 12, 32, 10, "limestone")
        F.fence(30 * s, -28, 30 * s, 5, 10)
    for z in [1084, 1318, 1448]:
        lamp([-360, 30, z], [1, 0.6, 0.36], 12)


def balustrade(a, b, n):
    a, b = np.array(a), np.array(b)
    for h, r, m in [(0, 1.3, "mahogany"), (11, 1.1, "wainscot"), (12, 0.48, ":brass")]:
        beam(a + [0, h, 0], b + [0, h, 0], r, m, 8)
    for j in range(n + 1):
        c = a + (b - a) * (j / n)
        if j in (0, n):
            block(c + [0, 6, 0], [3, 14, 3], "mahogany")
            block(c + [0, 13, 0], [3.82, 1.5, 3.82], "wainscot")
        else:
            post(
                c,
                [(0, 0.74), (2, 0.74), (3, 0.49), (6, 0.93), (9, 0.42), (11, 0.68)],
                "wainscot",
                8,
            )


def atrium():
    # A carved flight with an olive runner climbs west to the pool gallery.
    for j in range(20):
        x = -285 - 2.75 * (j + 0.5)
        h = 39 * (j + 1) / 20
        block([x, h - 3, 1739], [2.75, 6, 44], "limestone", tag=101)
        block([x, h - 0.8, 1739], [3.1, 1.75, 30], "olive")
        block([x + 1.4, h, 1739], [0.42, 0.32, 43], "wainscot")
        for z in [1725, 1753]:
            block([x, h + 0.2, z], [3.5, 0.3, 1], ":brass")
    for z in [1717, 1761]:
        beam([-285, 0, z], [-340, 37, z], 2.3, "marble", 8)
        balustrade([-285, 2, z], [-340, 39, z], 14)
        wall(-313, z, 58, 3)
    block([-348, 36, 1739], [16, 6, 44], "limestone", tag=101)
    balustrade([-356, 39, 1717], [-356, 39, 1761], 10)
    wall(-356, 1739, 2, 46)
    for z in [1717, 1761]:
        balustrade([-340, 39, z], [-356, 39, z], 4)
        wall(-348, z, 16, 2)
    for z in [1716, 1762]:
        for j in range(20):
            block([-286.4 - 2.75 * j, 1.35 + 1.95 * j, z], [2.8, 1.1, 2.9], "wainscot")
    # The balcony above the pool exit leaves the ground-level route clear.
    block([-391, 36, 1751], [70, 6, 24], "limestone")
    balustrade([-425, 39, 1739], [-357, 39, 1739], 15)
    block([-301, 36, 1621], [77, 6, 46], "limestone")
    balustrade([-339, 39, 1644], [-264, 39, 1644], 17)
    for x in [-319, -298, -277]:
        block([x, 7, 1640], [21, 14, 8], "wainscot")
        block([x, 7, 1644], [17, 10, 1], "mahogany")
        block([x, 7, 1644.6], [15, 8, 0.6], "wainscot")
        block([x, 14, 1640], [21, 1.4, 10], "marble")
        block([x - 10, 8, 1645], [1.6, 16, 1.7], ":brass")
    wall(-298, 1640, 65, 11)
    block([-298, 21.5, 1599.4], [67, 14.5, 4.8], "wainscot")
    for i in range(16):
        for j in range(4):
            block([-328 + i * 4, 17 + j * 3, 1601], [3.5, 2.5, 3], "mahogany")
    for x in [-422]:
        A = Frame([x, 0, 1684], -pi / 2 if x < -400 else pi / 2)

        for u in [-19, 19]:
            A.box(u, 14, 0, 31, 28, 3, "night")
            for v in [-7.5, 7.5]:
                A.box(u + v, 14, 2, 14.7, 27, 2, "silver")
                A.box(u + v, 15, 3, 10, 20, 0.5, "turquoise")
                A.box(u + v, 15, 3.1, 8.6, 18.6, 0.6, "silver")
            for v in [-16, 16]:
                A.box(u + v, 14, 2, 3, 28, 5, "ochre")
                for y in [2, 26]:
                    A.box(u + v, y, 2, 4, 2, 6, ":brass")
            A.box(u, 29, 2, 37, 2, 6, "bottle")
            A.box(u, 31, 2, 39, 2, 7, ":brass")
        A.fence(-38, 4, 38, 4, 4)
    for x in [-326, -270]:
        for y, w, h, m in [
            (13, 4, 26, "marble"),
            (26, 6, 2, "mahogany"),
            (28, 8, 2, ":brass"),
        ]:
            block([x, y, 1639], [w, h, 7], m)
    for y, d, h, m in [
        (26, 13, 2, "mahogany"),
        (28, 16, 1, ":brass"),
        (30, 15, 3, "wainscot"),
        (32, 17, 1, "bottle"),
    ]:
        block([-298, y, 1639], [60, h, d], m)
    for x in [-343, -263]:
        block([x, 14, 1642], [6, 28, 7], "porcelain")
        for y, h, mat in [
            (2, 3, "jade"),
            (4, 1, ":brass"),
            (26, 2, "jade"),
            (28, 1, ":brass"),
        ]:
            block([x, y, 1642], [8, h, 9], mat)
        wall(x, 1642, 6, 7)
    for x in [-399, -342, -274]:
        for z in [1626, 1695, 1767]:
            lamp([x, 45, z], [1, 0.82, 0.52], 17)


def hotel():
    # Sunlit atrium and two covered approaches.
    floor(-425, 1597, -238, 1792, 0, "jade")
    floor(-400, 1511, -340, 1601, 0.16, "marble")
    floor(-241, 1655, -167, 1715, 0.16, "marble")
    for x in [-400, -340]:
        block([x, 15, 1556], [3, 31, 88], "stone")
        wall(x, 1556, 3, 80)
    for z in [1655, 1715]:
        block([-208, 15, z], [67, 31, 3], "stone")
        wall(-208, z, 67, 3)
    for y, h, d, mat in [(5, 10, 1, "wainscot"), (10.4, 0.9, 1.5, ":brass")]:
        for s in [-1, 1]:
            block([-370 + 28.5 * s, y, 1556], [d, h, 88], mat)
            block([-208, y, 1685 + 28.5 * s], [67, h, d], mat)
    block([-370, 29, 1556], [61, 2, 88], ":walnut")
    block([-207, 29, 1685], [73, 2, 60], ":walnut")
    for r in [-1, 1]:
        block([-370 + 21 * r, 27.8, 1556], [1, 0.6, 84], "!ivory")
        block([-207, 27.8, 1685 + 21 * r], [73, 0.6, 1], "!ivory")
    for x, z, a, w in [
        (-427, 1695, -pi / 2, 200),
        (-411, 1597, 0, 26),
        (-289, 1597, 0, 103),
        (-238, 1626, pi / 2, 59),
        (-238, 1754, pi / 2, 78),
        (-416, 1792, pi, 23),
        (-294, 1792, pi, 110),
    ]:
        F = Frame([x, 0, z], a)
        F.fence(-w / 2, 0, w / 2, 0)
        F.box(0, 35, -2, w, 70, 4, "porcelain")
        for y, h, d, mat in [
            (2, 4, 2, "jade"),
            (4.5, 1, 3, ":brass"),
            (31, 2, 3, "bottle"),
            (32.5, 1, 3, ":brass"),
            (38, 2, 4, "jade"),
            (64, 3, 4, "bottle"),
            (66, 1, 5, ":brass"),
            (68, 2, 6, "bottle"),
        ]:
            F.box(0, y, 0.5, w, h, d, mat)
    for x, z, a, w in [
        (-370, 1597, 0, 60),
        (-238, 1685, pi / 2, 60),
        (-377, 1792, pi, 56),
    ]:
        F = Frame([x, 0, z], a)
        F.box(0, 50, 0, w, 44, 6, "porcelain")
        for y in [30, 38, 66]:
            F.box(0, y, 0, w, 1.3, 9, ":brass")
    block([-332, 72, 1694], [192, 5, 201], ":walnut")
    for x in range(-412, -241, 31):
        block([x, 68, 1694], [2, 3, 193], ":brass")
    for z in range(1610, 1790, 33):
        block([-332, 68, z], [188, 3, 2], ":brass")
    hotel_wing([-340, 0, 1797], 0, 368, (-65, -9))
    for s in [-1, 1]:
        hotel_wing([-340 + s * 185, 0, 1905], s * pi / 2, 222, None, False)
    # Outer face of the eastern wing seen from the seafront.
    hotel_wing([-136, 0, 1904], -pi / 2, 225)
    for s in [-1, 1]:
        F = Frame([-340 + 184 * s, 0, 1862], s * pi / 2)
        for j in range(3):
            F.face(26 * j, 16, 0.3, 24, 22, "sash")
            for y, d in [(4.4, 2), (27.6, 1.4)]:
                strip(F, 26 * j, y, d, 26, 1.4, d, "stone")
            for u in [-12.5, 12.5]:
                strip(F, 26 * j + u, 16, 1.2, 1, 22, 1.2, "stone")
    for b in [
        (-523, 1791, -155, 1870),
        (-523, 1970, -155, 2019),
        (-523, 1870, -440, 1970),
        (-240, 1870, -155, 1970),
    ]:
        floor(*b, 0, "pooltile", 105)
    floor(-440, 1870, -240, 1970, -14, "mosaic", 774)
    for x in [-440, -240]:
        for j in range(3):
            block(
                [x + (3 + 6 * j) * (1 if x == -440 else -1), -8.75 - 2 * j, 1920],
                [6, 10.5 - 4 * j, 44],
                "mosaic",
                0,
                773,
            )
        quad(
            [x, -7, 1920],
            [0, 0, 100 if x == -240 else -100],
            [0, 14, 0],
            "mosaic",
            tag=774,
        )
    for z in [1870, 1970]:
        quad(
            [-340, -7, z],
            [200 if z == 1870 else -200, 0, 0],
            [0, 14, 0],
            "mosaic",
            tag=774,
        )
    for x in [-491, -430, -365, -311, -248, -190]:
        palm(x, 2007, rng.uniform(57, 76))
    for x in [-495, -194]:
        for z in [1848, 1932]:
            palm(x, z, 60)
    block([-340, -9.2, 2068], [412, 16.9, 94], "sand")
    block([-340, -9.6, 2116], [414, 17.6, 4], "stone")
    for j in range(14):
        palm(-481 + j * 24, 2055 + abs(9 - j) * 4, rng.uniform(60, 91))
    block([-340, -8, 2019], [373, 17, 6], "plinth")
    block([-340, 6, 2018], [366, 12, 2], "stone")


def transit():
    from links import bridge_steps, tower, shaft, galleries

    bridge_steps()
    shaft()
    galleries()
    tower()
    # Concrete stormwater galleries. Shallow pipes and a steel maintenance deck.
    for x, z0, z1, y, r in [(915, 802, 1305, -220, 9), (1025, 612, 889, -193, 21)]:
        Z = (z0 + z1) / 2
        D = z1 - z0
        floor(x - r, z0, x + r, z1, y, "grate", 111)
        floor(x - 33, z0, x + 33, z1, y - 4, "ocean", 0)
        block([x, y + 37, Z], [70, 4, D], "cement")
        for j, z in enumerate(range(z0 + 18, z1 - 6, 38)):
            for s in [-1, 1]:
                block([x + s * 24, y + 31, z], [9, 2, 31], "grate")
                for u in [-3.6, 3.6]:
                    for v in [-13, 13]:
                        block([x + s * 24 + u, y + 33.6, z + v], [0.4, 4, 0.4], "silver")
                for t in [-1, 1]:
                    block([x + s * 24 + t * 4.5, y + 30, z], [0.64, 1, 32], "silver")
            if x == 1025:
                block([x, y + 0.12, z], [16, 0.18, 18], "grate" if j % 2 else "rust")
            else:
                for s in [-1, 1]:
                    block([x + s * 9, y + 1, z], [1.2, 1.8, 37], "cement")
            lamp([x, y + 27, z], [0.62, 0.78, 0.94], 11)
        for s in [-1, 1]:
            block([x + s * 34, y + 14, Z], [3, 47, D], "cement")
            if x == 1025 and s == 1:
                block([x, y + 14, Z + D * s / 2], [68, 47, 3], "brick")
            for k in range(3):
                a = [x + s * (26 + k * 2), y + 5 + k * 9, z0]
                beam(a, [a[0], a[1], z1], 3.4 if k == 0 else 2.25, "pipe", 12)
                for z in range(z0 + 14, z1, 52):
                    r0 = 3.4 if k == 0 else 2.25
                    beam([a[0], a[1], z], [a[0], a[1], z + 2.5], r0 + 0.49, "rust", 12)
                    for t in [-0.4, 2.5]:
                        beam(
                            [a[0], a[1], z + t],
                            [a[0], a[1], z + t + 0.4],
                            r0 + 0.74,
                            "silver",
                            12,
                        )
            for z in range(z0 + 4, z1, 29):
                block([x + s * r, y + 5, z], [0.63, 10, 0.7], ":brass")
                for k in [4, 14, 23]:
                    post([x + 27 * s, y + k, z], [(0, 1.2), (4, 1.2)], ":iron", 6)
            block([x + s * r, y + 10, Z], [0.69, 0.72, D], ":brass")
        for z in range(z0 + 10, z1, 42):
            F = Frame([x, y, z])
            for side in [-1, 1]:
                F.rod((side * 32, 23, 0), (side * 19, 35, 0), 1.42, "cement")
                F.box(side * 31, 10, 0, 2.1, 26, 4, "cement")
            F.box(0, 35, 0, 64, 3, 3, ":iron")
        for z in [z1 - 2] if x == 1025 else []:
            F = Frame([x, y, z], pi if z > z1 - 3 else 0)
            F.box(0, 15, -0.3, 29.2, 7.2, 0.5, ":iron")
            F.text(0, 15, 0, 28, 6, "SERVICE  ACCESS", 3)
            lamp(F(0, 20, 9), [1, 0.23, 0.075], 6)


def city():
    terminal()
    avenue()
    plaza()
    casino()
    hotel()
    transit()
    land()
    furniture()
    finish()
    atrium()
    block([0, 0, 0], [16000] * 3, ":sky")
    everything = gather()
    # Leave the pool basin open.
    omit = (everything[2] == "pooltile") & (everything[3] == 100)
    return [v[~omit] for v in everything]


if __name__ == "__main__":
    p, t, m, g, n = city()
    np.save("normals.npy", n.astype("f"))
    print("scene", len(p), len(lights), len(seats), len(signs), sorted(set(m)))
    pickle.dump((p, t, m, g, seats, solids, lights, signs), open("scene.pkl", "wb"))
