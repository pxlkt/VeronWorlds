"""Walkable links from the waterfront to the elevated deck and the two drains."""

from base import *


def bridge_steps():
    # The cinema world needs an unbroken walking route to the upper deck.
    for j in range(25):
        x = 270 + 4 * j
        block([x, 1 + j, 1606], [4, 2 * (j + 1), 34], "limestone", tag=110)
        block([x - 1.95, 1.65 + j * 2, 1606], [0.45, 0.43, 34.1], ":brass")
    for z in [1589, 1623]:
        for j in range(0, 25, 2):
            block([270 + 4 * j, 7 + 2 * j, z], [1, 11, 1], "silver")
        beam([268, 12, z], [368, 62, z], 0.83, "turquoise")
        barrier([268, z], [368, z], 2)
    floor(368, 1589, 415, 1623, 50, "terrazzo", 110)
    block([391.5, 48.9, 1606], [47, 2, 34], "marble")
    post(
        [400, -17, 1606], [(0, 31), (66, 31), (66.95, 30), (66.95, 0)], "turquoise", 24
    )
    for j in range(12):
        y = j * 4
        post([400, y, 1606], [(0, 31), (1, 32), (3, 32), (4, 31)], ":brass", 24, False)
    for j in range(8):
        t = j * pi / 4
        c = [400 + 30 * cos(t), -16, 1606 + 30 * sin(t)]
        post(c, [(0, 4), (63, 4), (66, 5)], "turquoise", 10)
    for y, m in [(47, "silver"), (47.9, "enamel"), (81, "silver"), (82.9, "enamel")]:
        post([400, y, 1606], [(0, 0), (0, 34), (2, 34), (2, 0)], m, 24)
    for j in range(16):
        a = (j + 0.5) * pi / 8
        A = Frame([400 + 31 * sin(a), 0, 1606 + 31 * cos(a)], -a)
        if j not in [0, 1, 10, 11, 12, 13, 14, 15]:
            A.box(0, 65, 0, 12.5, 31, 2, "silver")
            A.box(0, 66, 0.7, 10, 24, 1.3, "glass")
        A.box(0, 44, 1, 12.5, 8, 2, "cobalt")
        for k in range(12):
            t = k * pi / 6
            u = t + pi / 6
            A.rod(
                (4 * cos(t), 44 + 4 * sin(t), 2.6),
                (4 * cos(u), 44 + 4 * sin(u), 2.6),
                0.56,
                "silver",
                6,
            )
    for x, z, w, d in [(391, 1588, 46, 2), (416, 1606, 2, 36), (379, 1624, 13, 2)]:
        block([x, 65, z], [w, 32, d], "silver")
        block([x, 65, z], [w + 0.5, 23, d + 0.5], "glass")
    lamp([400, 75, 1606], [0.57, 0.86, 1], 8)


def passage(start, end):
    x, z = start
    dx, dz = np.subtract(end, start)
    d = math.hypot(dx, dz)
    F = Frame([x, 50, z], math.atan2(-dx, dz))
    F.floor(0, 0, d / 2, 30, d, "terrazzo", 110)
    F.box(0, -2.15, d / 2, 32, 4, d, "marble")
    F.box(0, 31, d / 2, 32, 2, d, "silver")
    for s in [-1, 1]:
        gap = 30 if start == (385, 1771) and s == 1 else 0
        F.box(s * 15, 6, (d + gap) / 2, 1.1, 12, d - gap, "turquoise")
        for h, r, m in [
            (1, 1.5, "mahogany"),
            (3, 0.5, "silver"),
            (10, 1, "night"),
            (12, 1.2, ":brass"),
            (28, 1, "silver"),
            (30, 1.3, "enamel"),
        ]:
            F.box(s * 15, h, (d + gap) / 2, 1.7, r, d - gap, m)
        for t in np.arange(gap + 4, d, 8):
            F.box(s * 14.36, 6.6, t, 0.5, 4, 4, "cobalt")
        for k in [-1, 1]:
            quad(
                F(12 * s, 27.1 - 0.2 * k, d / 2), [6 * k, -6 * s * k, 0] @ F.R, [0, 0, d] @ F.R, "silver"
            )
        F.box(s * 15, 24, d / 2, 0.9, 0.9, d, "silver")
        for t in [0.2, d - 0.2]:
            F.rod((s * 15, 24.1, t), (s * 9, 30.1, t), 0.5, "silver", 6)
    for t in np.linspace(0, d, max(2, round(d / 31) + 1)):
        for s in [-1, 1]:
            F.box(s * 14.6, 16, t, 1.3, 29, 1.1, "silver")
            F.rod((s * 14, 23, t), (s * 8, 30, t), 0.81, "silver", 8)
        F.box(0, 29.8, t, 18, 1, 1, "silver")


