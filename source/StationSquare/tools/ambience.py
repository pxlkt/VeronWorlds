import numpy as np, subprocess
from scipy.signal import butter, sosfilt

rate = 48000
rng = np.random.default_rng(172)
N = rate * 48
t = np.arange(N) / rate


def noise(lo, hi):
    x = rng.normal(size=(N + rate, 2))
    a = sosfilt(butter(3, [lo, hi], btype="bandpass", fs=rate, output="sos"), x, axis=0)
    a[:rate] = (
        a[:rate] * np.linspace(0, 1, rate)[:, None]
        + a[N:] * np.linspace(1, 0, rate)[:, None]
    )
    return a[:N] / np.std(a)


def save(a, name):
    a *= 0.0048 / np.sqrt((a * a).mean())
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "f32le",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-i",
            "-",
            "-c:a",
            "libopus",
            "-b:a",
            "72k",
            "baked/" + name + ".ogg",
        ],
        input=np.concatenate([a, a[:rate]]).astype("f").tobytes(),
        check=True,
    )


for j, name in enumerate(["boulevard", "arcade"]):
    air = noise(88, 500) * 0.54 + noise(366, 2100) * 0.19 + noise(44, 137) * 0.62
    for k in range(5):
        a = (t - (5 + 9 * k + rng.uniform(-1, 1))) * rng.uniform(0.46, 1.3)
        pan = np.sin(np.arctan(a)) * (-1) ** k
        roll = (1 / (1 + a * a))[:, None] * np.stack(
            [1 - pan * 0.51, 1 + pan * 0.51], 1
        )
        air += roll * (noise(67, 227) * 0.76 + noise(990, 3800) * 0.22)
    # A railcar in the middle distance with pairs of axles over the track joints.
    a = t - (29 if j else 14)
    weight = np.exp(-((a / 4.7) ** 2))
    clack = np.exp(-(((a % 0.88) / 0.055) ** 2)) + 0.77 * np.exp(
        -((((a - 0.18) % 0.88) / 0.055) ** 2)
    )
    air += weight[:, None] * (
        noise(50, 129) * 1.2 + noise(330, 1540) * (0.3 + clack[:, None] * 0.69)
    )
    save(air, name)
