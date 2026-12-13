# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""短奏、拨弦、琴槌、鼓膜及反向镲。"""

from settings import SR
from acoustic import time, tau, pitch, noise, finish, normalize
from sustain import bowed
from voices import brass
import numpy as np


def transient(kind, k, v, rng, rr):
    if kind in ("bells", "shamisen"):
        from colors import decay

        return decay(kind, k, v, rng)
    f = pitch(k)
    dur = {
        "short": 0.45,
        "spiccato": 0.57,
        "pizz": 1.37,
        "harpsi": 2.4,
        "koto": 3.03,
        "clean": 2.91,
        "fretless": 3.3,
        "reverse": 2.37,
        "hit": 1.07,
        "taiko": 2.5,
        "timpani": 3.36,
        "celesta": 3.0,
        "vibes": 4.26,
    }[kind]
    t = time(dur)
    x = np.zeros_like(t)
    level = 0.212
    if kind == "short":
        x = brass(kind, t, f, v, rng) * np.exp(
            -np.maximum(0, t - 0.083 - 0.031 * v) * 26
        )
    elif kind == "spiccato":
        x = bowed(kind, t, f, v, rng) * np.exp(
            -np.maximum(0, t - 0.039 - 0.014 * v) * 21
        )
        x *= 1 + 0.074 * (1 - 2 * (rr % 2)) * np.exp(-t * 11)
        x += noise(t, rng, 580, 4900) * np.exp(-t * 88) * 0.21
        level = 0.251
    elif kind in ("taiko", "timpani"):
        taiko = kind == "taiko"
        ratios = (
            [1, 1.59, 2.16, 2.69, 3.11, 4.83, 6.33]
            if taiko
            else [1, 1.506, 1.98, 2.47, 2.92, 3.45, 4.63]
        )
        for j, h in enumerate(ratios):
            p = t * f * h + f * (0.0051 if taiko else 0.0019) * (1 - np.exp(-t * 49))
            amp = (1 + j) ** (-1.19 + 0.28 * v) * rng.uniform(0.79, 1.15)
            x += (
                amp
                * np.sin(tau * p + rng.uniform(-0.5, 0.5))
                * np.exp(-t * ((4 if taiko else 2.18) + j * 1.03))
            )
        x += (
            noise(t, rng, 180, 7400 if taiko else 3900)
            * (0.51 + 0.51 * v)
            * np.exp(-t * 68)
        )
        x += (
            0.5
            * np.sin(tau * (183 * t + 0.73 * (1 - np.exp(-t * 106))))
            * np.exp(-t * 54)
        )
        if taiko:
            x += (
                0.38
                * np.sin(tau * f * 0.982 * t - 3 * np.exp(-t * 20))
                * np.exp(-t * 3.12)
            )
            x += 0.18 * noise(t, rng, 85, 870) * np.exp(-t * 16)
            x += 0.091 * np.roll(x, int(SR * 0.048))
        level = 0.315
    elif kind in ("vibes", "celesta"):
        cel = kind == "celesta"
        for j, h in enumerate(
            [1, 2.01, 3.07, 5.32, 7.44, 9.13] if cel else [1, 3.989, 9.98, 16.15]
        ):
            if f * h > 14900:
                continue
            gain = 1 if not j else (0.33 + 0.39 * v) / j**1.61
            x += (
                gain
                * np.sin(tau * t * f * h + 0.3 * j)
                * np.exp(-t * ((2.1 if cel else 0.84) + j * 2.6))
            )
        if cel:
            x += 0.24 * np.sin(tau * t * f * 1.0035) * np.exp(-t * 3.3)
        else:
            x *= 0.84 + 0.16 * np.sin(tau * t * 5.27)
        x += noise(t, rng, 1050, 6200) * np.exp(-t * 216) * 0.25
        level = 0.164
    elif kind == "hit":
        x = (
            brass("section", t, f, v, rng)
            + 0.77 * bowed("strings", t, f * 1.5, v, rng)
            + 0.88 * brass("lowbrass", t, f * 0.5, v, rng)
        )
        x *= np.exp(-np.maximum(t - 0.117, 0) * 10)
        x += 1.31 * noise(t, rng, 220, 13500) * np.exp(-t * 7.6) + 1.79 * np.sin(
            tau * f * t * 0.25 + 3.2 * np.exp(-t * 26)
        ) * np.exp(-t * 10)
        level = 0.267
    elif kind == "reverse":
        for j in range(48):
            hz = rng.uniform(2180, 15900)
            x += np.sin(tau * hz * t + rng.uniform(-3, 3)) * 0.09
        x += noise(t, rng, 1530 + f * 0.5, 15400)
        x *= np.exp(-np.maximum(0, dur - 0.113 - t) * 2.04)
        level = 0.169
    else:
        point, decay, damp, level = {
            "pizz": (0.24, 6.7, 0.61, 0.259),
            "clean": (0.146, 1.59, 0.31, 0.206),
            "harpsi": (0.089, 1.91, 0.075, 0.182),
            "koto": (0.118, 1.63, 0.18, 0.217),
            "fretless": (0.308, 1.37, 0.185, 0.245),
        }[kind]
        point += rng.uniform(-0.012, 0.012)
        ramp = f * (t + (0.0031 if kind == "fretless" else -0.00047) * np.exp(-t * 26))
        if kind == "fretless":
            ramp += f * 0.00039 * np.sin(t * 30) * (1 - np.exp(-t * 2))
        if kind == "koto":
            ramp += f * 0.00056 * np.sin(t * 28) * (1 - np.exp(-t * 9))
        for j in range(1, min(62, int(14900 / f) + 1)):
            amp = (
                np.sin(np.pi * point * j)
                / np.sin(np.pi * point)
                * j ** (-1.48 + 0.37 * v)
            )
            if kind == "clean":
                amp *= 0.68 + 0.27 * np.cos(tau * j * 0.189)
            if kind == "fretless":
                amp *= np.exp(-j * f / 1340)
            h = j * np.sqrt(
                1 + (0.000118 if kind == "koto" else 0.000011) * (j * j - 1)
            )
            if h * f > 16400:
                break
            x += (
                amp
                * np.sin(tau * h * ramp + 0.07 * h)
                * np.exp(-(decay + damp * j + f * j * 0.00028) * t)
            )
            if kind in ("harpsi", "pizz"):
                x += (
                    0.44
                    * amp
                    * np.sin(tau * h * ramp * 1.0034)
                    * np.exp(-(decay + damp * j + f * j * 0.00036) * t)
                )
        if kind == "pizz":
            x += 0.27 * np.sin(tau * f * 0.994 * t) * np.exp(-t * 7)
        if kind == "koto":
            for freq in (183, 318, 435, 840, 1600):
                x += 0.19 * np.sin(tau * freq * t) * np.exp(-t * 38)
        if kind == "fretless":
            x = np.tanh(x * 1.23)
        x += noise(t, rng, 810, 7700) * np.exp(-t * 138) * (0.11 + 0.32 * v)
    x *= 1 - np.exp(-t * 1020)
    return finish(normalize(x, level * (0.952 + 0.071 * v)))