def tower():
    passage((400, 1623), (400, 1756))
    passage((385, 1771), (673, 1771))
    passage((807, 1771), (900, 1771))
    passage((757, 1612), (757, 1733))
    # Exit for the service stair, at the east end.
    floor(900, 1756, 928, 1786, 50, "terrazzo", 110)
    block([914, 48, 1771], [28, 3.9, 31], "stone")
    block([914, 81, 1771], [30, 2, 33], "silver")
    block([914, 56, 1786], [28, 12, 1], "turquoise")
    block([384.3, 65, 1771], [1, 32, 32.6], "silver")
    for x, z, yaw in [(928, 1771, pi / 2), (757, 1612, 0)]:
        F = Frame([x, 50, z], yaw)
        F.box(0, 15, 0, 34, 31, 2, "enamel")
        for s in [-1, 1]:
            F.box(s * 6, 14, 1, 11.7, 28, 1.3, "cobalt")
            for j in range(9):
                F.box(s * 6, 2 + 3 * j, 1.8, 10.5, 1.9, 0.7, "silver")
            F.box(s * 12.5, 14, 2, 0.7, 28, 0.8, "!jade")
        lamp(F(0, 24, 6), [0.4, 0.8, 1], 7)
    floor(673, 1733, 807, 1810, 50, "silver", 110)
    block([740, 48, 1771.5], [134, 3.9, 77], "turquoise")
    block([740, 94, 1771.5], [138, 3, 81], "silver")
    for x in range(677, 806, 7):
        block([x, 92, 1771], [3, 1.6, 77], ":iron")
    for x, z, a, w in [
        (740, 1810, pi, 134),
        (707.5, 1733, 0, 69),
        (789, 1733, 0, 36),
        (673, 1744, -pi / 2, 23),
        (673, 1798, -pi / 2, 24),
        (807, 1744, pi / 2, 23),
        (807, 1798, pi / 2, 24),
    ]:
        F = Frame([x, 50, z], a)
        F.box(0, 21, 0, w, 43, 2, "cobalt")
        for y in [2, 29, 35, 40]:
            F.box(0, y, 1, w, 2, 2.5, "silver")
        count = round(w / 22)
        for i in range(count):
            u = w * ((i + 0.5) / count - 0.5)
            F.box(u, 16, 1, w / count - 1, 25, 1, "turquoise")
            for s in [-1, 1]:
                F.rod((u, 4, 2), (u + 9 * s, 16, 2), 0.75, "enamel")
                F.rod((u + 9 * s, 16, 2), (u, 28, 2), 0.75, "enamel")
                F.box(u + s * 6, 32, 2, 2, 2, 2, "!ice")
    for x in range(679, 807, 10):
        block([x, 50.1, 1771], [9.8, 0.14, 15], "turquoise")
    for s in [-1, 1]:
        block([740, 50.2, 1771 + s * 8], [134, 0.28, 1.6], ":brass")
        for x in [690, 742, 786]:
            lamp([x, 83, 1771 + s * 26], [0.45, 0.81, 1], 12)
    # The gold bands, blue rings and green cap are visible from the promenade.
    for x, z, r, h in [(679, 1771, 85, 257), (850, 1603, 65, 217)]:
        # Recessed blue service cores join the drums, leaving openings for
        # the bridge to the west, the branch corridor and the occupied hub.
        if x == 679:
            for side in [-1, 1]:
                for j in range(4):
                    ox = 619 + j * 14
                    post(
                        [ox, 44, z + side * 36],
                        [(0, 6), (4, 7), (6, 6), (48, 6), (52, 8)],
                        "turquoise",
                        12,
                    )
                    block([ox, 71, z + side * 34], [14.2, 51, 6], "enamel")
                block([713, 71, z + side * 52], [85, 51, 25], "enamel")
                for dx in range(-4, 5):
                    post(
                        [713 + dx * 10, 45, z + side * 65],
                        [(0, 3), (50, 3)],
                        "turquoise",
                        8,
                    )
                for y in [46, 52, 88, 94]:
                    block([646, y, z + side * 36], [70, 2, 15], "silver")
            for y in [45, 93]:
                post([x, y, z], [(0, 0), (0, r + 1), (2, r + 1), (2, 0)], "enamel", 48)
            block([759, 21, 1771], [93, 50, 73], "cobalt")
        else:
            post(
                [x, 45, z],
                [(0, r), (3, r), (4, r - 3), (48, r - 3), (52, r)],
                "enamel",
                48,
            )
            for j in range(16):
                a = j * pi / 8
                post(
                    [x + 62 * cos(a), 47, z + 62 * sin(a)],
                    [(0, 3), (48, 3)],
                    "turquoise",
                    8,
                )
            block([775, 65, 1603], [70, 36, 23], "silver")
            block([775, 65, 1590], [70, 27, 4], "enamel")

        for y, rad, ht, mat in [
            (-21, r, 67, ":brass"),
            (96, r, h - 96, ":brass"),
            (h, r + 1, 8, "enamel"),
            (h + 8, r * 0.8, 6, "silver"),
        ]:
            post([x, y, z], [(0, rad), (ht, rad), (ht, 0)], mat, 32)
        for y in list(range(2, 46, 6)) + list(range(99, h, 7)):
            post([x, y, z], [(0, r), (1, r + 1), (2, r + 1), (3, r)], "mahogany", 32, False)
        for i in range(10):
            a = i * pi / 5
            c = [x + r * cos(a), 96, z + r * sin(a)]
            post(c, [(0, 5), (h - 89, 5)], "turquoise", 10)
        post(
            [x, h + 14, z],
            [(0, r * 0.7), (17, r * 0.3), (21, 12), (30, 9), (33, 0)],
            "bottle",
            32,
        )


