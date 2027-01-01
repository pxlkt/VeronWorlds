# Source

What the worlds here are made from: all of it, so that each can be changed and built again. Nobody needs it to use them.

| World | Source |
| --- | --- |
| Marquee | `Marquee.json`, written by hand |
| Penthouse | `Penthouse.json`, written by hand, and `Penthouse.py`, which builds the city round it, `kit.py`, `prints.py` |
| Station Square | [`StationSquare/`](StationSquare), which is built by itself |
| Steve Jobs Theater | `SteveJobsTheater.py`, `kit.py`, `prints.py`, `sounds/` |
| Stillwater | `Stillwater.json`, written by hand, and `Stillwater.py`, `furniture.py`, `kit.py`, `sounds/` |
| Wave Pool | `WavePool.py`, `kit.py`, `prints.py`, `sounds/` |

- `kit.py` has the tools to shape things with, and what stands in more than one world.
- `furniture.py` is what stands at Stillwater and in its cabin.
- `prints.py` draws the pictures that only one world is made of, like stone and thatch.
- `ambience.py` makes `sounds/` and those of Station Square from recordings that are in the public domain.

## Building one

```sh
./build.sh Stillwater
```

It writes the world, has [Veron](https://github.com/pxlkt/veron) work out its light, packs `Stillwater.vwf` and puts it in `index.json`. The light takes some minutes. `./build.sh Stillwater ../../veron 0.1` is a rough draft of it.

It needs Linux and:

- Veron's source in `../../veron`, or wherever the second argument says, with what it takes to build that
- `cjpeg`, from libjpeg-turbo or mozjpeg
- [uv](https://docs.astral.sh/uv/), for `prints.py` and `ambience.py`
- Pillow and [SF Pro](https://developer.apple.com/fonts), for the name on the wall of the Steve Jobs Theater

[Veron's docs](https://github.com/pxlkt/veron/blob/main/docs/WORLDS.md) say what is in a world's file.
