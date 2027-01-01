"""Limestone headhouse, iron and glass train hall and western exit."""

from base import *


def clock(F, x, y, z, r):
    F.rod((x, y, z - 3), (x, y, z + 0.05), r * 1.16, ":brass", 48)
    F.arch(x, y, z, r, r * 0.15, ":brass", 48)
    for j in range(48):
        a = j * pi / 24
        b = (j + 1) * pi / 24

        def at(k, s, d):
            return F(x + r * s * cos(k), y + r * s * sin(k), z + d)

        f = [[0, 1, 2], [0, 2, 3]]
        add(
            [[F(x, y, z + 0.2), at(a, 1, 0.2), at(b, 1, 0.2)]],
            [[[0, 0], [1, 0], [1, 1]]],
            ":bone",
        )
        add(
            np.array(
                [at(a, 1, 0.1), at(a, 1.17, 0.1), at(b, 1.17, 0.1), at(b, 1, 0.1)]
            )[f],
            np.array([[0, 1], [1, 1], [1, 0], [0, 0]])[f],
            ":brass",
        )
        if j % 4 == 0:
            beam(at(a, 0.73, 0.4), at(a, 0.92, 0.4), r * 0.04, ":iron", 5)
    for a, s in [(pi * 0.86, 0.57), (pi * 0.18, 0.82)]:
        beam(at(a, -0.12, 0.56), at(a, s, 0.56), r * 0.046, ":iron")
    lamp(F(x, y, z + 4), [1, 0.78, 0.34], 2.8)


def column(F, x, z, y, top, r):
    # The entrance shafts are coursed stone, with mahogany bands at both ends.
    c = F(x, y, z)
    h = top - y
    for dy, w, t, mat in [
        (1, 2.8, 2, "mahogany"),
        (2.6, 2.5, 1.2, "terracotta"),
        (h - 1, 2.8, 2, "mahogany"),
        (h - 2.6, 2.55, 1.3, "terracotta"),
    ]:
        F.box(x, y + dy, z, w * r, t, w * r, mat)
    post(
        c,
        [
            (3, r * 1.21),
            (3.8, r * 1.21),
            (4.4, r),
            (h - 4.5, r * 0.93),
            (h - 4, r * 1.15),
            (h - 3, r * 1.15),
        ],
        "limestone",
        24,
    )
    for t in np.arange(10, h - 6, 8):
        post(
            c,
            [
                (t, r * (1 - 0.07 * (t - 4.4) / (h - 8.9)) + 0.11),
                (t + 0.2, r * (1 - 0.07 * (t - 4.4) / (h - 8.9)) + 0.11),
            ],
            "stone",
            24,
            False,
        )
    wall(*c[[0, 2]], 2 * r, 2 * r)


