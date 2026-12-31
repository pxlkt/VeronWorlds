"""Schematic for the 194 by 214 minimum seat panel. Retain the true seat eyes and wall bounds."""

import math, string, numpy as np


def layout(info):
    pos = []

    def group(x, y, n, dx=14, dy=0):
        pos.extend([[x + dx * i, y + dy * i] for i in range(n)])

    # East facing audience, casino, and three poolside groups.
    for x in [18, 4, -10]:
        group(x, -2, 7, 0, 14)
    for x in [-76, -61, -46]:
        group(x, -39, 4 if x == -46 else 5, 0, 14)
    for y in [51, 65, 79]:
        group(-72, y, 3)
    # Park benches, sky lift, southwest drainage walk, station, city hall, north channel.
    for x in [16, 36]:
        for z in [-81, -42]:
            group(x, z, 3, 0, 13)
    group(60, 47, 2)
    group(76, -19, 2)
    group(-60, 31, 3)
    group(12, -95, 3)
    group(76, -51, 2)
    assert len(pos) == 68
    outline = [
        [-87, -58],
        [-5, -58],
        [-5, -106],
        [53, -106],
        [53, -69],
        [107, -69],
        [107, -4],
        [46, -4],
        [46, 28],
        [93, 28],
        [93, 66],
        [33, 66],
        [33, 98],
        [-87, 98],
    ]
    inside = []
    for path in [
        [[55, -41], [100, -41]],
        [[63, -68], [63, -5]],
        [[67, -63], [67, -48]],
        [[67, -29], [67, -12]],
        [[41, 37], [82, 37], [82, 57], [41, 57]],
        [[7, -86], [47, -86]],
        [[26, -79], [26, -19]],
        [[-19, 14], [-19, 96]],
        [[-86, 13], [-21, 13]],
        [[-25, 87], [-16, 87]],
        [[27, -12], [27, 89]],
    ]:
        inside += list(zip(path, path[1:]))
    for i, (p, label) in enumerate(
        zip(
            info["parts"],
            [["Station", [59, 11]], ["Casino", [-51, -52]], ["Pool", [-52, 37]]],
        )
    ):
        p.update(
            label=label,
            stage=[
                [[28, -9], [31, -9], [31, 88], [28, 88]],
                [[-34, -45], [-31, -45], [-31, 22], [-34, 22]],
                [[-78, 43], [-36, 43], [-36, 45], [-78, 45]],
            ][i],
        )
    real = info["chairs"]
    draw = {}
    rows = []
    for r in info["seats"]:
        a = r["turn"]
        u, v = math.cos(a), math.sin(a)
        R = np.array([[u, v], [-v, u]])
        for xz in r["at"]:
            i = len(rows)
            name = f"place{i + 1}"
            physical = np.array(real[r["chair"]]["shape"]) @ R + xz
            info["walls"].append([physical.min(0), physical.max(0)])
            offset = (np.array(pos[i]) - xz) @ R.T
            # Draw a chair silhouette oriented toward its screen.
            shape = [[-4, -4], [4, -4], [4, 3], [3, 4], [-3, 4], [-4, 3]]
            draw[name] = {
                **real[r["chair"]],
                "shape": shape,
                "wall": False,
                "at": [offset[0], 0, offset[1]],
            }
            rows.append(
                dict(
                    chair=name,
                    row=(string.ascii_letters + string.digits + "αβγδεζ")[i],
                    at=[xz],
                    turn=a,
                    part=r["part"],
                )
            )
    info.update(outline=outline, inside=inside, seats=rows, chairs=draw)
    # Each seat must be clickable even when all seats are free.
    for i, c in enumerate(pos):
        for j, b in enumerate(pos[:i]):
            assert np.max(np.abs(np.subtract(c, b))) >= 13, (i, j, c, b)
