# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic | FANER
"""用带限波表、多个独立弓弦声部和多音栓合成延音。"""

import numpy as np
from settings import SR
from acoustic import pitch, tau, time, noise, normalize


def table(phase, amplitudes, ph):
    size = 4096
    z = np.zeros(size // 2 + 1, dtype="complex128")
    z[1 : len(amplitudes) + 1] = amplitudes * np.exp(1j * ph)
    wave = np.fft.irfft(z, n=size)
    wave = (wave / np.std(wave)).astype("f")
    u = phase * size
    k = np.floor(u).astype("i")
    f = (u - k).astype("f")
    i = k & (size - 1)
    return wave[i] + f * (wave[(i + 1) & (size - 1)] - wave[i])


def bowed(kind, t, f, v, rng):
    ensemble = kind in ("strings", "veil", "legstrings", "spiccato")
    cello = kind in ("cello", "contrabass")
    voices = [-8, -3.5, 0, 4, 8.5] if ensemble else [0]
    x = np.zeros_like(t)
    h = np.arange(1, min(110, int(14300 / f) + 1))
    body = (
        [
            (185, 82, 1.0),
            (420, 178, 1.14),
            (865, 360, 0.86),
            (1750, 470, 0.67),
            (2690, 490, 0.53),
        ]
        if cello
        else [
            (295, 92, 0.85),
            (485, 128, 0.99),
            (930, 286, 1.06),
            (2450, 610, 1.05),
            (3050, 338, 0.51),
            (4050, 550, 0.26),
        ]
    )
    for j, cents in enumerate(voices):
        det = 2 ** (cents / 1200)
        a = f * det * h
        amp = 0.34 + sum(
            w * np.exp(-(((a - fr) / width) ** 2)) for fr, width, w in body
        )
        amp *= h ** (-1.04 + 0.29 * v) * np.exp(-((a / (3900 + v * 4900)) ** 1.6))
        amp *= rng.uniform(0.87, 1.17, len(h))
        amp[0] *= 1.39
        if kind == "viola":
            amp *= 0.66 + 1.16 * np.exp(-(((a - 650) / 560) ** 2))
        if kind == "contrabass":
            amp *= 0.56 + 1.53 * np.exp(-a / 760)
        if kind == "veil":
            amp *= np.exp(-a / 3100)
        if kind == "legstrings":
            amp *= 0.58 + 0.76 * np.exp(-(((a - 1060) / 900) ** 2))
        if kind == "spiccato":
            amp *= 1 - 0.43 * np.exp(-a / 1200)
        if ensemble:
            amp *= np.exp(-a / 9800)
        off = rng.uniform(0, tau)
        rate = rng.uniform(4.72, 5.93)
        vibrato = (1 - np.exp(-t / 0.235)) * np.sin(
            tau * t * rate + 0.35 * np.sin(t * 3.7) + off
        )
        modulation = f * (
            (0.000211 if ensemble else 0.000305) * vibrato
            + 0.00016 * np.sin(5.87 * t + off)
            + 0.00029 * np.exp(-t / 0.035)
        )
        ph = f * det * t + modulation + 0.16 * j
        wave = table(ph, amp, 0.2 * np.sin(h) + rng.normal(0, 0.51, len(h)))
        x += (
            wave
            * (1 + 0.062 * np.sin(t * rate * tau + off))
            * np.minimum(1, t / (0.021 + 0.009 * j))
        )
    x /= np.sqrt(len(voices))
    x += noise(t, rng, 1450, 8800) * (
        0.046 + (0.08 if kind == "legstrings" else 0.32) * np.exp(-t * 26)
    )
    x *= 1 - np.exp(-t / (0.023 if ensemble else 0.012))
    return x


def synth(kind, t, f, v, rng):
    h = np.arange(1, min(155, int(13200 / f) + 1))
    a = h * f
    p = t * f
    if kind == "flute":
        w = p + 0.00038 * f * np.exp(-t * 32) + 0.008 * np.sin(11.73 * t)
        x = (
            np.sin(tau * w)
            + (0.145 + 0.285 * v) * np.sin(2 * tau * w + 0.38)
            + (0.165 + 0.062 * v) * np.sin(3 * tau * w + 0.7)
            + 0.058 * np.sin(4 * tau * w)
        )
        x += noise(t, rng, 1800, 6800) * (0.052 + 0.25 * np.exp(-t * 27))
        x *= (1 - np.exp(-t / 0.014)) * (
            1 + 0.025 * np.sin(28 * t) + 0.012 * np.sin(12 * t)
        )
    elif kind in ("drawbar", "pipes"):
        if kind == "drawbar":
            stops = [
                (0.5, 0.29),
                (1.5, 0.18),
                (1, 1),
                (2, 0.59),
                (3, 0.31),
                (4, 0.12),
                (5, 0.073),
                (6, 0.053),
                (8, 0.036),
            ]
            x = 0.32 * np.sin(3 * tau * p) * np.exp(-t * 11) + 0.08 * noise(
                t, rng, 1300, 6400
            ) * np.exp(-t * 190)
        else:
            stops = [
                (0.5, 0.39),
                (1, 1),
                (2, 0.69),
                (3, 0.38),
                (4, 0.345),
                (6, 0.165),
                (8, 0.12),
                (12, 0.07),
            ]
            x = noise(t, rng, 350, 4800) * (0.022 + 0.13 * np.exp(-t * 28))
        for j, (r, w) in enumerate(stops):
            if r * f > 13900:
                continue
            det = rng.uniform(-0.0022, 0.0022) if j > 1 and kind == "pipes" else 0
            x += (
                w
                * np.sin(tau * p * r * (1 + det) + rng.uniform(-1.1, 1.1))
                * (1 - np.exp(-t / (0.002 if kind == "drawbar" else 0.023 + j * 0.003)))
            )
        if kind == "drawbar":
            x = np.tanh(x * 0.94) * (1 + 0.074 * np.sin(t * 37.3))
    elif kind == "pulse":
        x = np.sin(tau * p + 0.34 * np.exp(-t * 18))
        x += 0.41 * np.sin(tau * 2 * p) + 0.24 * np.sin(tau * 3 * p)
        x += table(p, h ** (-0.85) * np.exp(-a / 2400), 0.13 * h) * (
            0.08 + (0.41 + v * 0.24) * np.exp(-t * 12.5)
        )
        x = np.tanh(x * 1.18) * (1 - np.exp(-t * 262))
    elif kind == "square":
        x = table(
            p,
            (0.10 + 0.90 * (h % 2))
            * h ** (-1.14 + 0.22 * v)
            * np.exp(-a / (2500 + v * 2500)),
            h * 0.21,
        )
        x *= 0.82 + 0.18 * np.exp(-t * 8.9)
    elif kind == "lead":
        w = p + 0.0004 * f * np.exp(-t * 38)
        x = table(w, h ** (-0.93 + 0.22 * v) * np.exp(-a / (2650 + v * 2200)), 0.04 * h)
        x += 0.42 * np.sin(w * tau) + 0.25 * np.sin(2 * w * tau)
        x = np.tanh(0.82 * x)
    else:
        x = table(p, h ** (-1.29) * np.exp(-a / 2780), rng.uniform(0, tau, len(h)))
        x += table(
            p * 1.0028, h ** (-1.1) * np.exp(-a / 2200), rng.uniform(0, tau, len(h))
        ) * (0.52 + 0.21 * np.sin(t * 4.2))
        x += 0.22 * np.sin(p * tau * 2.998 + 0.8 * np.sin(2.3 * t)) + 0.15 * np.sin(
            p * tau * 4.01
        )
    return x
