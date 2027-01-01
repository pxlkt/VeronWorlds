from furniture import *


def jpg(path, rgb, quality=93):
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(
        out / path, quality=quality, subsampling=0
    )


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def f32(a):
    return np.ascontiguousarray(a, "f")


def charts(p, n, m, g, curved):
    # Flatten triangles along their longest edge. A tiny one that is flat has one sample of the
    # light. One that is curved has one at each corner, which those next to it have as well,
    # so there is no edge between them.
    sides = np.roll(p, -1, 1) - p
    a = sides[np.arange(len(p)), np.linalg.norm(sides, axis=-1).argmax(1)]
    u = unit(a)
    v = np.cross(n, u)
    loc = p @ np.stack([u, v], 2)
    loc -= loc.min(1, keepdims=True)
    # Both halves of a rectangular face share one chart, including its padding.
    pair = np.flatnonzero(
        (p[:-1, 0] == p[1:, 0]).all(1)
        & (p[:-1, 2] == p[1:, 1]).all(1)
        & (abs(p[:-1, 0] + p[:-1, 2] - p[:-1, 1] - p[1:, 2]) < 0.00004).all(1)
        & ((n[:-1] * n[1:]).sum(1) > 0.99999)
        & (m[:-1] == m[1:])
    )
    root = np.arange(len(p))
    root[pair + 1] = pair
    wh = np.linalg.norm(sides[pair, :2], axis=-1)
    loc[pair] = wh[:, None] * [[0, 0], [1, 0], [1, 1]]
    loc[pair + 1] = wh[:, None] * [[0, 0], [1, 1], [0, 1]]
    # Two small ones side by side, as the halves of a leaf are, can share a sample.
    alone = np.ones(len(p), bool)
    alone[pair] = alone[pair + 1] = False
    c = p.mean(1)
    near = alone[:-1] & alone[1:] & ~curved[:-1] & ~curved[1:] & (m[:-1] == m[1:])
    near &= np.linalg.norm(c[1:] - c[:-1], axis=1) < 0.2
    near &= (n[:-1] * n[1:]).sum(1) > 0.7
    mates, last = [], -2
    for i in np.flatnonzero(near):
        if i > last + 1:
            mates.append(i)
            last = i
    mates = np.array(mates)
    scale = np.where((p[:, :, 1].min(1) > 10) | (p[:, :, 2].max(1) < -83), 0.46, 1.0)
    scale[np.isin(g, [100, 101, 102, 105, 110, 111, 774])] = 1.67
    scale[np.isin(m, [":sky", ":tower", "ocean", "sand"])] = 0.004
    scale[g == 1] = 0.06
    extent = loc.max(1)
    for factor in np.arange(4.5, 0.16, -0.06):
        span = np.minimum(340, np.rint(extent * scale[:, None] * factor)).astype(int)
        tiny = span.max(1) <= 2
        root[mates + 1] = np.where(tiny[mates] & tiny[mates + 1], mates, mates + 1)
        unique = np.flatnonzero(root == np.arange(len(p)))
        span = np.where(tiny[:, None], curved[:, None], np.maximum(span, 1))
        # With a texel around each, or what is beside it there shines into it.
        sizes = span + 3
        if np.prod(sizes[unique], axis=1).sum() > 2048**2:
            continue
        inds = unique[np.argsort(-sizes[unique, 1], kind="stable")]
        xy = np.empty_like(sizes)
        x = y = h = 0
        for i in inds:
            w, d = sizes[i]
            if x + w > 2048:
                y += h
                x = h = 0
            xy[i] = x, y
            x += w
            h = max(h, d)
        if y + h <= 2048:
            break
    assert y + h <= 2048
    print("density", factor, y + h, len(pair), "shared charts", flush=True)
    corner = xy[root]
    uv = loc / np.maximum(1e-7, extent[:, None]) * span[root, None]
    rects = np.c_[corner, corner + sizes[root] - 1].astype("i")
    return f32(uv + corner[:, None] + 1), np.ascontiguousarray(rects)


def bake(p, t, m, g):
    p = xyz(p)
    n = norm(p)
    round = np.load("normals.npy")
    curved = abs(round - n[:, None]).max((1, 2)) > 0.001
    # But not where the pieces are too small or too high up to see an edge between them.
    long = np.linalg.norm(np.roll(p, -1, 1) - p, axis=-1).max(1)
    short = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / long
    near = (p[:, :, 1].min(1) < 4) & (long > 0.2) & (short > 0.08)
    near &= ~np.isin(m, [":leaves", "lime", "laurel"])
    curved &= near | np.isin(m, [":tangerine", ":bone"])
    uv, rects = charts(p, n, m, g, curved)
    index = np.full((2048, 2048), -1, "i")
    bc = np.zeros((*index.shape, 3), "f")
    lib.raster(len(uv), ptr(uv), ptr(rects), 2048, ptr(index), ptr(bc))
    valid = index >= 0
    f = index[valid]
    b = bc[valid]
    pos = f32(np.einsum("ij,ijk->ik", b, f32(p)[f]))
    N = f32(unit(np.einsum("ij,ijk->ik", b, round[f])))
    load(p[~np.isin(m, [":sky", ":tower", "ocean", "sand"])])
    ls = f32(lights)
    panels = f32(
        [
            [*xyz([x, y, z]), -sin(yaw), 0, cos(yaw), w * S * 0.48]
            for x, y, z, w, yaw in screens
        ]
    )
    result = np.empty((len(f), 9, 3), "f")
    print("lighting", len(f), flush=True)
    lib.bake(len(f), ptr(pos), ptr(N), len(ls), ptr(ls), ptr(panels), ptr(result))
    assert np.isfinite(result).all()
    # The lit store windows, station glass and enamel lightboxes carry color at night.
    k, mi = np.unique(m, return_inverse=True)
    bright = np.array(
        [
            1.23
            if a.startswith("@")
            else 1.6
            if a == "room"
            else 0.84
            if a in ("shop", "skylight", "store", "door")
            else 0.08
            if a in ("windows", "sash")
            else 0
            for a in k
        ],
        "f",
    )[mi[f]]
    result[:, 3] *= 1.55
    result[:, 3] += bright[:, None] * [1, 0.84, 0.69]
    result[:, 2] += bright[:, None] * [0.34, 0.26, 0.23]
    under = pos[:, 1] < -9
    result[under, 0] *= 0.84
    result[under, 1] *= 0.79
    for k in range(9):
        x = np.zeros((2048, 2048, 3), "f")
        x[valid] = (
            np.sqrt(result[:, k].clip(0, 6) / 6) if k < 5 else (result[:, k] + 1) / 2
        )
        if k >= 5:
            x[~valid] = 0.5
        if k < 5:
            jpg("light-%d.jpg" % k, x * 255, 94 if k != 4 else 91)
        else:
            jpg(
                "way-%d.jpg" % (k - 5),
                cv2.resize(x, (1024, 1024), interpolation=cv2.INTER_AREA) * 255,
                90,
            )
    uv = (uv + 0.5) / 2048
    np.save("uv.npy", uv)
    return uv


if __name__ == "__main__":
    p, t, m, g, _, _, lamps, _ = pickle.load(open("scene.pkl", "rb"))
    lights.extend(lamps)
    bake(p, t, m, g)
