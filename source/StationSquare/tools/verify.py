"""Validate the packed world against the bake and optionally compare a reference ZIP."""

from pathlib import Path
import json
import zipfile
from hashlib import sha256
import subprocess
import sys
from io import BytesIO

from PIL import Image
from vwf import slim, BAKED

world = Path("StationSquare.vwf")
reference = set()
if len(sys.argv) > 1:
    with zipfile.ZipFile(sys.argv[1]) as z:
        for name in z.namelist():
            if not name.endswith("/"):
                reference.add(sha256(z.read(name)).digest())

with zipfile.ZipFile(world) as room:
    assert room.testzip() is None
    expected = {p.name for pattern in BAKED for p in Path("baked").glob(pattern)}
    expected.update(["thumbnail.png", "world.json"])
    assert len(expected) == len(room.namelist()) and expected == set(room.namelist())
    data = json.loads(room.read("world.json"))
    assert (
        data == slim(json.loads(Path("world.json").read_text())) and data["format"] == 1
    )
    assert len(data["seats"]) == 68 and len(data["parts"]) == 3
    assert {s["ambience"] + ".ogg" for s in data["sounds"]} == {
        n for n in expected if n.endswith(".ogg")
    }
    for name in sorted(expected):
        raw = room.read(name)
        assert sha256(raw).digest() not in reference, name
        if name == "world.json":
            continue
        path = Path(name) if name == "thumbnail.png" else Path("baked") / name
        assert raw == path.read_bytes(), name
        if name.endswith((".jpg", ".png")):
            with Image.open(BytesIO(raw)) as im:
                im.load()
                if name.startswith("print-"):
                    assert im.size == (1024, 1024)
                if name == "thumbnail.png":
                    assert im.size == (312, 162)
        if name.endswith(".ogg"):
            subprocess.run(
                [
                    "ffmpeg",
                    "-xerror",
                    "-loglevel",
                    "error",
                    "-i",
                    str(path),
                    "-f",
                    "null",
                    "-",
                ],
                check=True,
            )
    if reference:
        print(
            "No byte-identical files from", len(reference), "distinct reference files"
        )
    print(
        "Format",
        data["format"],
        "verified",
        len(expected),
        "entries and all ambience streams",
    )
    print(sha256(world.read_bytes()).hexdigest(), world)
