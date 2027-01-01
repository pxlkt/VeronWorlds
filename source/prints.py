#!/usr/bin/env -S uv run --no-project
# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow", "scipy"]
# ///
"""What only one world is made of. The Wave Pool has the travertine round it, its glass
mosaic, the stone wall under the screen, the thatch of the pavilion and the sea. The
Steve Jobs Theater has its stone, its floor and the leaves of the trees round it. The
Penthouse has the shadows in its city.

Makes print-N.jpg in a folder, with a relief beside each as those of rooms/materials
in Veron have, and prints.json, which says which is which. The world asks for them as
layers:

    ./prints.py WavePool <folder>
    ./prints.py SteveJobsTheater <folder>
    ./prints.py Penthouse <folder>
"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

SIZE = 1024
rng = np.random.default_rng(11)


def cloudy(*sizes):
    """Noise that goes on past the edges, of blots so large, about 1 to either side.
    One of them may be of two sizes, down and across."""
    all_ = [ndimage.gaussian_filter(rng.standard_normal((SIZE, SIZE)), s, mode="wrap") * np.sqrt(np.prod(np.broadcast_to(s, 2))) for s in sizes]
    out = np.sum(all_, 0)
    return out / out.std()


def smooth(x, low, high):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def paver():
    """Travertine, honed: slabs half as long again as wide, each cut from another place
    in the rock, laid in a running bond."""
    rows = 3
    v, u = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    row = np.floor(v * rows).astype(int)
    x = (u * 2 + 0.5 * (row % 2)) % 2
    slab = np.floor(x).astype(int)
    a, b = (x % 1) * SIZE / 2, (v * rows % 1) * SIZE / rows
    edge = np.minimum.reduce([a, SIZE / 2 - a, b, SIZE / rows - b])
    joint = 1 - smooth(edge, 1.2, 2.8)
    tones = np.array([[214, 201, 179], [221, 209, 189], [206, 192, 169], [218, 204, 180], [211, 200, 182], [224, 214, 197], [209, 195, 173], [216, 203, 184]], float)
    tone = tones[row * 2 + slab]
    # It was laid down in layers, which run along each slab, and has small holes.
    layers = cloudy((16, 60)) + 0.4 * cloudy((5, 34))
    layers = np.stack([np.roll(layers, k * 131, (0, 1)) for k in range(6)])
    layers = np.take_along_axis(layers, (row * 2 + slab)[None], 0)[0]
    blot = cloudy(28, 60)
    pits = np.clip(cloudy((1.6, 3.2)) - 2.2, 0, 1) * (joint < 0.1)
    grit = cloudy(0.9)
    light = 1 + 0.016 * layers + 0.018 * blot + 0.010 * grit - 0.16 * pits
    color = tone * light[..., None] * (1 + np.array([0.0, -0.006, -0.020]) * layers[..., None])
    color = color * (1 - joint[..., None]) + np.array([163, 150, 129]) * joint[..., None]
    height = 0.16 * grit - 1.2 * pits - 2.6 * joint
    return color, height, 0.50 + 0.04 * blot + 0.3 * joint + 0.2 * pits


def mosaic():
    """Glass, 28 across, of blues and greens as they came out of the kiln."""
    n = 28
    v, u = np.mgrid[0:SIZE, 0:SIZE] / SIZE * n
    j, i = np.floor(v).astype(int), np.floor(u).astype(int)
    a = u % 1 + rng.normal(0, 0.012, (n, n))[j, i]
    b = v % 1 + rng.normal(0, 0.012, (n, n))[j, i]
    edge = np.minimum.reduce([a, 1 - a, b, 1 - b])
    grout = 1 - smooth(edge, 0.045, 0.085)
    tones = np.array([[128, 196, 204], [150, 210, 213], [108, 182, 196], [172, 221, 219], [92, 168, 188], [196, 230, 225]], float)
    tone = tones[rng.choice(6, (n, n), p=[0.30, 0.26, 0.18, 0.14, 0.07, 0.05])]
    tone = tone * rng.normal(1, 0.035, (n, n, 1))
    color = tone[j, i] * (1 + 0.012 * cloudy(6, 14))[..., None]
    line = np.array([188, 208, 205]) * (1 + 0.02 * cloudy(20))[..., None]
    color = color * (1 - grout[..., None]) + line * grout[..., None]
    lean = rng.normal(0, 1, (2, n, n))
    height = 1.8 * smooth(edge, 0.05, 0.16) + 1.0 * (lean[0][j, i] * (a - 0.5) + lean[1][j, i] * (b - 0.5)) * (1 - grout)
    return color, height, 0.16 + 0.6 * grout


def ledge():
    """Split stone in thin courses that were laid dry: some stand out farther."""
    v, u = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    # Courses from 26 to 58 pixels high, that come out even.
    high = rng.uniform(26, 58, 25)
    top = np.concatenate([[0], np.cumsum(high / high.sum())])
    color, height = np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE))
    rough_face = cloudy(3, 9) + 0.5 * cloudy((2, 14))
    tones = np.array([[139, 128, 113], [156, 145, 128], [122, 114, 104], [170, 156, 134], [131, 117, 99], [147, 139, 128]], float)
    for k in range(len(high)):
        here = (v >= top[k]) & (v < top[k + 1])
        wide = rng.uniform(0.09, 0.26, 7)
        ends = np.concatenate([[0], np.cumsum(wide / wide.sum())])
        x = (u + rng.random()) % 1
        which = np.clip(np.searchsorted(ends, x, "right") - 1, 0, 6)
        e = np.minimum.reduce([x - ends[which], ends[which + 1] - x, v - top[k], top[k + 1] - v]) * SIZE
        e = e + 1.1 * rough_face
        face = smooth(e, 0.5, 5)
        out = rng.uniform(0, 9, 7)[which]
        tone = tones[rng.integers(0, 6, 7)][which] * rng.uniform(0.88, 1.12, 7)[which][..., None]
        made = tone * (0.20 + 0.80 * face)[..., None] * (1 + 0.055 * rough_face)[..., None]
        color = np.where(here[..., None], made, color)
        height = np.where(here, face * (9 + out) + 1.5 * rough_face * face, height)
    return color, height, 0.80 + 0.04 * rough_face


def thatch():
    """Palm leaves tied on in courses, each over the one below."""
    rows = 5
    v = np.mgrid[0:SIZE, 0:SIZE][0] / SIZE
    straw = cloudy((36, 1.3)) + 0.8 * cloudy((22, 2.6))
    ragged = ndimage.gaussian_filter1d(rng.standard_normal((rows, SIZE)), 2.5, axis=1, mode="wrap")
    ragged = ragged / ragged.std() * 0.05
    y = v * rows
    row = np.floor(y).astype(int)
    down = (y + ragged[row % rows, np.arange(SIZE)[None, :]]) % 1
    # The end of each course hangs over the next one and shades it.
    shade = 0.55 + 0.45 * smooth(down, 0.0, 0.30)
    light = shade * (0.94 + 0.13 * straw) * (1 + 0.05 * cloudy(40, 90))
    tint = np.array([176, 146, 103]) + np.array([9, 6, 2]) * cloudy(3, 18)[..., None]
    return tint * np.clip(light, 0.18, 1.5)[..., None], 1.3 * straw + 9 * down, np.full((SIZE, SIZE), 0.96)


def sea():
    """Small waves from two sides, for its relief. Its color is the material's."""
    v, u = np.mgrid[0:SIZE, 0:SIZE] / SIZE * 2 * np.pi
    height = np.zeros((SIZE, SIZE))
    for _ in range(70):
        # Whole numbers of waves, so that it goes on past the edges.
        k = rng.uniform(3, 34)
        turn = rng.normal(0.5, 0.65)
        kx, ky = round(k * np.sin(turn)), round(k * np.cos(turn))
        long = max(np.hypot(kx, ky), 1)
        height += np.sin(kx * u + ky * v + rng.random() * 7 + 0.8 * np.sin(ky * u - kx * v)) * long**-1.25
    height = height / height.std()
    color = np.full((SIZE, SIZE, 3), 186.0) * (1 + 0.05 * height + 0.05 * cloudy(50, 110))[..., None]
    return color, 7 * height, np.full((SIZE, SIZE), 0.30)


