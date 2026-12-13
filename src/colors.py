# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""独立音色。使用带限泛音、物理衰减及每次击打的细节变化。"""

from acoustic import *
from sustain import table
from scipy.signal import sosfilt, butter

winds = {"oboe", "clarinet", "piccolo", "shinobue"}


def reed(kind, t, f, v, rng):
    h = np.arange(1, min(96, int(14980 / f) + 1))
    a = f * h
    if kind in winds:
        form, delay, depth, air = {
            "oboe": (1530, 0.016, 0.00021, 0.03),
            "clarinet": (1240, 0.021, 0.00016, 0.05),
            "piccolo": (2890, 0.009, 0.00014, 0.093),
            "shinobue": (1930, 0.019, 0.00039, 0.186),
        }[kind]
        phi = f * (
            t
            + 0.00063 * np.exp(-t / (delay * 1.6))
            + depth * np.sin((31.8 + 0.8 * np.sin(3 * t)) * t) * (1 - np.exp(-t * 4))
            + 0.000034 * np.sin(11 * t)
        )
        amp = (
            (0.31 + 1.6 * np.exp(-(((a - form) / 780) ** 2)))
            * h ** (-1.03 + 0.24 * v)
            * np.exp(-a / (2700 + 2800 * v))
        )
        if kind == "clarinet":
            amp *= 0.09 + 0.91 * (h % 2)
            amp[0] *= 1.6
        if kind == "oboe":
            amp *= 1 + 0.55 * np.exp(-(((a - 2780) / 490) ** 2))
        if kind in ("piccolo", "shinobue"):
            amp = np.exp(-h * (1.42 - 0.48 * v)) * (0.65 + 0.45 * (h % 2))
        x = table(phi, amp, 0.23 * h + rng.normal(0, 0.08, len(h)))
        x += air * (1 + 2.4 * np.exp(-t * 32)) * noise(t, rng, 1200, 9600)
        if kind == "shinobue":
            x += 0.15 * np.sin(tau * phi * 1.995) * np.exp(-t * 17)
        return x * (1 - np.exp(-t / delay)) * (1 + 0.022 * np.sin(22 * t))
    p = f * t
    if kind == "fm":
        mod = (0.42 + 1.65 * v) * np.exp(-t * 7.4) + 0.28
        return (
            np.sin(tau * p + mod * np.sin(2 * tau * p)) + 0.26 * np.sin(3 * tau * p)
        ) * (1 - np.exp(-t * 450))
    if kind == "saw":
        return table(
            p + 0.00028 * f * np.exp(-t * 28),
            h ** (-1.03) * np.exp(-a / (3940 + 3300 * v)),
            h * 0.25 - 1.57,
        ) + 0.26 * table(p * 1.003, h ** (-1.17), 0.37 * h - 1.57)
    return (
        sum(
            (1 + 0.092 * np.sin(t * (2.15 + j * 0.17) + j))
            * table(
                p * (1 + 0.00168 * j) + 0.014 * np.sin(t * (0.73 + 0.06 * j)),
                (1 + 0.28 * (h % 2)) * h ** (-1.37) * np.exp(-a / (1640 + 2020 * v)),
                rng.uniform(0, tau, len(h)),
            )
            for j in [-2, -1, 0, 1, 2]
        )
        * 0.45
    )


def decay(kind, k, v, rng):
    f = pitch(k)
    if kind == "bells":
        t = time(3.8)
        x = sum(
            np.sin(tau * f * r * t + 0.46 * j + 0.38 * np.exp(-t * 19))
            * w
            * np.exp(-t * q)
            for j, (r, w, q) in enumerate(
                [
                    (1, 1, 1.51),
                    (1.002, 0.21, 1.4),
                    (2, 0.29, 2.1),
                    (2.76, 0.41, 3.48),
                    (3.99, 0.4, 2.16),
                    (5.36, 0.34, 3.9),
                    (7.94, 0.27, 5.2),
                ]
            )
            if r * f < 15100
        )
        x += noise(t, rng, 2900, 10700) * np.exp(-t * 204) * 0.21
        return finish(normalize(x * (1 - np.exp(-t * 980)), 0.168))
    t = time(2.28)
    x = np.zeros_like(t)
    for j in range(1, min(50, int(14950 / f))):
        phi = j * f * (t - 0.00068 * np.exp(-t * 43)) * np.sqrt(1 + 0.000053 * j * j)
        x += (
            np.sin(tau * phi + 0.36 * j)
            * (j ** (-0.87 + 0.18 * v))
            * np.sin(np.pi * 0.137 * j)
            * np.exp(-t * (3.16 + j * 0.39))
        )
    # 拨子声、皮膜与触弦产生的杂振。
    x += 0.17 * np.tanh(7 * x) * np.exp(-t * 9) + 0.58 * noise(
        t, rng, 650, 8900
    ) * np.exp(-t * 99)
    for fr in (254, 458, 671, 1007):
        x += 0.17 * np.sin(tau * fr * t) * np.exp(-t * 29)
    return finish(normalize(x, 0.225))


def skin(kind, k, v, t, y, rng, rr):
    rock = kind == "rockkit"
    old = kind == "retrokit"

    def n(lo, hi, q):
        return noise(t, rng, lo, hi) * np.exp(-t * q)

    def osc(fr, q, s):
        return np.sin(tau * fr * t - s * np.exp(-t * 38)) * np.exp(-q * t)

    if k in (35, 36):
        sub = osc((43 if k == 35 else 52) + rock * 4, 7.8 + old * 5, 8.2)
        skin = osc(147 + rock * 20, 29, 12.8)
        hammer = n(1240, 7100, 160)
        y = (
            0.64 * y
            + 0.59 * sub
            + 0.16 * skin
            + (0.24 + 0.51 * v + 0.43 * rock) * hammer
        )
        if old:
            y = 0.43 * y + 0.89 * osc(63, 10, 23)
    if k in (38, 40):
        rim = (0.055 + 0.151 * (rr % 2) + 0.084 * v) * osc(895, 27, 2)
        wires = n(1700, 11500, 14 + rock * 2) * (1 - np.exp(-450 * t))
        y += rim + (0.47 + 0.23 * rock) * wires + 0.29 * osc(204 - 25 * rock, 13, 4)
        if rock:
            y += 0.3 * np.roll(n(530, 7900, 19), int(SR * 0.024))
        if old:
            y = 0.44 * y + 0.45 * osc(214, 19, 11) + 0.69 * n(750, 11900, 20)
    if k in (41, 43, 45, 47, 48, 50):
        hz = [81, 96, 118, 142, 173, 202][[41, 43, 45, 47, 48, 50].index(k)]
        y += 0.39 * osc(hz, 5.52 + 0.008 * hz, hz * 0.077) + 0.16 * osc(
            hz * 1.72, 13, 4.3
        )
    if k in (49, 51, 52, 55, 57, 59):
        y += 0.17 * n(2250, 12630, 1.52) * (
            1 + 0.14 * np.sin(t * 17) + 0.09 * np.cos(t * 39)
        ) + 0.087 * n(850, 8210, 2.06)
    if k in (42, 44, 46):
        y += 0.25 * n(5150, 14270, {42: 52, 44: 31, 46: 6.8}[k])
    if rock:
        y = np.tanh(y * (1.24 + 0.32 * v))
    if old:
        a = sosfilt(butter(3, 8900, fs=SR, output="sos"), y).astype("f")
        y = np.round(np.repeat(a[::2], 2)[: len(y)] * 256) / 256 * np.exp(-t * 2.28)
    return y
