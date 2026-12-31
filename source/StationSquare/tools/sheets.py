from PIL import Image
from pathlib import Path


def show(keys, w, cols, name, folder="views"):
    h = round(w * 5 / 8)
    out = Image.new("RGB", (w * cols, h * ((len(keys) + cols - 1) // cols)))
    for k, key in enumerate(keys):
        f = Path(folder) / f"StationSquare-{key}.png"
        out.paste(
            Image.open(f).resize((w, h), Image.Resampling.LANCZOS),
            ((k % cols) * w, (k // cols) * h),
        )
    out.save(name + ".png")


if __name__ == "__main__":
    for time in ["day", "sunset", "night"]:
        show([f"{time}-{i}" for i in range(28)], 372, 4, "checks/" + time)
