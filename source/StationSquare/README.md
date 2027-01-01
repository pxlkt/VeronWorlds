# Station Square

An unofficial fan recreation of the place in Sonic Adventure. It has nothing to do with Sega, and Sega didn't approve it.

It was modeled by looking at the original, and scripts in `tools/` build all of it. No meshes, textures or sounds of the game are in here, and none are needed to build it.

## Finding your way

- **Central Station:** turn from the screen toward the crossing, and go up both flights of stairs. The exit on the left of the ticket islands goes down to the casino.
- **Hotel and pool:** the corridor of the hotel leads from the plaza to the pool. Rings lie on its west side, and there are steps under water at both ends.
- **Park and City Hall:** right at the shops at the end of the station's street, left round the red brick corner, and left again.
- **Waterfront:** the stairs by the sea go up to the walkway. At its east end, the service stairs go down to the tunnels.

## Building it

On Linux, with Python 3.12, a C++17 compiler with OpenMP, Embree 4, FFmpeg with libopus, and the Noto fonts in `/usr/share/fonts/noto`:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./build.sh
```

It takes less than a minute, works out the light by itself, and leaves `StationSquare.vwf` in this folder.

`python tools/holes.py` looks every way from everywhere one can stand, which takes about 45 seconds. It tells of surfaces seen from behind, surfaces that flicker, looks that leave the world, and things that touch nothing, each with the line that built it. Run it after changing shapes. What it still finds is known: inside the pile of rings, hairlines far off, and windows and paint that lie just in front of what they are on.

With `VERON_ROOT` set to a checkout of [Veron](https://github.com/pxlkt/veron), `tools/render.sh` takes pictures of it in Veron. `tools/thumbnail.py` makes the one for the list out of those.

`art/` has pictures of Veron's own materials and what its three places are heard to do, which `../ambience.py` makes.
