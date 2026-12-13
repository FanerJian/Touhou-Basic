# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic | FANER
"""瞬态、琴弦振动与非整数比泛音。所有音色在本地合成。"""

from settings import SR
from scipy.signal import butter, sosfilt
import numpy as np

tau = 2 * np.pi


def pitch(k):
    return 440.0 * 2 ** ((k - 69) / 12)


def time(sec):
    return np.arange(round(sec * SR), dtype="f") / SR


def noise(t, rng, lo, hi):
    x = rng.standard_normal(t.shape, dtype="f")
    return sosfilt(
        butter(2, (lo, hi), fs=SR, btype="bandpass", output="sos"), x
    ).astype("f")


def normalize(x, level=0.18, ceil=0.94):
    n = SR // 25
    u = x[: len(x) // n * n].reshape(-1, n)
    ref = np.sqrt(np.max(np.mean(u * u, axis=1)))
    return x * min(ceil / max(1e-8, np.max(np.abs(x))), level / max(1e-8, ref))


def finish(x):
    n = min(len(x) // 5, round(SR * 0.107))
    x[-n:] *= np.cos(np.linspace(0, np.pi * 0.5, n)) ** 2
    x[:20] *= np.linspace(0, 1, 20)
    return x


def tine(kind, key, v, rng):
    f = pitch(key)
    if kind == "ep":
        t = time(3.5)
        p = tau * t * f
        x = np.sin(p + (0.38 + 1.02 * v) * np.sin(2 * p) * np.exp(-t * 4)) * np.exp(
            -t * 1.53
        )
        x += 0.25 * np.sin(2 * p + 0.3) * np.exp(-t * 3) + (0.12 + 0.18 * v) * np.sin(
            6.988 * p
        ) * np.exp(-t * 8)
        x *= 0.95 + 0.05 * np.sin(tau * t * 4.7)
    else:
        modes = {
            "glock": [
                (1, 1, 1.27),
                (2.004, 0.18, 0.9),
                (2.73, 0.42, 0.41),
                (5.28, 0.29, 0.22),
                (8.86, 0.24, 0.056),
                (13.3, 0.08, 0.04),
            ],
            "box": [
                (1, 1, 0.55),
                (2, 0.111, 0.29),
                (3.003, 0.057, 0.09),
                (6.25, 0.285, 0.126),
                (9.94, 0.112, 0.064),
                (12.32, 0.061, 0.037),
            ],
            "drops": [
                (1, 0.95, 0.31),
                (1.999, 0.54, 0.21),
                (3, 0.47, 0.17),
                (4.007, 0.23, 0.115),
                (6, 0.14, 0.09),
                (7.07, 0.13, 0.085),
            ],
        }[kind]
        t = time({"glock": 3.96, "box": 2.4, "drops": 1.35}[kind])
        x = np.zeros_like(t)
        for m, weight, life in modes:
            if f * m > 15100:
                continue
            w = tau * m * f
            amt = weight * (1 if m == 1 else 0.52 + v * 0.66)
            x += amt * np.exp(-t / life) * np.sin(w * t + 0.3 * np.exp(-t * 80))
            if m < 3:
                x += amt * 0.18 * np.exp(-1.55 * t / life) * np.sin(w * 1.0017 * t)
        if kind == "box":
            x += 0.18 * np.sin(tau * 1370 * t) * np.exp(-t * 89) + 0.14 * np.sin(
                tau * 572 * t
            ) * np.exp(-t * 154)
    x += noise(t, rng, 1500, 10900) * np.exp(-t * 202) * 0.115
    x *= 1 - np.exp(-t * (480 if kind == "ep" else 1600))
    return finish(
        normalize(x, {"glock": 0.122, "box": 0.163, "ep": 0.205, "drops": 0.17}[kind])
    )


def pluck(kind, key, v, rng):
    f = pitch(key)
    bass = kind == "bass"
    harp = kind == "harp"
    pluck_point = (0.21 - 0.04 * v if bass else 0.17 if harp else 0.132) + rng.uniform(
        -0.008, 0.008
    )
    secs = 2.92 if bass else 2.93 if harp else 2.33
    t = time(secs)
    x = np.zeros_like(t)
    trans = 0.00038 if bass else 0.000077
    tt = t - trans * np.exp(-t / 0.033)
    for h in range(1, 42):
        fr = h * f * np.sqrt(1 + (0.000036 if bass else 0.000022) * (h * h - 1))
        if fr > 14500:
            break
        a = (
            np.sin(np.pi * h * pluck_point)
            / np.sin(np.pi * pluck_point)
            * h ** (-1.53 + 0.35 * v)
        )
        if not harp and not bass:
            a *= 0.82 + 0.44 * np.cos(tau * fr * 0.0008)
        a *= np.exp(-fr / ((1300 if bass else 3800) + v * 3200))
        damping = (1.42 if bass else 1.74 if harp else 2.32) + fr * 0.00069 + h * 0.172
        x += a * np.exp(-t * damping) * np.sin(tau * fr * tt + 0.12 * h)
    if kind == "guitar":
        for fr in [119, 217, 417, 605]:
            x += 0.063 * np.sin(tau * fr * t) * np.exp(-t * 24)
    if bass:
        x += (0.037 + 0.20 * v * v) * noise(t, rng, 840, 3900) * np.exp(-t * 79)
        x += (
            0.087 * np.sin(tau * (209 * t + 0.096 * np.exp(-t * 111))) * np.exp(-t * 39)
        )
        x = np.tanh(x * (1.17 + 0.45 * v))
    if harp:
        x += 0.15 * np.sin(tau * f * 1.003 * t) * np.exp(-t * 2)
    x += noise(t, rng, 410, 6200) * np.exp(-t * 126) * (0.029 + 0.126 * v)
    x *= 1 - np.exp(-t * 1380)
    return finish(normalize(x, 0.26 if bass else 0.193 if harp else 0.224))