def bedded(high, wide, tall, seed):
    """Limestone that was cut across its beds, so that they run along it as faint gray
    bands: so many courses of so many blocks, with joints as thin as a coin."""
    v, u = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    row = np.floor(v * high).astype(int)
    x = (u * wide + 0.5 * (row % 2)) % wide
    block = np.floor(x).astype(int)
    a, b = (x % 1) * SIZE / wide, (v * high % 1) * SIZE / high
    edge = np.minimum.reduce([a, SIZE / wide - a, b, SIZE / high - b])
    joint = 1 - smooth(edge, 0.5, 1.6)
    # Beds go a long way along and waver a little, wide ones and thin ones.
    waver = 9 * cloudy((60, 150))
    beds = cloudy((9 * tall, 330)) + 0.55 * cloudy((3 * tall, 210)) + 0.25 * cloudy((1.2, 90))
    rows = (np.arange(SIZE)[:, None] + waver).round().astype(int) % SIZE
    beds = np.take_along_axis(beds, rows, 0)
    many = high * wide
    beds = np.stack([np.roll(beds, (k * 97 + seed, k * 211), (0, 1)) for k in range(many)])
    beds = np.take_along_axis(beds, (row * wide + block)[None], 0)[0]
    tone = rng.normal(1, 0.011, many)[row * wide + block]
    grit = cloudy(0.8)
    light = tone * (1 + 0.026 * beds + 0.008 * cloudy(40, 100) + 0.006 * grit)
    color = np.array([205, 201, 193]) * light[..., None] * (1 + np.array([0.0, 0.001, 0.004]) * beds[..., None])
    color = color * (1 - 0.20 * joint[..., None])
    return color, 0.10 * grit + 0.10 * beds - 0.9 * joint, 0.46 + 0.03 * beds + 0.2 * joint


