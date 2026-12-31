#!/usr/bin/env -S uv run -q
# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""Makes sounds/*.ogg: what Stillwater and the Wave Pool are heard to do by themselves.

    ./ambience.py <folder for the recordings>

All the recordings are from freesound.org and in the public domain (CC0). They
are fetched once. Each file goes round without a seam: its last second is its
first again, so Veron may turn anywhere within that. It is as loud as it should
be heard.

A wave of WavePool.py gets to the shore every 4 seconds, and the highest every 48.
That is how long all of these are, and they begin with the highest, so what is
heard is what is seen.
"""
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, resample_poly, sosfiltfilt

RATE = 48000
LONG, OVER = 48, 1
EVERY = 4
RECORDINGS = {
    "tank": ("817/817173_2524442", "Water Laps in Tank, by craigsmith"),
    "lake": ("614/614299_6501596", "Gentle waves on a lake, by TheFlyFishingFilmmaker"),
    "pines": ("715/715696_97550", "130914 Wind in pine trees, by TRP"),
    "stove": ("525/525253_11431915", "Wood Fire, Inside Stove, by D.jones"),
}
to = Path(__file__).resolve().parent / "sounds"
seed = np.random.default_rng(48)


def recording(folder, name):
    path = folder / f"{name}.ogg"
    if not path.exists():
        at = f"https://cdn.freesound.org/previews/{RECORDINGS[name][0]}-hq.ogg"
        ask = urllib.request.Request(at, headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(ask, timeout=60).read())
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-"],
        check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(pcm, "<f4").reshape(-1, 2).astype(float)


def band(x, low=None, high=None, order=2):
    # What goes round has no ends for a filter to be off at.
    over = RATE if len(x) == LONG * RATE else 0
    if over:
        x = np.concatenate([x[-over:], x, x[:over]])
    if low:
        x = sosfiltfilt(butter(order, low, "highpass", fs=RATE, output="sos"), x, axis=0)
    if high:
        x = sosfiltfilt(butter(order, high, "lowpass", fs=RATE, output="sos"), x, axis=0)
    return x[over:len(x) - over]


def db(v):
    return 10 ** (v / 20)


def level(x, to):
    """As loud as this, from -1 to 1 being 0 dB."""
    return x * db(to) / np.sqrt((x ** 2).mean())


def loop(x, mix=3.):
    """LONG seconds that go round, of a recording of something that goes on."""
    n, m = LONG * RATE, int(mix * RATE)
    # One that is shorter is laid over its own beginning until it is enough.
    fade = np.sin(np.linspace(0, np.pi / 2, m))[:, None]
    out = x
    while len(out) < n + m:
        out = np.concatenate([out[:-m], out[-m:] * fade[::-1] + x[:m] * fade, x[m:]])
    head = out[:m] * fade + out[n:n + m] * fade[::-1]
    return np.concatenate([head, out[m:n]])


def round_and_round(parts):
    """Puts each of `(when, samples)` in LONG seconds, past the end at the start."""
    n = LONG * RATE
    out = np.zeros((n, 2))
    for when, x in parts:
        i = (int(when * RATE) + np.arange(len(x))) % n
        np.add.at(out, i, x)
    return out


def washes(tank):
    """Each wave as it breaks and runs up the slope."""
    # Where one laps in the recording, in seconds, and nowhere else is it loud.
    laps = [(6., 5.2), (12.8, 5.2), (19.4, 5.2), (26.2, 5.2)]
    parts = []
    for k in range(LONG // EVERY):
        when = k * EVERY
        high = .55 + .45 * np.cos(2 * np.pi * when / LONG)
        # From several places along the shore at once, none quite like another.
        for side, late in ((-.7, .1), (.05, 0.), (.75, .22)):
            at, long = laps[seed.integers(len(laps))]
            at += seed.uniform(-.2, .2)
            x = tank[int(at * RATE):int((at + long) * RATE), 0]
            slower = int(seed.integers(100, 124))
            x = resample_poly(x, slower, 100)
            t = np.arange(len(x)) / RATE
            # It swells as it comes and hisses out over the tiles.
            crest = seed.uniform(1.2, 1.8)
            gone = seed.uniform(.85, 1.35)
            shape = np.where(t < crest, np.sin(np.clip(t / crest, 0, 1) * np.pi / 2) ** 3,
                             np.exp(-np.maximum(t - crest, 0) / gone))
            shape *= np.clip((t[-1] - t) / .5, 0, 1)
            x = x * shape
            # The higher, the brighter.
            x = band(x, low=130, high=(1600 + 3000 * high) * seed.uniform(.8, 1.3))
            pan = (side + 1) * np.pi / 4
            both = np.stack([x * np.cos(pan), x * np.sin(pan)], 1)
            # No wave ever breaks quite on time.
            sooner = crest - seed.uniform(-.12, .12) - late
            parts.append((when - sooner, both * high ** 1.05 * seed.uniform(.8, 1.15)))
    return round_and_round(parts)


def keep(name, x):
    x = x - x.mean(0)
    x = np.concatenate([x, x[:OVER * RATE]])
    peak = abs(x).max()
    assert peak < .7, f"{name}: {peak}"
    to.mkdir(exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-i", "-",
         "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact",
         "-c:a", "libopus", "-b:a", "48k", "-application", "audio", to / f"{name}.ogg"],
        input=x.astype("<f4").tobytes(), check=True)
    loud = 20 * np.log10(np.sqrt((x ** 2).mean()))
    print(f"{name}: {loud:.1f} dB, peak {20 * np.log10(peak):.1f}, "
          f"{(to / f'{name}.ogg').stat().st_size // 1024} KB")


def lakeside(folder):
    """Stillwater: small waves, wind in the pines, and the fires. The cabin has a stove."""
    # Later in the recording there is an engine far off.
    laps = level(band(loop(recording(folder, "lake")[4 * RATE:62 * RATE]), low=140, high=7000), -46)
    laps = np.tanh(laps / .07) * .07
    wind = level(band(loop(recording(folder, "pines")[62 * RATE:122 * RATE]), low=90, high=5000), -52)
    fire = band(loop(recording(folder, "stove")[14 * RATE:75 * RATE]), low=200, high=9000)
    fire = np.tanh(level(fire, -46) / .15) * .15
    keep("lake", laps + wind + fire * db(-13))
    keep("cabin", fire + level(band(laps + wind, high=600), -57))


def main():
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    tank, lake, pines = (recording(folder, name) for name in ("tank", "lake", "pines"))
    # There is nothing here for them to echo from.
    waves = level(washes(tank), -43)
    # The sea is beyond the garden, and a light wind goes through the palms.
    sea = level(band(loop(lake[4 * RATE:62 * RATE]), low=90, high=1500), -55)
    wind = level(band(loop(pines[62 * RATE:122 * RATE]), low=120, high=6000), -54)
    keep("pool", waves + sea + wind)
    lakeside(folder)


main()
