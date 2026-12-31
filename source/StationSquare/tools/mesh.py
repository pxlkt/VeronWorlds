from materials import *


def weave(v, size):
    v = np.rint(v).astype("i" + str(size))
    u = np.diff(v, axis=0, prepend=np.zeros_like(v[:1])).astype(np.int64)
    q = ((u << 1) ^ (u >> 63)).astype("u" + str(size))
    return q.view(np.uint8).T.tobytes()


def make(p, t, m, g, uv):
    cuts = lettering()
    keys, inv = np.unique(m, return_inverse=True)
    layers = list(stock.values()) + list(range(64, 64 + len(prints)))
    depth = len(layers)
    assert depth <= 24

    def style(k):
        layer, tint, rough, metal, size = catalog[k]
        slot = layers.index(
            stock[layer] if layer in stock else 64 + prints.index(layer)
        )
        kind = 3 if k == ":sky" else 4 if k == ":tower" else 2 if k[0] == "!" else 0
        dye = tint if kind == 2 else tint * 0.363 if layer not in stock else tint
        return [*dye, 255 * metal, kind, 127 * rough, 0, slot, size]

    info = np.array([style(k) for k in keys])[inv]
    # A pane has two triangles sharing a diagonal. Derive its tint from that midpoint.
    pane = np.isin(m, ["windows", "room", "shop", "sash", "store"])
    q = (p[pane].min(1) + p[pane].max(1)) * 0.5
    h = np.sin(np.round(q * 10) @ [0.6492, 0.1831, 2.471]) * 293.113 % 1
    info[pane, :3] *= (0.69 + 0.31 * h[:, None]) * np.where(
        (h > 0.62)[:, None], [1, 0.94, 0.83], [0.91, 0.97, 1]
    )
    # For tiling surfaces use their physical size. Artwork uses its own UVs.
    e, f = (p[:, 1:] - p[:, :1]).transpose(1, 0, 2)
    span = info[:, 8]
    a = unit(e)
    b = np.cross(norm(p), a)
    q = np.stack([a, b], -1)
    T = f32(t)
    mask = span > 0
    T[mask] = ((p @ q) / np.maximum(1, span[:, None, None]))[mask]
    # On axis-aligned building faces keep brick courses and seams continuous.
    n = norm(p)
    axis = np.argmax(abs(n), axis=1)
    for k, dims in enumerate([[2, 1], [0, 2], [0, 1]]):
        z = mask & (axis == k)
        T[z] = p[z][:, :, dims] * [1, -1] / span[z, None, None]
    for k, (l, x, y, w, h) in cuts.items():
        z = m == k
        T[z] = (T[z] * [w, h] + [x, y]) / 1024
    T -= np.floor(T.min(1, keepdims=True))
    # Keep each material's repeat along the real tangent of the surface.
    t = T.copy()
    i = np.arange(len(p))
    P = p
    L = uv
    np.save("picture.npy", T)
    # Group spatially for the client's frustum culler.
    center = P.mean(1)
    kind = np.where(m[i] == ":sky", 2, np.where(m[i] == ":tower", 1, 0))
    cell = np.floor(center / [74, 85, 74])
    cell[kind == 2] = 0
    _, bucket = np.unique(np.c_[kind, cell].astype(int), axis=0, return_inverse=True)
    order = np.argsort(bucket, kind="stable")
    bucket = bucket[order]
    starts, nums = np.unique(bucket, return_index=True, return_counts=True)[1:]
    P = xyz(P[order])
    i = i[order]
    L = L[order]
    T = T[order]
    low = np.minimum.reduceat(P.min(1), starts)
    high = np.maximum.reduceat(P.max(1), starts)
    n = norm(p)
    e = p[:, 1] - p[:, 0]
    f = p[:, 2] - p[:, 0]
    (a, b), (c, d) = (t[:, 1:] - t[:, :1]).transpose(1, 2, 0)
    hand = np.where(a * d - b * c >= 0, 1, -1)
    u = unit((e * d[:, None] - f * b[:, None]) * hand[:, None])
    tiny = np.linalg.norm(u, axis=1) < 0.5
    u[tiny] = unit(e[tiny])
    w = district(p.mean(1)) * 0.5
    w[m == ":tower"] = (
        np.floor(p[m == ":tower"].mean(1)[:, 0] / 60) % 11
    ) * 0.081 + 0.07
    N = np.c_[n, w][i]
    A = np.c_[u, hand][i]
    attrs = info[i, :7].copy()
    attrs[np.isin(g[i], [773, 774]), 4] = 11
    attrs[np.isin(g[i], [773, 774]), 6] = 80
    M = np.c_[info[i, 7], attrs[:, 4:]]
    indices = np.arange(len(i) * 3).reshape(-1, 3)
    both = np.isin(
        m[i],
        [
            ":sky",
            "lime",
            "laurel",
            ":leaves",
            "skylight",
            "wine",
            "scarlet",
            "lemon",
            "saffron",
            "bottle",
            "ochre",
            ":teal",
            "patina",
            "ocean",
            "sand",
            "copper",
            ":brass",
        ],
    )
    idx = np.stack([indices, indices[:, ::-1]], 1)[
        np.c_[np.ones(len(i), bool), both]
    ].reshape(-1, 1)
    offsets = np.r_[0, np.cumsum((1 + both) * 3)][np.r_[starts, len(i)]]
    file = (
        struct.pack("<4sIII", b"VRR2", len(P) * 3, len(idx), len(starts))
        + bytes(layers)
        + bytes([255]) * (24 - depth)
    )
    for j, (lo, hi) in enumerate(zip(low, high)):
        file += struct.pack("<II6f", offsets[j], offsets[j + 1] - offsets[j], *lo, *hi)
    print("triangles", len(P), len(idx) // 3, len(starts), flush=True)
    for small in [False, True]:
        streams = [
            (P.reshape(-1, 3) * 4096, 4),
            (T.reshape(-1, 2) * 2048, 4),
            (N * 32767, 2),
            (L.reshape(-1, 2) * 65535, 2),
            (A * 127, 1),
            (attrs[:, :4], 1),
            (M, 1),
            (idx, 4),
        ]
        result = bytearray(file)
        for k, (v, size) in enumerate(streams):
            if small:
                step = [4, 1, 128, 4, 1, 1, 1, 1][k]
                if k == 4:
                    v = np.zeros_like(v)
                elif k == 2:
                    v = (v / step).round().clip(-255, 255) * step
                else:
                    v = (v / step).round() * step
            if k in [2, 4, 5, 6]:
                v = np.repeat(v, 3, 0)
            result += weave(v, size)
        (out / ("mesh-light.gz" if small else "mesh.gz")).write_bytes(
            gzip.compress(result, 6, mtime=0)
        )


if __name__ == "__main__":
    p, t, m, g, _, _, _, art = pickle.load(open("scene.pkl", "rb"))
    signs.update(art)
    make(p, t, m, g, np.load("uv.npy"))
