"""Tileable material and relief maps. Colors in room.vert's square-root space."""

from lighting import *

# Seven Veron stock layers, seventeen bespoke prints.
stock = {
    "velvet": 0,
    "leather": 1,
    "walnut": 4,
    "plaster": 7,
    "concrete": 11,
    "marble": 12,
    "metal": 13,
}
prints = [
    "ashlar",
    "brick",
    "paving",
    "asphalt",
    "windows",
    "shop",
    "marbleblack",
    "mosaic",
    "ocean",
    "grate",
    "glass",
    "signs0",
    "sash",
    "door",
    "canopy",
    "room",
    "store",
]
# Base, diffuse reflectance as CSS, roughness multiplier, metal, repeat in decimetres.
catalog = {}


def material(k, layer, color, r=1, metal=0, size=32):
    catalog[k] = layer, np.array(bytes_to_rgb(color)), r, metal, size


def bytes_to_rgb(s):
    return list(bytes.fromhex(s))


for k, c in {
    ":bone": "f2e9ce",
    ":stone": "e2ccb0",
    "stone": "ded3ba",
    "sand": "e2bb84",
    "ochre": "c9894a",
    "rose": "d19c8c",
    "wine": "8b2731",
    "gravel": "b5a899",
}.items():
    material(k, "plaster" if k == "wine" else "concrete", c, 0.96, 0, 38)
for k, c in {
    ":brass": "e7ac54",
    ":iron": "2a3941",
    "patina": "3e796d",
    "copper": "9e5136",
    ":sky": "ffffff",
    ":tower": "ffffff",
    "!ice": "86efff",
    "!ivory": "ffe7be",
    "!rose": "ff5958",
    "!jade": "3dff89",
}.items():
    material(k, "metal", c, 1.05, 0.5 if k in (":brass", "copper") else 0.3, 7)
for k, c in {
    ":leaves": "70aa60",
    "lime": "a9cb5b",
    "laurel": "398164",
    "turf": "88af5e",
}.items():
    material(k, "canopy", c, 1.3, 0, 10 if k == "turf" else 16)
for k, c in {
    ":velvet": "186982",
    ":cherry": "af283f",
    ":teal": "216e71",
    ":tangerine": "ff531b",
}.items():
    material(k, "velvet" if k == ":velvet" else "leather", c, 1.14, 0, 13)
material(":walnut", "walnut", "864724", 0.91, 0, 24)
material("plinth", "ashlar", "514747", 1, 0, 66)
material("shaft", "ashlar", "a4a096", 1, 0, 66)
material("ashlar", "ashlar", "ecdcc2", 1, 0, 73)
material("brick", "brick", "bc6446", 1, 0, 37)
material("paving", "paving", "c1b8a3", 1, 0, 42)
material("asphalt", "asphalt", "57626b", 1, 0, 54)
material("pooltile", "paving", "e4d3c4", 0.79, 0, 34)
material("marble", "marble", "ede6d6", 0.84, 0, 42)
material("terrazzo", "paving", "ecd9b9", 0.74, 0, 34)
material("jade", "marbleblack", "ffffff", 0.59, 0, 42)
material("mosaic", "mosaic", "ffffff", 0.67, 0, 15)
material("shop", "shop", "ffffff", 0.67, 0.04, 0)
material("room", "room", "fff4dd", 0.7, 0.04, 0)
material("windows", "windows", "ffffff", 0.77, 0.08, 0)
material("skylight", "glass", "eff8ff", 0.64, 0.12, 0)
material("glass", "glass", "a7cada", 0.56, 0.11, 0)
material("grate", "grate", "849197", 0.9, 0.37, 14)
material("ocean", "ocean", "ffffff", 0.52, 0.1, 122)


# Painted ironwork, warm cut stone and the contrasting brick courses of the park.
for k, c in {
    "scarlet": "da3420",
    "saffron": "ffb824",
    "lemon": "ffecac",
    "cobalt": "285482",
    "bottle": "126548",
    "olive": "67663b",
    "porcelain": "fbf1e0",
    "paint": "c9ccc7",
    "silver": "b2c4cc",
    "curb": "d8b477",
    "roof": "497574",
    "terracotta": "9d5232",
    "enamel": "21459e",
    "violet": "633973",
    "turquoise": "19859b",
    "night": "1e1b29",
}.items():
    material(
        k,
        "metal" if k in ["silver", "enamel", "turquoise"] else "plaster",
        c,
        1.15 if k in ["silver", "enamel", "turquoise"] else 0.81,
        0.25 if k == "silver" else 0,
        7 if k in ["silver", "enamel", "turquoise"] else 32,
    )
