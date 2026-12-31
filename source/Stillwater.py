#!/usr/bin/env python3
"""Builds Stillwater: build/Stillwater.json, a cabin by a lake.

Stillwater.json is written by hand. Here it gets the furniture it names, out of
furniture.py, with what that is made of.

    ./Stillwater.py
"""
import json
from pathlib import Path

import furniture
from kit import written

HERE = Path(__file__).resolve().parent
OUT = HERE / "build/Stillwater.json"
OUT.parent.mkdir(exist_ok=True)
world = json.loads((HERE / "Stillwater.json").read_text())
things, materials = world["things"], world["materials"]


def called(material):
    """Some have the name of another here."""
    return f"{material}-too" if material in own else material


def bring(shapes):
    for shape in shapes:
        bring(shape.get("shapes", []))
        name = shape.get("name")
        if shape["shape"] != "thing" or name in things:
            continue
        things[name] = [{**s, "of": called(s["of"])} if "of" in s else s for s in furniture.things[name]]
        for s in furniture.things[name]:
            if "of" in s:
                materials[called(s["of"])] = furniture.materials[s["of"]]
        bring(things[name])


own = set(materials)
bring(world["shapes"] + world["lake"]["shapes"])
for shapes in list(things.values()):
    bring(shapes)
for chair in world["chairs"].values():
    if "thing" in chair:
        bring([dict(shape="thing", name=chair["thing"])])
OUT.write_text(written(world))
print(f"{len(things)} things, {len(materials)} materials, {OUT.stat().st_size // 1024} KB")
