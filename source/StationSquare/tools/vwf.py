#!/usr/bin/env python3
"""Pack a world into a .vwf, which is all of it in one file (docs/WORLDS.md).

    sdk/vwf.py worlds/fair.json rooms/fair thumbnail.png [fair.vwf]

It takes the world's file, the folder that scripts/rooms.sh baked it into, and a picture
for the panel. Other .ogg files in the folder are for the `ambience` of its parts. In
~/.local/share/veron/worlds, Veron has it among the rooms. Python is all it needs.
"""
import argparse
import json
import sys
import zipfile
from pathlib import Path

# Which Veron can read it: `FORMAT` in src/environment/world/file.rs. It goes up when a world
# may have what older ones do not know.
FORMAT = 1
# What Veron looks for. The lighter mesh is for browsers on small computers.
BAKED = ["mesh.gz", "mesh-light.gz", "prints.json", "light-*.jpg", "way-*.jpg", "around-*.jpg", "print-*.jpg", "*.ogg"]
NEEDED = ["mesh.gz", "light-4.jpg"]


def slim(world):
    """Without what only the baker reads, as browser/build.rs has it: all shapes but
    those of what can be taken along, of its lifts, and of what stands by a lake."""
    left = [item["thing"] for item in world.get("items", [])]
    if lifts := world.get("lifts"):
        left += [lifts[k] for k in ("cab", "leaf", "gate")]
    things, materials = {}, {}

    def keep(shapes):
        for shape in shapes:
            if shape["shape"] == "thing":
                left.append(shape["name"])
            elif shape["shape"] == "seated":
                keep(shape["shapes"])
            elif shape.get("of") in world["materials"]:
                materials[shape["of"]] = world["materials"][shape["of"]]

    keep(world.get("lake", {}).get("shapes", []))
    while left:
        name = left.pop()
        if name not in things:
            things[name] = world["things"][name]
            keep(things[name])
    return {"format": FORMAT, **world, "things": things, "materials": materials, "shapes": []}


def pack(world, baked, thumbnail, out):
    files = {p.name: p.read_bytes() for kind in BAKED for p in sorted(baked.glob(kind))}
    if lost := [name for name in NEEDED if name not in files]:
        sys.exit(f"{baked} has no {', '.join(lost)}: scripts/rooms.sh makes them")
    files["world.json"] = json.dumps(slim(json.loads(world.read_text())), separators=(",", ":")).encode()
    files["thumbnail.png"] = thumbnail.read_bytes()
    out.parent.mkdir(parents=True, exist_ok=True)
    # Veron never sees half of one.
    aside = out.with_name(out.name + ".new")
    with zipfile.ZipFile(aside, "w") as z:
        for name, data in sorted(files.items()):
            # Always of the same time, so that the same files make the same .vwf.
            about = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            about.external_attr = 0o644 << 16
            # The others are compressed already.
            about.compress_type = zipfile.ZIP_DEFLATED if name.endswith(".json") else zipfile.ZIP_STORED
            z.writestr(about, data, compresslevel=9)
    aside.replace(out)
    print(f"{out}: {len(files)} files, {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description="Pack a world into a .vwf.")
    args.add_argument("world", type=Path)
    args.add_argument("baked", type=Path)
    args.add_argument("thumbnail", type=Path)
    args.add_argument("out", type=Path, nargs="?")
    args = args.parse_args()
    pack(args.world, args.baked, args.thumbnail, args.out or Path(args.world.stem + ".vwf"))