def limestone():
    return bedded(5, 2, 1.0, 0)


def terrazzo():
    """Pale, ground and polished until it shines, with chips no larger than rice."""
    chips = np.clip(cloudy(1.1) - 1.5, 0, 1.5)
    dark = np.clip(cloudy(1.0) - 2.0, 0, 1.0)
    cloud = cloudy(50, 120)
    light = 1 + 0.012 * chips - 0.05 * dark + 0.008 * cloud
    color = np.array([211, 208, 200]) * light[..., None]
    return color, 0.02 * cloudy(30, 80), 0.15 + 0.010 * cloud + 0.02 * dark


def foliage():
    """The outside of a tree from some way off: leaves in tufts, one over the other, and
    dark between them. Its color is mostly the material's."""
    v, u = np.mgrid[0:SIZE, 0:SIZE].astype(float)
    height, tone = np.full((SIZE, SIZE), -14.0), np.full((SIZE, SIZE), 0.10)
    lumps = cloudy(38)
    for k in range(5200):
        # The later, the farther out and the lighter.
        t = k / 5200
        x, y = rng.integers(0, SIZE, 2)
        if lumps[y, x] < 2.4 * t - 1.3:
            continue
        a, long = rng.uniform(0, 2 * np.pi), rng.uniform(17, 30)
        r = int(long) + 2
        rows, cols = np.arange(y - r, y + r + 1), np.arange(x - r, x + r + 1)
        dy, dx = np.meshgrid(rows - y, cols - x, indexing="ij")
        along, across = dx * np.cos(a) + dy * np.sin(a), dy * np.cos(a) - dx * np.sin(a)
        half = 0.36 * long * np.clip(1 - (along / long) ** 2, 0, 1)
        here = np.abs(across) < half
        at = np.ix_(rows % SIZE, cols % SIZE)
        lit = (0.26 + 0.62 * t) * rng.uniform(0.75, 1.25)
        tone[at] = np.where(here, lit * (1 + 0.10 * np.sign(across)), tone[at])
        height[at] = np.where(here, 12 * t + 0.25 * along * rng.uniform(-1, 1) - 0.3 * np.abs(across), height[at])
    tone = ndimage.gaussian_filter(tone, 0.7, mode="wrap")
    hue = np.dstack([0.90 + 0.20 * tone, np.ones_like(tone), 0.95 - 0.10 * tone])
    return 255 * np.sqrt(np.clip(tone, 0, 1))[..., None] * hue, ndimage.gaussian_filter(height, 0.8, mode="wrap"), np.full((SIZE, SIZE), 0.7)


