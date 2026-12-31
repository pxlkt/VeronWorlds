# Source

What the worlds here are made with. Nobody needs it to use them.

| World | Made by |
| --- | --- |
| `Marquee.vwf` | [`cinema.json`](https://github.com/pxlkt/veron/blob/main/worlds/cinema.json) in Veron |
| `Penthouse.vwf` | [`penthouse.json`](https://github.com/pxlkt/veron/blob/main/worlds/penthouse.json) in Veron |
| `StationSquare.vwf` | [`StationSquare/`](StationSquare), which does all of it by itself |
| `SteveJobsTheater.vwf` | `SteveJobsTheater.py`, `kit.py`, `prints.py` |
| `Stillwater.vwf` | [`stillwater.json`](https://github.com/pxlkt/veron/blob/main/worlds/stillwater.json) in Veron |
| `WavePool.vwf` | `WavePool.py`, `kit.py`, `prints.py` |

The Marquee, Penthouse, Stillwater and the Wave Pool come with Veron. The first three are written by hand, so there is no script for them.

## Wave Pool and Steve Jobs Theater

The scripts write the world, and [Veron](https://github.com/pxlkt/veron) works out its light. That needs its source, Rust and `cjpeg`, on Linux. `prints.py` runs with [uv](https://docs.astral.sh/uv/). The name on the theater's wall is made from [SF Pro](https://developer.apple.com/fonts), which `SteveJobsTheater.py` needs to be installed (and Pillow).

With Veron's source in `../../veron`:

```sh
./SteveJobsTheater.py
./prints.py steve-jobs-theater ../../veron/rooms/steve-jobs-theater

cd ../../veron
theater=../VeronWorlds/source/build/steve-jobs-theater.json
VERON_WORLD=$(realpath $theater) scripts/rooms.sh steve-jobs-theater
sdk/vwf.py $theater rooms/steve-jobs-theater ../VeronWorlds/images/SteveJobsTheater.png ../VeronWorlds/SteveJobsTheater.vwf
```

The Wave Pool is the same with `WavePool` and `wave-pool`. Veron comes with it, so its own copy of these scripts is in `scripts/` there.

## Afterwards

`sdk/library.py ../VeronWorlds`, in Veron, writes `index.json` and `images/` again.