for k, c in {
    "civic": "963b33",
    "redbrick": "bd4e36",
    "goldbrick": "fc973c",
    "ivory": "f5e2bd",
    "slate": "697270",
    "brownbrick": "935a42",
    "pink": "f3c7bd",
}.items():
    material(k, "brick", c, 1, 0, 41)
material("limestone", "ashlar", "fff3d5", 0.95, 0, 102)
material("mahogany", "walnut", "783617", 0.8, 0, 29)
material("wainscot", "walnut", "a34e25", 0.81, 0, 29)
material("ticketglass", "mosaic", "8b9684", 0.55, 0.12, 51)
material("sash", "sash", "fff8f3", 0.61, 0.09, 0)
material("door", "door", "faf1e8", 0.81, 0, 0)
material("store", "store", "e1efff", 0.49, 0.16, 0)
material("asphalt", "asphalt", "51677f", 1, 0, 49)
material("paving", "paving", "d4d4c5", 0.9, 0, 62)
material("skylight", "glass", "6382ff", 0.63, 0.08, 0)
material("terrazzo", "paving", "ffefd1", 0.69, 0, 106)
material("jade", "marbleblack", "ffffff", 0.56, 0, 100)
material("!red", "metal", "ff2521", 0.75, 0.25, 0)
material("!gold", "metal", "ffbf38", 0.75, 0.25, 0)

material("cement", "concrete", "95a6af", 1.19, 0, 38)
material("pipe", "concrete", "b7c8ca", 0.59, 0.38, 18)
material("rust", "metal", "b56841", 1, 0.41, 18)


