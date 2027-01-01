"""What the city stands on, and how it goes on beyond the streets one can walk."""

from streets import *


# Only seen from afar, so it needs little of the light's picture.
FAR = 1


def building(x0, z0, x1, z1, floors, m, trim, face="sash"):
    """One that is only seen from afar: rows of windows round a block."""
    h = 40 + floors * 33
    c, w, d = [(x0 + x1) / 2, 0, (z0 + z1) / 2], x1 - x0, z1 - z0
    block(c + np.array([0, h / 2 - 9, 0]), [w, h + 18, d], m, 0, FAR)
    for y, t, k in [(38, 5, 4), (h - 3, 6, 6), (h + 1, 2, 9)]:
        block(c + np.array([0, y, 0]), [w + k, t, d + k], trim, 0, FAR)
    for a, o, u in [(0, d, w), (pi, d, w), (pi / 2, w, d), (-pi / 2, w, d)]:
        F = Frame(Frame(c, a)(0, 0, o / 2), a)
        n = max(1, round(u / 27))
        F.face(0, 18, 1.5, u - 8, 30, "windows", (n, 1))
        for j in range(floors):
            y = 58 + j * 33
            F.face(0, y, 1.5, u - 12, 21, face if j % 3 else "windows", (n * 2, 1))
            strip(F, 0, y - 12, 3, u, 2, 3, trim, False)


def hill(x, z, r, h, k):
    """A headland with ridges, rather than a cone."""
    shape = np.random.default_rng(k)
    cols, rows = 30, 6
    a = np.arange(cols + 1) % cols * 2 * pi / cols
    ridge = 1 + sum(
        shape.uniform(0.05, 0.17) * np.sin(a * f + shape.uniform(0, 6)) for f in (2, 3, 5, 9)
    )
    rough = shape.uniform(-1, 1, (rows + 1, cols + 1))
    rough[:, -1] = rough[:, 0]
    grid = np.empty((rows + 1, cols + 1, 3))
    for j in range(rows + 1):
        t = j / rows
        out = r * (1 - t) ** 0.8 * ridge * (1 + 0.1 * rough[j] * (0 < t < 1))
        up = h * (1 - (1 - t) ** 1.7) * (0.8 + 0.2 * ridge) + h * 0.06 * rough[j] * (t > 0)
        if j == rows:
            up[:] = up.mean()
        grid[j] = np.stack([x + np.cos(a) * out, -30 + up, z + np.sin(a) * out * 0.7], 1)
    i = (np.arange(rows)[:, None] * (cols + 1) + np.arange(cols)).ravel()
    f = (i[:, None, None] + [[[0, cols + 1, 1], [1, cols + 1, cols + 2]]]).reshape(-1, 3)
    add(grid.reshape(-1, 3)[f], np.tile([[0, 0], [0, 1], [1, 0]], (len(f), 1, 1)), "laurel", FAR)


def land():
    # The ground reaches under all of it, down to a quay along the sea.
    floor(-3400, -2600, 3400, 1508, -0.7, "asphalt", FAR)
    floor(-660, 1508, -136, 1792, -0.7, "asphalt", FAR)
    for c, size in [
        ([1897, -9, 1507], [3034, 18.4, 4]),
        ([-2030, -9, 1507], [2740, 18.4, 4]),
        ([379.5, -9.5, 1661], [3, 18.6, 306]),
        ([-661, -9, 1650], [4, 18.4, 290]),
        ([-592, -9, 1793], [140, 18.4, 4]),
        ([-545, -9, 1905], [4, 18.4, 226]),
        ([-134, -9, 1905], [4, 18.4, 226]),
        ([-534, -9, 2017], [22, 18.4, 4]),
        ([-145, -9, 2017], [22, 18.4, 4]),
    ]:
        block(c, size, "plinth", 0, FAR)
    block([1897, 1.2, 1506], [3034, 3, 7], "stone", 0, FAR)
    block([-2030, 1.2, 1506], [2740, 3, 7], "stone", 0, FAR)
    floor(414, 1440, 3400, 1503, 0.2, "paving", FAR)
    # The office tower across from the station has four sides.
    frontage([413, 0, 1432], -pi / 2, 257, 8, "slate", "stone", None, False, 23)
    frontage([393, 0, 1561], 0, 40, 8, "slate", "stone", None, False, 20, 2)
    # So has the block behind the shops, whose front is toward the sea.
    frontage([560, 0, 1440], 0, 288, 7, "brownbrick", "stone", None, False, 29)
    frontage([704, 0, 1306], -pi / 2, 268, 7, "redbrick", "stone", None, False, 27)
    kinds = [
        ("goldbrick", "stone"),
        ("redbrick", "limestone"),
        ("ivory", "slate"),
        ("slate", "stone"),
        ("brownbrick", "stone"),
        ("pink", "marble"),
    ]
    town = np.random.default_rng(61)
    k = 0
    for row, z in enumerate([1440, 1190, 930]):
        x = 764 + 40 * row
        while x < 2900:
            w = town.uniform(130, 260)
            m, trim = kinds[k % 6]
            building(x, z - town.uniform(90, 170), x + w, z, int(town.integers(3, 9)), m, trim)
            k += 1
            x += w + (48 if k % 3 == 0 else 2)
    for x, z in [(-900, 1440), (-1130, 1440), (-1400, 1440), (-1690, 1440), (-1010, 1700 - 480)]:
        m, trim = kinds[k % 6]
        building(x - 100, z - 130, x + 100, z, int(town.integers(3, 7)), m, trim)
        k += 1
    for j in range(17):
        a = (j + town.uniform(-0.3, 0.3) - 8) * 0.16
        far = town.uniform(3300, 4300)
        hill(
            far * sin(a) * 1.3,
            1700 + far * cos(a) * 0.72,
            town.uniform(330, 620),
            town.uniform(90, 250),
            j,
        )