def shaft():
    # Three long flights separated by landings, with a luminous strip beside each handrail.
    z = 1756
    for section in range(3):
        start = 50 - section * 90
        for j in range(45):
            y = start - 2 * j
            block([915, y - 2, z - 1.5], [28, 2, 3], "shaft", tag=111)
            block([915, y - 0.94, z - 2.95], [28, 0.2, 0.5], ":brass")
            if j % 9 == 4:
                block([915, y + 31.2, z - 1.5], [13, 1.8, 1.4], "!ice")
                lamp([915, y + 25, z - 1.5], [0.5, 0.78, 1], 11)
            z -= 3
        F = Frame([915, start, z + 135])
        for x in [-14, 14]:
            F.rod((x, 11, 0), (x, -79, -135), 0.62, ":brass")
            F.rod((x, 6, 0), (x, -84, -135), 0.36, "!ice")
        # Sloping stair enclosure and a flat landing.
        depth = 16 if section < 2 else 14
        for x in [-15, 15]:
            quad(
                F(x, -30, -67.5),
                [0, -90, -135] if x < 0 else [0, 90, 135],
                [0, 40, 0],
                "ashlar",
            )
            # What is seen of it from outside, over the water.
            quad(
                F(x * 16 / 15, -30, -67.5),
                [0, 90, 135] if x < 0 else [0, -90, -135],
                [0, 40, 0],
                "ashlar",
            )
            block([915 + x, start - 74, z - depth / 2], [2, 38, depth], "ashlar")
        quad(F(0, -13, -67.5), [31, 0, 0], [0, 90, 135], "shaft")
        quad(F(0, -10, -67.5), [32, 0, 0], [0, -90, -135], "ashlar")
        block([915, start - 91.5, z - depth / 2], [28, 3, depth], "grate", tag=111)
        block([915, start - 58, z - depth / 2], [32, 2, depth], "shaft")
        z -= depth
    assert z == 1305
    F = Frame([915, 50, 1755])
    F.box(0, 27, 0, 29, 7, 2, ":iron")
    F.text(0, 27, 1.1, 28, 6, "SERVICE  ACCESS", 3)
    # Brick all round the openings at both ends of the channel.
    for z, top in ((1304, -189), (802, -187)):
        for s in [-1, 1]:
            block([915 + 21.25 * s, -204, z], [24.5, 44, 2], "brick")
        block([915, -223.2, z], [18, 5.6, 2], "brick")
        block([915, (top - 183) / 2, z], [18, -183 - top, 2], "brick")


