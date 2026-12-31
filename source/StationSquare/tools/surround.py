from materials import *

p, t, m, g, _, _, _, art = pickle.load(open("scene.pkl", "rb"))
signs.update(art)
lettering()
uv = np.load("uv.npy")
t = np.load("picture.npy")
load(p)
keys, idx = np.unique(m, return_inverse=True)


def texture(k):
    layer, c, *_ = catalog[k]
    if layer in stock:
        tex = np.asarray(
            Image.open(Path("art") / (layer + ".jpg")).resize((256, 256))
        ).astype(float)
        return (tex * np.sqrt(8) * c / 255).clip(0, 255)
    return (
        np.asarray(
            Image.open(out / f"print-{prints.index(layer)}.jpg").resize((256, 256))
        ).astype(float)
        * c
        / 255
    )


A = np.stack([texture(k) for k in keys])
h, w = 256, 512
b, a = np.mgrid[0:h, 0:w]
b = (b + 0.5) / h * pi
a = ((a + 0.5) / w - 0.5) * 2 * pi
v = np.stack([np.sin(b) * np.sin(a), np.cos(b), -np.sin(b) * np.cos(a)], -1)
maps = [np.asarray(Image.open(out / f"light-{i}.jpg")) for i in range(4)]
for k, origin in enumerate(hearts):
    i, r = cast(origin, v)
    u, d, _ = r.transpose(2, 0, 1)
    bary = np.stack([1 - u - d, u, d], -1)
    U, V = ((np.einsum("...i,...ij->...j", bary, t[i]) % 1) * 256).astype(
        int
    ).transpose(2, 0, 1) % 256
    x, y = (
        (np.einsum("...i,...ij->...j", bary, uv[i]) * 2048)
        .astype(int)
        .transpose(2, 0, 1)
    )
    tex = A[idx[i], V, U] / 255.0
    far = (m[i] == ":sky") | (i < 0)
    for j, pic in enumerate(maps):
        color = tex * pic[y, x]
        color[far] = np.array(
            [[104, 128, 154], [117, 81, 67], [24, 28, 41], [0, 0, 0]]
        )[j]
        mapsize = (w, h * 3)
        if k == 0:
            globals()["layer" + str(j)] = np.zeros((h * 3, w, 3))
        globals()["layer" + str(j)][k * h : k * h + h] = color
        if k == 2:
            jpg(f"around-{j}.jpg", globals()["layer" + str(j)], 91)