def terminal():
    F = Frame([36, 0, 1395], ang)
    B = F.box
    # Broad flight and recessed landing. The end pylons extend to the sidewalk.
    for i in range(13):
        z = 53 - 4 * i
        B(0, i + 1, z, 152, 2 * i + 2, 4, "limestone", 101)
        B(0, 2 * i + 1.8, z + 2, 152.2, 0.62, 0.54, "terracotta")
    F.floor(0, 26, -6.5, 154, 19, "terrazzo", 101)
    for s in [-1, 1]:
        B(s * 94, 71, -6, 36, 142, 88, "limestone")
        B(s * 101, 59, 45, 18, 118, 15, "limestone")
        for d in [-8, 8]:
            B(s * 101 + d, 79, 52.73, 1.2, 56, 1.3, "ashlar")
            B(s * 101 + d, 21, 52.73, 1.2, 25, 1.3, "ashlar")
        for h in [53, 106]:
            B(s * 101, h, 52.9, 18, 1.3, 1.8, "ashlar")
        for y, h, w, d, mat in [
            (3, 6, 24, 22, "terracotta"),
            (8, 3, 22, 21, "stone"),
            (35, 2, 21, 19, "mahogany"),
            (41, 10, 21, 19, "terracotta"),
            (47, 2, 22, 20, "mahogany"),
            (50, 2, 21, 20, "ashlar"),
            (108, 2, 22, 20, "mahogany"),
            (114, 9, 21, 21, "terracotta"),
            (120, 2, 23, 22, "mahogany"),
            (123, 4, 24, 22, "ashlar"),
        ]:
            B(s * 101, y, 45, w, h, d, mat)
        for y in [25, 66, 83, 98]:
            B(s * 101, y, 52.55, 17, 0.22, 0.33, "stone")
        for j in range(11):
            B(s * 74, 1.5 + j, 51 - 4 * j, 7, 3 + 2 * j, 4, "limestone")
            B(s * 74, 3.3 + 2 * j, 51 - 4 * j, 7.8, 0.58, 4.3, "stone")

        F.fence(s * 74, 55, s * 74, -15, 5)
        F.fence(s * 74, 54, s * 112, 54, 3)
        for y, h, w, d, mat in [
            (2, 4, 37, 17, "terracotta"),
            (37, 3, 36, 10, "mahogany"),
            (44, 11, 37, 11, "terracotta"),
            (51, 2, 38, 12, "mahogany"),
            (111, 3, 37, 13, "terracotta"),
            (117, 9, 38, 11, "mahogany"),
            (124, 3, 39, 13, "terracotta"),
            (137, 4, 39, 10, "stone"),
            (142, 3, 42, 16, "ashlar"),
        ]:
            B(94 * s, y, 37, w, h, d, mat)
        column(F, s * 44, 27, 12, 100, 5.6)
        column(F, s * 84, 43, 0, 100, 5.6)
        B(s * 44, 9, 27, 14, 6, 14, "mahogany")
        for z in [-39, -63]:
            column(F, s * 35, z, 26, 94, 5.3)
        for z, y in [(37, 24), (4, 48), (-50, 66)]:
            lamp(F(s * 46, y, z), [1, 0.72, 0.43], 12)
        B(s * 96, 75, -76, 92, 150, 104, "limestone")
        F.fence(s * 49, -16, s * 49, -97, 3)
        B(s * 64, 51, -19, 28, 54, 8, "limestone")
        B(s * 65, 79, -18, 31, 4, 10, "mahogany")
    # Banded entablature with four inset stone roundels and cast raised lettering.
    B(0, 117, 15, 167, 34, 74, "limestone")
    for y, h, w, d, mat in [
        (100, 2, 170, 75, "ashlar"),
        (102, 3, 174, 77, "stone"),
        (106, 4, 171, 76, "limestone"),
        (109, 1.1, 169, 76, "mahogany"),
        (110, 0.8, 170, 77, "ochre"),
        (126, 1, 169, 76, "mahogany"),
        (128, 2, 172, 77, "stone"),
        (131, 3, 177, 80, "limestone"),
        (134, 2, 181, 81, "stone"),
    ]:
        B(0, y, 15, w, h, d, mat)
    for x in [-76, -61, 61, 76]:
        B(x, 118, 52.3, 14.6, 15.2, 2, "stone")
        B(x, 118, 53.3, 13.1, 13.1, 1, "limestone")
        for a in np.arange(0, 2 * pi - 0.001, pi / 12):
            F.rod(
                (x + 4.9 * cos(a), 118 + 4.9 * sin(a), 54),
                (x + 4.9 * cos(a + pi / 12), 118 + 4.9 * sin(a + pi / 12), 54),
                0.55,
                "stone",
                6,
            )
            if abs(sin(4 * a)) < 0.01:
                F.rod(
                    (x, 118, 54),
                    (x + 3.7 * cos(a), 118 + 3.7 * sin(a), 54),
                    0.75,
                    "ashlar",
                    6,
                )
    B(0, 118, 52.8, 106, 14, 1.5, "limestone")
    raised(F, 0, 118, 53.55, 94, 8.4, "SS CENTRAL STATION", 1.25, "olive", "mahogany")
    for x in [-41, 0, 41]:
        lamp(F(x, 124, 62), [1, 0.88, 0.55], 7)
    for x in range(-77, 78, 5):
        B(x, 104, 53, 2.8, 2.8, 2.5, "limestone")
    # Upper frieze and visible vault behind the recessed parapet.
    B(0, 157, -37, 180, 44, 52, "limestone")
    for j in range(6):
        B(
            0,
            167 + j * 2.6,
            -37,
            187 + j,
            1.6,
            54 + j,
            "terracotta" if j % 2 else "mahogany",
        )
    for x in range(-84, 85, 6):
        B(x, 157, -10, 3.2, 15, 2.6, "terracotta")
    for i in range(18):
        a = i * pi / 18
        b = a + pi / 18
        u = np.array([60 * (cos(b) - cos(a)), 36 * (sin(b) - sin(a)), 0])
        c = F(30 * (cos(a) + cos(b)), 181 + 18 * (sin(a) + sin(b)), -55)
        quad(c, u @ F.R, [0, 0, 72] @ F.R, "roof")
        F.rod(
            (60 * cos(a), 181 + 36 * sin(a), -19),
            (60 * cos(b), 181 + 36 * sin(b), -19),
            1.4,
            "mahogany",
        )
        add(
            [
                [
                    F(0, 181, -19),
                    F(60 * cos(a), 181 + 36 * sin(a), -19),
                    F(60 * cos(b), 181 + 36 * sin(b), -19),
                ]
            ],
            [
                [
                    [0.5, 1],
                    [0.5 + 0.5 * cos(a), 1 - sin(a)],
                    [0.5 + 0.5 * cos(b), 1 - sin(b)],
                ]
            ],
            "roof",
        )
    for i in range(-9, 10):
        h = 36 * math.sqrt(1 - (i / 10) ** 2)
        B(i * 6, 181 + h / 2, -18, 1.6, h, 2, "mahogany")
    B(0, 145, -44, 215, 30, 62, "limestone")
    for y, w, d, mat in [
        (143, 218, 65, "mahogany"),
        (146, 220, 68, "terracotta"),
        (157, 218, 68, "terracotta"),
        (161, 225, 73, "mahogany"),
    ]:
        B(0, y, -44, w, 3, d, mat)
    B(0, 98, -55, 157, 8, 82, "limestone")
    B(0, 95, -54, 153, 2, 83, "mahogany")
    B(0, 96, -13, 152, 7, 2, "terracotta")
    for x in range(-70, 71, 5):
        B(x, 96, -11, 2, 6, 2, "stone")
    for z in range(-87, -20, 13):
        B(0, 93.7, z, 105, 0.55, 0.55, "stone")
        for x in [-25, 25]:
            B(x, 93.45, z, 1, 0.45, 12.9, "stone")
    for j in range(20):
        B(0, 27 + 2 * j, -18 - j * 4, 98, 2, 4, "limestone", 101)
        B(0, 27.8 + 2 * j, -15.96 - j * 4, 98.2, 0.62, 0.44, "terracotta")
    for j in range(7):
        for i in range(12):
            x = (i - 5.5) * 12
            B(
                x,
                98.8,
                46 - 9 * j,
                11.9,
                0.46,
                8.9,
                "terrazzo" if (i + j) % 2 else "limestone",
            )
    # Station concourse, glass-block ticket islands, balcony and tall clock case.
    F.floor(0, 66, -182, 256, 172, "terrazzo", 102)
    B(0, 31, -183, 256, 69.8, 170, "ashlar")
    B(0, 100, -269, 264, 200, 5, "limestone")
    F.fence(-128, -265, 128, -265, 3)
    for s in [-1, 1]:
        for lo, hi in [(-268, -96)] if s > 0 else [(-268, -168), (-119, -96)]:
            z = (lo + hi) / 2
            B(s * 129, 104, z, 5, 192, hi - lo, "limestone")
            F.fence(s * 125, lo, s * 125, hi)
            for y, h, mat in [
                (69, 6, "mahogany"),
                (73, 1, "terracotta"),
                (182, 6, "mahogany"),
                (186, 1, "stone"),
            ]:
                B(s * 126, y, z, 4, h, hi - lo, mat)
        B(s * 88, 84, -98, 80, 37, 5, "limestone")
        F.fence(s * 49, -96, s * 128, -96)
        B(s * 98, 191, -181, 64, 6, 174, "mahogany")
        for z in range(-260, -90, 19):
            B(s * 98, 187, z, 64, 3, 2, "terracotta")
            B(s * 98, 185, z, 64, 1, 1, "ashlar")
        for x in [71, 96, 121]:
            B(s * x, 187, -182, 2, 3, 172, "terracotta")
        # Side stair which the game uses to suggest the raised platform.
        for j in range(25):
            x = s * (62 + j * 2.62)
            B(x, 67 + j, -239, 2.62, 2 * j + 2, 52, "limestone")
            B(x, 66.5 + j, -212, 2.62, 1 + 2 * j, 3, "mahogany")
            B(x - 0.1 * s, 68 + 2 * j, -239, 2.9, 0.42, 53, "ashlar")
        F.rod((s * 61, 76, -211), (s * 127, 126, -211), 1.9, "terracotta")
        for j in range(12):
            F.rod(
                (s * (62 + j * 5.6), 67 + j * 4.26, -211),
                (s * (62 + j * 5.6), 76 + j * 4.26, -211),
                0.72,
                "mahogany",
            )
        F.fence(s * 62, -210, s * 128, -210, 4)
        F.fence(s * 61, -210, s * 61, -265, 3)
        x = s * 48
        for z in [-206, -181]:
            B(x, 72, z, 39, 12, 10, "mahogany")
            B(x, 78, z, 41, 2, 12, "marble")
            B(x, 92, z - 3, 37, 27, 3, "ticketglass")
            for q in range(-16, 17, 4):
                B(x + q, 92, z - 1.37, 0.32, 24, 0.42, "olive")
            for q in [83, 87, 91, 95, 99, 103]:
                B(x, q, z - 1.45, 36, 0.29, 0.4, "olive")
            for y in (80, 92, 105, 107):
                B(x, y, z - 3, 39, 1.3, 5, "terracotta")
            for dx in [-18, 18]:
                B(x + dx, 88, z - 3, 2, 44, 5, "mahogany")
            F.fence(x - 20, z, x + 20, z, 12)
        B(x, 72, -194, 6, 12, 25, "mahogany")
        F.fence(x, -207, x, -180, 8)
        lamp(F(x, 113, -162), [1, 0.77, 0.5], 28)
    for y, h, mat in [
        (70, 8, "mahogany"),
        (74, 1, "terracotta"),
        (141, 3, "stone"),
        (154, 3, "mahogany"),
        (185, 6, "terracotta"),
    ]:
        B(0, y, -264, 258, h, 6, mat)
    for x in range(-122, 123, 5):
        B(x, 148, -261, 1.9, 12, 2, "mahogany")
        B(x, 151, -261, 2.7, 2, 3, "terracotta")
    B(0, 114, -215, 26, 96, 19, "mahogany")
    F.fence(-16, -215, 16, -215, 23)
    for x in [-12, -9.8, 9.8, 12]:
        B(x, 114, -205, 1.15, 94, 2, "ashlar")
    for y, w, h, mat in [
        (68, 36, 4, "plinth"),
        (72, 33, 3, "stone"),
        (159, 29, 2, "ashlar"),
        (162, 32, 3, "terracotta"),
    ]:
        B(0, y, -215, w, h, 24, mat)
    for x in np.arange(-8, 8.1, 2.0):
        B(x, 108, -205.1, 0.65, 66, 1.4, "wainscot")
    for x in [-9, 9]:
        B(x, 112, -204.7, 0.48, 80, 1.1, ":brass")
    clock(F, 0, 148, -203, 8.1)
    # Steel ribs and deep blue glazing. Close the gable ends above the walls.
    for z in [-266, -94]:
        B(0, 149, z, 257, 94, 3, "limestone")
        for y in (105, 184, 190):
            B(0, y, z, 259, 3, 7, "mahogany")
        for j in range(20):
            a, b = j * pi / 20, (j + 1) * pi / 20
            add(
                [
                    [
                        F(0, 194, z),
                        F(70 * cos(a), 194 + 28 * sin(a), z),
                        F(70 * cos(b), 194 + 28 * sin(b), z),
                    ]
                ],
                [
                    [
                        [0.5, 1],
                        [0.5 + 0.5 * cos(a), 1 - sin(a)],
                        [0.5 + 0.5 * cos(b), 1 - sin(b)],
                    ]
                ],
                "skylight",
            )
    for j in range(20):

        def arch(a, z):
            return F(70 * cos(a), 194 + 28 * sin(a), z)

        a, b = j * pi / 20, (j + 1) * pi / 20
        q = np.array([arch(a, -270), arch(b, -270), arch(b, -92), arch(a, -92)])
        add(
            q[[[0, 1, 2], [0, 2, 3]]],
            np.array([[[0, 0], [1, 0], [1, 7]], [[0, 0], [1, 7], [0, 7]]]),
            "skylight",
        )
        for z in range(-269, -88, 29):
            beam(arch(a, z), arch(b, z), 1.08, ":iron", 6)
        beam(arch(a, -270), arch(a, -92), 0.49, ":iron", 6)
    for x in [-55, 55]:
        lamp(F(x, 132, -167), [0.61, 0.79, 1], 42)

    # The west exit connects the concourse to Casino Park.
    A = F(-128, 0, -143)
    x, z = A[0], A[2]
    F.floor(-139, 66, -143, 24, 49, "terrazzo", 102)
    floor(x - 44, z - 16, x, z + 27, 65.92, "terrazzo", 102)
    for j in range(33):
        b = x - 44 - (j + 0.5) * 3.9
        block([b, 65 - j * 2, z + 5], [3.9, 2, 42], "stone", 0, 102)
        for s in [-1, 1]:
            block([b, 69 - j * 2, z + 5 + s * 21], [3.9, 12, 1], "copper")
    for s in [-1, 1]:
        a = z + 5 + 21 * s
        barrier([x + 6, a], [x - 173, a], 3)
        beam([x - 44, 76, a], [x - 173, 10, a], 0.82, ":brass")
        block([x - 87, 35, a], [180, 76, 2], "brick")
        block([x - 87, 117.5, a], [186, 83, 3], "ashlar")
        # A row of tall windows over the steps, each in a frame of stone.
        block([x - 87, 85, a], [186, 22, 2.4], "ashlar")
        for h, t, d in [(74.2, 1.6, 4.4), (96, 1.6, 4)]:
            block([x - 87, h, a], [186, t, d], "stone")
        for i in range(8):
            b = x - 167 + i * 22
            quad([b, 85, a - s * 1.3], [-18 * s, 0, 0], [0, 20, 0], "windows")
            quad([b, 85, a + s * 1.3], [18 * s, 0, 0], [0, 20, 0], "windows")
            for u in (-9.6, 9.6):
                block([b + u, 85, a], [1.6, 20.5, 3.6], "stone")
    block([x - 87, 150, z + 5], [186, 4, 48], "copper")
    for t in [0.1, 0.4, 0.7, 0.95]:
        lamp([x - 44 - 128 * t, 88 - 66 * t, z + 5], [1, 0.59, 0.31], 13)
    print("west steps", x, z)