def street_glass():
    # Sash frames and inset timber doors. The display glazing carries a soft
    # reflection of the facing street, plus reflections from the upper sky.
    for i in [12, 13]:
        y, x = np.mgrid[:1024, :1024].astype("f")
        q = x + 13 * np.sin(y / 256 + x / 101)
        shade = np.maximum(0, 1 - y / 903)
        skyline = 245 + 46 * np.cos(q // 192 * 2.8)
        sky = y < skyline
        windows = (q % 105 < 56) & ((y - skyline) % 129 < 81)
        light = np.where(sky, 1, np.where(windows, 0.18, 0.37)) * shade
        a = light[:, :, None] * [110, 154, 201] + [20, 26, 33]
        slats = np.cos(x / 14) * 0.12 + 0.7
        drape = np.minimum(x % 512, 512 - x % 512) < (71 + 42 * np.cos(y / 178))
        a += (slats * drape * ((y > 230) & (i == 12)))[:, :, None] * [94, 80, 64]
        im = Image.fromarray(a.clip(0, 255).astype("uint8"))
        d = ImageDraw.Draw(im)
        metal = (
            ["#1c2221", "#8e836e", "#383c3a", "#b5ae95"]
            if i != 13
            else ["#251911", "#9a5932", "#522812", "#c6814d"]
        )

        def frame(x, y, w, h, r):
            for j, (col, t) in enumerate(zip(metal, [0.32, 0.18, 0.38, 0.12])):
                d.rectangle(
                    [x, y, x + w, y + h], outline=col, width=max(1, round(t * r))
                )
                pad = round(t * r)
                x += pad
                y += pad
                w -= pad * 2
                h -= pad * 2

        if i == 12:
            for x in [0, 512]:
                for y, h in [(0, 304), (304, 719)]:
                    frame(x, y, 511, h, 24)
                d.line([x + 256, 0, x + 256, 304], "#d9cfb7", 11)
        if i == 13:
            for x in [0, 512]:
                d.rectangle([x, 702, x + 511, 1023], fill="#602f16")
                frame(x, 0, 511, 1023, 54)
                for y, h in [(37, 201), (238, 463), (701, 258)]:
                    frame(x + 40, y, 431, h, 30)
                for j in [0, 1]:
                    frame(x + 65 + 195 * j, 731, 180, 195, 17)
        a = np.array(im)
        save(i, a, a.mean(-1) * 0.25, 0.34 if i != 13 else 0.61)


def displays():
    """Four shop windows: a tailor's, a baker's, a bookshop and one for gifts."""
    shop = np.random.default_rng(77)
    im = Image.new("RGB", (2048, 2048))
    d = ImageDraw.Draw(im)
    bright = ["#c8553d", "#e0a458", "#4f8a8b", "#f2e3c6", "#7a4b8c", "#2f5d8a", "#8ab17d", "#d98aa0"]
    pick = lambda c: c[int(shop.integers(len(c)))]
    for k in range(4):
        x0, y0 = k % 2 * 1024, k // 2 * 1024
        top, low = [("#e9c795", "#a8743f"), ("#f3d9a4", "#b98047"), ("#c9b58c", "#6f5334"), ("#d6d3b4", "#7c8a74")][k]
        top, low = np.array(bytes_to_rgb(top[1:])), np.array(bytes_to_rgb(low[1:]))
        for y in range(1024):
            d.line((x0, y0 + y, x0 + 1023, y0 + y), tuple((top + (low - top) * y / 1023).astype(int)))

        def box(x, y, u, v, c, line=None):
            d.rectangle((x0 + x, y0 + y, x0 + u, y0 + v), c, line, 3)

        def oval(x, y, u, v, c):
            d.ellipse((x0 + x, y0 + y, x0 + u, y0 + v), c)

        def shape(points, c):
            d.polygon([(x0 + x, y0 + y) for x, y in points], c)

        # Side walls give it depth, and a low stage is what the goods stand on.
        shape([(0, 0), (110, 120), (110, 800), (0, 900)], "#7d5636")
        shape([(1024, 0), (914, 120), (914, 800), (1024, 900)], "#7d5636")
        shape([(110, 770), (914, 770), (1024, 900), (0, 900)], "#9c6b3f")
        box(0, 842, 1023, 1023, "#51321d")
        if k == 0:
            box(140, 300, 884, 312, "#5b3a22")
            for i in range(13):
                x, w, h = 160 + i * 54, int(shop.integers(38, 50)), int(shop.integers(190, 270))
                c = pick(bright)
                shape([(x + 4, 322), (x + w - 4, 322), (x + w, 322 + h), (x, 322 + h)], c)
                d.line((x0 + x + w / 2, y0 + 326, x0 + x + w / 2, y0 + 316 + h), "#201810", 2)
            for x, c, e in [(270, "#2f5d8a", "#f2e3c6"), (520, "#b23a48", "#2b2b2b"), (760, "#4f8a8b", "#e0a458")]:
                box(x - 6, 720, x + 6, 838, "#2e2118")
                oval(x - 52, 826, x + 52, 850, "#2e2118")
                oval(x - 30, 372, x + 30, 446, "#e8cfae")
                box(x - 12, 436, x + 12, 470, "#e8cfae")
                shape([(x - 86, 486), (x - 30, 456), (x + 30, 456), (x + 86, 486), (x + 72, 590), (x + 92, 760), (x - 92, 760), (x - 72, 590)], c)
                shape([(x - 26, 456), (x + 26, 456), (x, 560)], e)
                box(x - 72, 586, x + 72, 602, e)
        if k == 1:
            for y in (390, 530, 670):
                box(120, y, 904, y + 16, "#5b3a22")
                x = 140
                while x < 850:
                    w = int(shop.integers(60, 105))
                    c = pick(["#c98a45", "#b87333", "#dba35c", "#e8c48a", "#a9652b"])
                    oval(x, y - w * 0.72, x + w, y + w * 0.25, c)
                    for j in (0.3, 0.5, 0.7):
                        d.line((x0 + x + w * j, y0 + y - w * 0.56, x0 + x + w * (j - 0.1), y0 + y - w * 0.25), "#f4dcae", 4)
                    box(x - 4, y, x + w + 4, y + 16, "#5b3a22")
                    x += w + 14
            for x, tiers in [(250, 3), (520, 4), (780, 3)]:
                oval(x - 110, 812, x + 110, 846, "#efe6d2")
                for j in range(tiers):
                    r = 92 - j * 22
                    box(x - r, 778 - j * 44, x + r, 824 - j * 44, pick(["#f6e7d8", "#e9a6ae", "#7c4a2d", "#f2cf87"]))
                    for q in range(-r, r, 18):
                        oval(x + q, 770 - j * 44, x + q + 18, 790 - j * 44, "#fff6ea")
                oval(x - 12, 752 - (tiers - 1) * 44, x + 12, 778 - (tiers - 1) * 44, "#b3202c")
        if k == 2:
            for y in range(330, 760, 108):
                box(112, y, 912, y + 14, "#40291a")
                x = 122
                while x < 890:
                    w, h = int(shop.integers(14, 34)), int(shop.integers(62, 92))
                    c = pick(bright + ["#37474f", "#6d2e46", "#3c6e47"])
                    box(x, y - h, min(x + w, 908), y - 1, c, "#2c1e14")
                    if w > 20:
                        box(x + 5, y - h + 12, x + w - 5, y - h + 18, "#ecd9a8")
                    x += w + 1
            for x, c in [(190, "#b23a48"), (390, "#2f5d8a"), (610, "#3c6e47"), (810, "#e0a458")]:
                shape([(x - 62, 700), (x + 62, 700), (x + 74, 836), (x - 74, 836)], c)
                box(x - 42, 726, x + 42, 744, "#f2e3c6")
                oval(x - 26, 756, x + 26, 808, "#f2e3c6")
        if k == 3:
            for y in (400, 560):
                box(130, y, 894, y + 14, "#5d6b57")
            for y in (400, 560, 832):
                x = 150 if y < 800 else 110
                while x < 840:
                    w, h, c = int(shop.integers(46, 84)), int(shop.integers(60, 118)), pick(bright)
                    if shop.random() < 0.5:
                        oval(x, y - h * 0.8, x + w, y, c)
                        box(x + w * 0.36, y - h, x + w * 0.64, y - h * 0.7, c)
                        oval(x + w * 0.16, y - h * 0.68, x + w * 0.38, y - h * 0.4, "#fff3dd")
                    else:
                        box(x, y - h * 0.8, x + w, y - 1, c)
                        box(x + w * 0.42, y - h * 0.8, x + w * 0.58, y - 1, "#fff3dd")
                        box(x, y - h * 0.5, x + w, y - h * 0.38, "#fff3dd")
                    x += w + 16
        for x in (256, 512, 768):
            d.line((x0 + x, y0, x0 + x, y0 + 232), "#2e2118", 5)
            shape([(x - 20, 226), (x + 20, 226), (x + 58, 268), (x - 58, 268)], "#2f4a46")
            oval(x - 34, 256, x + 34, 286, "#fff7dc")
    a = np.asarray(im.resize((1024, 1024), Image.Resampling.LANCZOS)).astype("f")
    y, x = np.mgrid[:1024, :1024].astype("f")
    u, v = x % 512 / 512, y % 512 / 512
    # Lamps light the goods. The glass has the sky in it, and a streak of the street.
    a *= (0.5 + 0.58 * np.exp(-(((v - 0.42) / 0.33) ** 2)))[:, :, None]
    a += cv2.GaussianBlur(np.maximum(a - 200, 0), (0, 0), 15) * 0.7
    streak = np.clip(1 - abs((u + v * 0.6 - 0.86) / 0.11), 0, 1) + 0.6 * np.clip(
        1 - abs((u + v * 0.6 - 1.1) / 0.04), 0, 1
    )
    a += (0.16 * streak + 0.3 * np.clip(0.34 - v, 0, 1))[:, :, None] * [150, 185, 215]
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * 512
    a *= np.clip(edge / 26, 0.25, 1)[:, :, None]
    a[edge < 7] = [34, 26, 19]
    save(16, a, np.where(edge < 7, 40, 0), 0.34)


def lettering():
    font = "/usr/share/fonts/noto/NotoSans-Bold.ttf"
    serif = "/usr/share/fonts/noto/NotoSerif-Bold.ttf"
    assert len(signs) <= 14
    lookup = {}
    for l in range(1):
        pic = Image.new("RGB", (1024, 1024), "#1f2825")
        d = ImageDraw.Draw(pic)
        for i, (k, (title, j, ratio)) in enumerate(
            sorted(signs.items())[l * 14 : l * 14 + 14]
        ):
            x = 512 * (i % 2)
            y = i // 2 * 144
            fg = ["#a6edff", "#ffcf7f", "#c5fff2", "#ffe2a1"][j]
            bg = ["#0a2631", "#711332", "#0b493e", "#1b272a"][j]
            d.rectangle((x, y, x + 511, y + 143), fill=bg)
            d.rounded_rectangle(
                (x + 12, y + 13, x + 499, y + 130), 7, outline=fg, width=2
            )
            d.rectangle((x + 16, y + 18, x + 495, y + 125), outline="#b09058")
            f = ImageFont.truetype(serif if j in [1, 3] else font, 92)
            text = Image.new("L", (int(f.getlength(title)) + 22, 185))
            ImageDraw.Draw(text).text((9, 5), title, fill=255, font=f)
            text = text.crop(text.getbbox())
            ww = min(437, int(345 * text.width / max(1, text.height) / ratio))
            hh = min(73, int(437 * ratio * 115 / 489 * text.height / text.width))
            text = text.resize((ww, hh), Image.Resampling.LANCZOS)
            pic.paste(
                fg,
                (
                    x + 256 - ww // 2,
                    y + 72 - hh // 2,
                    x + 256 - ww // 2 + ww,
                    y + 72 - hh // 2 + hh,
                ),
                text,
            )
            lookup[k] = [l + 11, x + 10, y + 10, 492, 124]
            material(k, "signs" + str(l), "ffffff", 0.85, 0, 0)
        save(l + 11, np.asarray(pic), np.full((1024, 1024), 130.0), 0.51)
    return lookup


def save(layer, rgb, h, rough):
    rgb = np.clip(rgb, 0, 255).astype("uint8")
    name = out / f"print-{layer}.jpg"
    Image.fromarray(rgb).save(name, quality=95, subsampling=0)
    a, b = np.gradient(cv2.GaussianBlur(h.astype("f"), (5, 5), 1.18))
    relief = np.stack(
        [128 - b * 2.7, 128 - a * 2.7, rough * 255 + np.zeros_like(a)], -1
    )
    jpg(f"print-{layer}-relief.jpg", relief, 93)


def facade(shop):
    rng = np.random.default_rng(252 + shop)
    im = Image.new("RGB", (1024, 1024), "#162a30")
    d = ImageDraw.Draw(im)
    for x in range(0, 1024, 3):
        a = int(rng.integers(0, 10))
        d.rectangle([x, 0, x + 2, 1023], (31 + a, 44 + a, 51 + a))
    for j in range(3 if shop else 2):
        x = j * 1024 // (3 if shop else 2)
        w = 1024 // (3 if shop else 2)
        for k in range(13):
            y = 110 + k * 65
            d.rectangle((x + 6, y, x + w - 8, y + 4), "#10212b")
        for i in range(13 if shop else 4):
            y = (i % 3) * 202 + 300
            x0 = x + 25 + (i // 3) * 68
            d.rectangle(
                (x0, y, x0 + 49, y + 120),
                rng.choice(
                    ["#604c35", "#885e39", "#373934", "#293a42", "#b8794e"]
                ).item(),
            )
        for k in [0, 1, 2]:
            y = k * 202 + 419
            d.rectangle((x + 8, y, x + w - 9, y + 13), "#6f452e")
        d.line((x + w / 2, 0, x + w / 2, 196), "#382b1f", 6)
        d.ellipse((x + w / 2 - 49, 173, x + w / 2 + 49, 216), "#ffbd68")
        d.ellipse((x + w / 2 - 29, 184, x + w / 2 + 29, 211), "#ffebc3")
    if not shop:
        for i in range(55):
            x = i * 19
            v = int(46 + 22 * cos(i * 1.27))
            if x < 170 or x > 853 or 505 < x < 538:
                d.rectangle((x, 0, x + 19, 1023), (v + 32, v + 23, v + 16))
        for j in range(17):
            d.rectangle((0, j * 17, 1024, j * 17 + 10), "#866d54")
    a = np.asarray(im).astype("f")
    y, x = np.mgrid[:1024, :1024]
    bloom = cv2.GaussianBlur(np.maximum(a - 130, 0), (0, 0), 41)
    a += bloom * 1.65
    a += ((1 - y / 1024) * 0.66 + 0.32 * (np.sin(0.011 * x + 0.007 * y) > 0.45))[
        :, :, None
    ] * [50, 78, 99]
    im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)

    def edge(x, y, u, v):
        d.line((x, y, u, v), "#151c1e", 23)
        d.line((x + 4, y + 4, u + 4, v + 4), "#8d7c65", 5)

    for x in [0, 340, 680, 1023] if shop else [0, 256, 512, 768, 1023]:
        edge(x, 0, x, 1024)
    for y in [0, 229, 1023] if shop else [0, 322, 679, 1023]:
        edge(0, y, 1024, y)
    for j in range(7):
        d.rectangle(
            [j * 5, j * 5, 1023 - j * 5, 1023 - j * 5],
            outline=[
                "#201d19",
                "#595143",
                "#978469",
                "#51453a",
                "#564639",
                "#2e221b",
                "#bea378",
            ][j],
            width=5,
        )
    return np.array(im)


def canopy():
    # Layered, tileable stippled foliage, with raised central veins.
    rng = np.random.default_rng(337)
    a = np.zeros((1024, 1024), np.uint8) + 78
    for i in range(5800):
        x, y = rng.integers(0, 1024, 2)
        l = rng.integers(10, 36)
        angle = rng.random() * 2 * pi
        v = np.array([cos(angle), sin(angle)]) * l
        u = np.array([v[1], -v[0]]) * 0.42
        val = int(rng.integers(103, 244))
        for b in [0, 1024] if x < 40 else [-1024, 0] if x > 983 else [0]:
            for d in [0, 1024] if y < 40 else [-1024, 0] if y > 983 else [0]:
                o = np.array([x + b, y + d])
                pts = np.array(
                    [
                        o - v,
                        o + u - 0.29 * v,
                        o + u * 0.86 + v * 0.34,
                        o + v,
                        o - u * 0.87 + v * 0.28,
                        o - u - 0.21 * v,
                    ]
                ).astype("i")
                cv2.fillConvexPoly(a, pts, val)
                cv2.fillConvexPoly(a, pts[[0, 1, 2, 3]], min(255, val + 28))
                cv2.line(a, tuple(pts[0]), tuple(pts[3]), val - 37, 2)
    val = a.astype(float) + rng.normal(size=a.shape) * 8
    save(14, np.stack([val] * 3, -1), val * 0.29, 0.89)


def apartment():
    # Lit rooms are recessed behind a pair of curtains and a sash.
    im = Image.new("RGB", (1024, 1024), "#503f36")
    d = ImageDraw.Draw(im)
    for y in range(1024):
        v = int(95 + 76 * np.exp(-(((y - 316) / 296) ** 2)))
        d.line((0, y, 1024, y), (v, int(v * 0.79), int(v * 0.53)))
    d.polygon([(0, 0), (1024, 0), (846, 146), (120, 146)], "#745e4e")
    d.rectangle((184, 280, 465, 597), "#493834")
    d.rectangle((198, 294, 451, 583), "#a78f71")
    d.polygon([(200, 560), (255, 451), (302, 494), (394, 390), (450, 556)], "#657674")
    d.rectangle((0, 803, 1024, 1024), "#654337")
    d.rectangle((578, 628, 941, 857), "#3e3830")
    d.line((726, 521, 726, 645), "#292d2e", 17)
    d.polygon([(653, 353), (793, 353), (850, 531), (601, 531)], "#ffdc92")
    d.ellipse((602, 511, 847, 544), "#fff3ca")
    glow = np.maximum(np.asarray(im, dtype=float) - 178, 0)
    a = np.asarray(im, dtype=float) + cv2.GaussianBlur(glow, (0, 0), 54) * 2
    im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    for x in range(0, 1024, 3):
        if x < 127 or x > 843:
            v = int(109 + 29 * cos(x / 12))
            d.rectangle((x, 0, x + 3, 1023), (v, int(v * 0.75), int(v * 0.61)))
    for x in [8, 509, 1015]:
        d.line([x, 0, x, 1024], "#1e282a", 25)
        d.line([x + 10, 0, x + 10, 1024], "#877761", 5)
    for y in [10, 242, 1014]:
        d.line([0, y, 1024, y], "#1e282a", 32)
        d.line([0, y + 12, 1024, y + 12], "#877761", 6)
    a = np.asarray(im)
    save(15, a, a.mean(-1) * 0.23, 0.4)


def patterns():
    street_glass()
    displays()
    canopy()
    apartment()
    rng = np.random.default_rng(723)
    Y, X = np.mgrid[0:1024, 0:1024].astype("f")

    def noise(n):
        a = rng.normal(size=(n, n)).astype("f")
        return cv2.remap(
            a, X * n / 1024, Y * n / 1024, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP
        )

    grain = noise(64) * 0.39 + noise(267) * 0.34 + noise(1024) * 0.47
    fine = noise(377) * 0.5 + noise(990)
    haze = noise(8) + noise(24) * 0.5 + noise(53) * 0.31
    for i, (w, h, bevel) in enumerate(
        [
            (256, 128, 3),
            (144, 48, 5),
            (128, 128, 3),
            (1024, 1024, 0),
            (0, 0, 0),
            (0, 0, 0),
            (128, 128, 3),
            (64, 64, 4),
            (0, 0, 0),
            (32, 128, 5),
            (256, 512, 9),
        ]
    ):
        if i in (4, 5):
            a = facade(i == 5)
            save(i, a, a.mean(-1) * 0.37, 0.42)
            continue
        if i == 8:
            sea = noise(24) * 0.32 + noise(65) * 0.37 + noise(192) * 0.31
            foam = 20 * np.maximum(0, sea + 0.2) ** 2
            save(
                i,
                np.stack(
                    [25 + foam, 126 + foam + 18 * haze, 154 + foam + 19 * haze], 2
                ),
                sea * 9,
                0.44,
            )
            continue
        if i == 1:
            w, h = 128, 64
        row = np.floor(Y / h)
        x = X + (row % 2) * w / 2 * (i in [0, 1])
        a = x % w
        b = Y % h
        r = np.minimum(np.minimum(a, w - a), np.minimum(b, h - b))
        tint = rng.normal(size=(1024 // h, 1024 // w))[
            row.astype(int), (x // w).astype(int) % (1024 // w)
        ]
        p = (
            np.clip((r + grain * 0.74) / (bevel + 0.001), 0, 1)
            if bevel
            else np.ones_like(a)
        )
        v = grain * 11 + haze * 4 + tint * 6
        color = np.stack([v] * 3, 2) + [218, 218, 218]
        z = p * 23 + grain * 1.1
        rough = 0.77
        if i == 1:
            color = np.stack([v * 1.5 + 222, v * 1.75 + 208, v * 1.9 + 193], 2)
            z += grain * 3.8 + haze * 1.5
        if i == 3:
            color += fine[:, :, None] * 24 - 32
            z = fine * 6.2 + grain * 4.0
            rough = 0.64 + np.clip(haze * 0.11, -0.24, 0.24)
        if i == 6:
            # Dark green marble squares with cream inlays and small corner keys.
            vein = np.exp(-np.abs(np.sin((X + Y * 1.95 + noise(8) * 31) / 68)) * 13)
            border = (r < 5) | ((abs(X % 128 - 64) + abs(Y % 128 - 64)) > 113)
            color = (
                np.where(border[:, :, None], [240, 225, 185], [21, 80, 66])
                + (v * 0.61 + vein * 25)[:, :, None]
            )
            p = np.clip(r / 1.3, 0, 1)
            z = p * 6 + grain * 0.53
            rough = 0.43
        if i == 7:
            color = np.stack([57 + tint * 12, 148 + tint * 20, 167 + tint * 14], 2)
        if i == 9:
            color = np.stack([v] * 3, 2) + 202
            p = np.clip((10 - r) / 4, 0, 1)
            z = 51 * p
        if i == 10:
            color = np.stack([104 + v + Y / 22, 169 + v + Y / 24, 205 + v + Y / 33], 2)
            rough = 0.42
        edge = (
            [28, 37, 41]
            if i in [9, 10]
            else [85, 85, 82]
            if i != 1
            else [255, 227, 187]
        )
        color = color * p[:, :, None] + np.array(edge) * (1 - p[:, :, None])
        save(i, color, z, rough)


if __name__ == "__main__":
    signs.update(pickle.load(open("scene.pkl", "rb"))[-1])
    patterns()
    cuts = lettering()
    (out / "prints.json").write_text(
        json.dumps(
            {
                **{s: dict(layer=i) for i, s in enumerate(prints)},
                **{s[1:]: dict(layer=l, cut=q) for s, (l, *q) in cuts.items()},
            }
        )
    )