def city():
    """How high over the ground the shadows in the city round the Penthouse reach, by day
    and as the sun sets, and how high what stands round each place is on the whole:
    TOPMOST in src/city.glsl in Veron is white. It is 1 m to a pixel, seen from above with
    -z on top."""
    around, ground, top = 1000, -105.0, 255.0
    high = np.zeros((2 * around, 2 * around), np.float32)
    built = json.loads((pathlib.Path(__file__).parent / "build/Penthouse.json").read_text())
    for one in built["shapes"]:
        if one["shape"] != "block" or built["materials"][one["of"]].get("kind") not in ("Tower", "City"):
            continue
        (x, y, z), (w, h, d) = one["at"], one["size"]
        # What is small on a roof would only leave blots.
        if w * d < 20:
            continue
        a, b, c, e = (round(v) + around for v in (x - w / 2, x + w / 2, z - d / 2, z + d / 2))
        spot = high[max(c, 0):e, max(a, 0):b]
        np.maximum(spot, y + h / 2 - ground, out=spot)
    out = []
    # SUNS in world/light.rs.
    for x, y, z in ((-0.5, 0.62, -0.85), (-0.72, 0.17, -1.0)):
        long = np.hypot(x, z)
        fall, x, z = y / long, x / long, z / long
        reach = np.zeros_like(high)
        for k in range(1, int(high.max() / fall) + 1):
            i, j = round(x * k), round(z * k)
            if max(abs(i), abs(j)) >= 2 * around:
                break
            # What stands k meters toward the sun from each place.
            to = tuple(slice(max(0, -n), min(2 * around, 2 * around - n)) for n in (j, i))
            of = tuple(slice(max(0, n), min(2 * around, 2 * around + n)) for n in (j, i))
            np.maximum(reach[to], high[of] - fall * k, out=reach[to])
        out.append(reach)
    out.append(ndimage.gaussian_filter(high, 13))
    half = slice(around - SIZE // 2, around + SIZE // 2)
    return np.dstack([a[half, half] for a in out]) / top * 255, None, None


WORLDS = {
    "Penthouse": [city],
    "WavePool": [paver, mosaic, ledge, thatch, sea],
    "SteveJobsTheater": [limestone, terrazzo, foliage],
}


def slopes(height):
    x = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2
    y = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
    long = np.sqrt(x * x + y * y + 1)
    return np.dstack([-x / long, -y / long])


def keep(out, at, color, height, rough):
    """What is white gives back a little less than all light."""
    if height is None:
        # Numbers, and not what something looks like.
        for suffix, picture, quality in [("", color, 95), ("-relief", np.full((SIZE, SIZE, 3), 128.0), 60)]:
            path = out / f"print-{at}{suffix}.jpg"
            Image.fromarray(np.clip(picture + 0.5, 0, 255).astype(np.uint8)).save(path, quality=quality, subsampling=0, optimize=True)
            print(path.name, path.stat().st_size // 1024, "KB")
        return
    color = np.clip(color, 0, 255) * 0.93
    relief = np.dstack([slopes(height) * 0.5 + 0.5, np.broadcast_to(rough, height.shape)])
    for suffix, picture, quality in [("", color / 255, 88), ("-relief", relief, 80)]:
        made = Image.fromarray((np.clip(picture, 0, 1) * 255 + 0.5).astype(np.uint8))
        path = out / f"print-{at}{suffix}.jpg"
        made.save(path, quality=quality, subsampling=0, optimize=True)
        print(path.name, path.stat().st_size // 1024, "KB")


def main(world, out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    where = {}
    for layer, make in enumerate(WORLDS[world]):
        keep(out, layer, *make())
        where[make.__name__] = dict(layer=layer)
    rows = ",\n".join(f"  {json.dumps(name)}: {json.dumps(p)}" for name, p in where.items())
    (out / "prints.json").write_text("{\n" + rows + "\n}\n")


if len(sys.argv) != 3 or sys.argv[1] not in WORLDS:
    sys.exit(__doc__)
main(*sys.argv[1:])