def galleries():
    floor(905, 574, 925, 802, -220, "grate", 111)
    floor(925, 574, 977, 594, -220, "grate", 111)
    for j in range(14):
        block(
            [979 + 4 * j, -220 + (j + 1) * 27 / 14 - 1, 584],
            [4, 2, 20],
            "stone",
            tag=111,
        )
    floor(1033, 574, 1046, 594, -193, "grate", 111)
    floor(1014, 594, 1046, 612, -193, "grate", 111)
    for s in [-1, 1]:
        block(
            [915 + 11 * s, -203, 698 if s > 0 else 688],
            [2, 38, 208 if s > 0 else 228],
            "shaft",
        )
        for z in range(612, 800, 21):
            block([915 + s * 9.5, -203, z], [0.6, 37, 2], ":brass")
    block([915, -186, 688], [24, 2, 228], "shaft")
    for z in range(585, 799, 35):
        block([915, -187.3, z], [12, 1, 3], "!ivory")
        lamp([915, -191, z], [1, 0.72, 0.45], 13)
    for z in (573, 595):
        block([951, -201, z], [52, 40, 2], "shaft")
        block(
            [1005 if z == 573 else 995, -187, z],
            [56 if z == 573 else 38, 70, 2],
            "shaft",
        )
    block([915, -202, 573], [20, 38, 2], "shaft")
    block([951, -184, 584], [52, 2, 23], "shaft")
    block([1005, -163, 584], [56, 2, 23], "shaft")
    beam([977, -210, 574.6], [1033, -183, 574.6], 0.73, ":brass")
    for x, y in [(944, -185.4), (987, -164.4), (1025, -164.4)]:
        block([x, y, 584], [2, 1, 15], "!ice")
        lamp([x, y - 3, 584], [0.68, 0.83, 1], 20)
    block([1040, -176, 573], [14, 38, 2], "shaft")
    block([976, -174, 584], [2, 22, 23], "shaft")
    block([1023.5, -198, 594.5], [19, 9.8, 1], "shaft")
    block([1047, -176, 593], [2, 38, 38], "shaft")
    block([1013, -179, 603], [2, 42, 18], "shaft")
    block([1030, -163, 594], [32, 3, 38], "shaft")
    block([1003, -178, 612], [22, 42, 2], "shaft")
    block([1052, -178, 612], [12, 42, 2], "shaft")
    block([1030, -196.2, 612], [32, 6, 2], "shaft")
    block([1030, -160.6, 612], [32, 7.2, 2], "shaft")
    lamp([1033, -166, 602], [1, 0.55, 0.3], 12)
