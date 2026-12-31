from plan import *
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

world = json.load(open("world.json"))
allowed = np.asarray(Image.open("allowed.png")) > 0
for wall in walls + [
    np.array([[x - 6, z - 6], [x + 6, z + 6]])
    for x, z in [(-470, 1956), (-484, 1956), (-470, 1970)]
]:
    (x, z), (a, b) = wall
    allowed[rect(x - 1, z - 1, a + 1, b + 1)] = False
for row in rows:
    for x, z in row["at"]:
        x /= S
        z = z / S + 1300
        r = 5 if row["chair"] == "club" else 3.8
        allowed[rect(x - r, z - r, x + r, z + r)] = False
dist = cv2.distanceTransform(allowed.astype("uint8"), cv2.DIST_L2, 5)
ok = dist >= 2
ok[rect(-451, 1859, -229, 1981) & ((Z < 1905) | (Z > 1935))] = False


# Sweep the full mesh again, this time including chairs and portable objects.
# Keep the same grid as the route search, independent of the 18 chosen paths.
def standing_space():
    floor_faces = (n[:, 1] > 0.72) & np.isin(
        g, [100, 101, 102, 105, 110, 111, 773, 774]
    )
    load(p[floor_faces])
    probes = np.stack([X[ok], np.full(ok.sum(), 100), Z[ok]], 1).astype(float)
    floor_index, hit = cast(probes, np.broadcast_to([0, -1, 0], probes.shape))
    assert np.all(floor_index >= 0)
    probes[:, 1] += 4 - hit[:, 2]
    load(p)
    ids, uv = cast(probes, np.broadcast_to([0, 14, 0], probes.shape))
    blocked = (ids >= 0) & (uv[:, 2] <= 1)
    print(
        int(blocked.sum()), "obstructed samples in", len(probes), "standing positions"
    )
    assert not blocked.any(), probes[blocked][:5]


standing_space()
idx = np.full(ok.shape, -1, int)
idx[ok] = np.arange(ok.sum())
points = np.stack([X[ok], Z[ok]], 1)
cost = 1 + np.exp(-dist * 0.25) * 9
froms = []
tos = []
weight = []
for z, x in [(0, 1), (1, 0), (1, 1), (-1, 1)]:
    other = np.roll(idx, (z, x), (0, 1))
    b = ok & (other >= 0)
    froms.extend(idx[b])
    tos.extend(other[b])
    weight.extend(cost[b] * math.hypot(x, z))
G = csr_matrix((weight, (froms, tos)), shape=(len(points),) * 2)


def closest(q):
    return ((points - q) ** 2).sum(1).argmin()


routes = []


def addroute(name, start, end):
    a = closest(start)
    b = closest(end)
    d, prev = dijkstra(G, indices=a, directed=False, return_predecessors=True)
    print(name, points[a], points[b], round(float(d[b]), 1))
    assert np.isfinite(d[b]), name
    way = [b]
    while b != a:
        b = prev[b]
        way.append(b)
    path = points[way[::-1]]
    path = path[np.r_[True, (np.diff(path, 2, axis=0) != 0).any(1), True]]
    routes.append(name + " " + " ".join(map(str, xz(path).ravel())))


addroute("Plaza-Hotel", (251, 1495), (-371, 1677))
addroute("Hotel-Casino", (-371, 1677), (-447, 1194))
addroute("Plaza-Concourse", (148, 1550), (-67, 1250))
addroute("Concourse-Casino", (-67, 1250), (-447, 1194))
addroute("CityHall-Plaza", (272, 490), (249, 1525))
addroute("Pool-In", (-476, 1920), (-324, 1920))
addroute("Pool-Out", (-324, 1920), (-215, 1920))
addroute("Hotel-Pool", (-371, 1677), (-477, 1920))
addroute("Plaza-Skybridge", (209, 1578), (491, 1771))
addroute("Skybridge", (400, 1771), (898, 1772))
addroute("Descent", (888, 1771), (915, 1271))
addroute("Galleries", (915, 853), (1025, 687))
addroute("Channel", (915, 845), (915, 1263))
addroute("Upper-channel", (1025, 652), (1025, 851))
addroute("Hotel-stair", (-371, 1677), (-348, 1740))
addroute("Park-side-street", (262, 804), (638, 843))
addroute("Casino-doors", (-444, 1145), (-560, 970))
addroute("Tower-spur", (748, 1772), (757, 1624))
Path("routes.txt").write_text("\n".join(routes))
