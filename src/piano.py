# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""双琴体模型，按弦长、触弦位置和琴槌硬度设置非谐性及衰减。"""

from acoustic import *
from scipy.signal import lfilter, iirpeak


def piano(kind, key, v, rng):
    bright = kind in ("bright", "oldkeys")
    f = pitch(key)
    duration = np.interp(
        key,
        [21, 36, 48, 60, 72, 84, 96, 108],
        [11.7, 10.3, 8.4, 6.72, 5.48, 3.72, 2.6, 1.95],
    )
    t = time(duration if kind in ("grand", "bright") else duration * 0.72)
    x = np.zeros_like(t)
    hpos = (0.112 if bright else 0.121) + rng.uniform(-0.003, 0.003)
    hard = {
        "grand": 0.125 + 0.62 * v,
        "bright": 0.39 + 0.54 * v,
        "oldkeys": 0.59 + 0.41 * v,
        "felt": 0.065 + 0.335 * v,
    }[kind]
    hpos += dict(grand=0.012, bright=-0.01, oldkeys=-0.022, felt=0.03)[kind]
    stiff = (
        0.000087 + 0.00024 * 2 ** ((key - 66) / 10.8) + 0.000176 * 2 ** ((37 - key) / 9)
    ) * (1.28 if bright else 0.92)
    life = duration * (0.218 if bright else 0.256)
    upper = 1 / (1 + np.exp((65 - key) / 5))
    shade = np.exp(-t / 0.066) * (0.000033 + v * 0.000031)
    detune = (0.84 + 0.32 * bright) * 2 ** ((65 - key) / 27)
    for h in range(1, 53):
        fr = f * h * np.sqrt((1 + stiff * h * h) / (1 + stiff))
        if fr > min(14900, 4800 + f * 4.6):
            break
        bridge = (
            0.86
            + 0.54 * np.exp(-(((fr - 490) / 320) ** 2))
            + 0.28 * np.exp(-(((fr - 2440) / 620) ** 2))
        )
        w = np.sin(np.pi * h * hpos) / np.sin(np.pi * hpos)
        amt = (
            bridge
            * w
            * h ** (-1.27 + 0.55 * hard)
            * np.exp(-fr / (740 + 3650 * hard + 0.35 * f))
        )
        amt *= (
            1.14 + 0.77 * upper
            if h == 1
            else rng.uniform(0.82, 1.12) * (0.69 if h % 3 == 0 else 1.0)
        )
        if h >= 7:
            amt *= 1.52 if bright else 1.05
        if abs(amt) < 0.005:
            continue
        rate = (1 + 0.043 * h**1.39 + 0.00025 * fr) / life
        n = len(t) if h == 1 else min(len(t), int(SR * (0.08 + 4.8 / rate)))
        u = t[:n]
        ph = tau * fr * (u - shade[:n]) + rng.uniform(-0.72, 0.72) + 0.17 * h
        osc = np.sin(ph)
        if key > 29:
            dif = tau * (fr * detune / 1740 + 0.063 * h) * u
            osc += (0.68 if bright else 0.56) * np.sin(ph + dif + 0.24)
            if key > 40:
                osc += 0.43 * np.sin(ph - 1.26 * dif - 0.53)
        portion = 0.22 + 0.27 * upper + 0.07 * hard
        amp = portion * np.exp(-u * (rate * 3.23 + 0.88)) + (1 - portion) * np.exp(
            -u * rate
        )
        amp *= 1 - np.exp(-u * (128 + 42 * h + 210 * hard))
        if h > 1:
            amp *= 1 + (0.47 + 0.78 * hard) * min(h / 7, 1) * np.exp(
                -u * (12 + 0.9 * h)
            )
        # 弦的横向及纵向能量以不同速度衰减。
        osc += 0.27 * np.sin(ph * 0.99932 + 0.95) * np.exp(-u * 2.6)
        amp[-220:] *= np.linspace(1, 0, 220)
        x[:n] += amt * amp * osc
    a = t[: int(SR * 0.24)]
    # 不同材质的击弦噪声，经琴体低频模态传导。
    x[: len(a)] += (
        noise(a, rng, 490, 2550 + 7180 * hard) * (0.46 + 1.37 * hard) * np.exp(-a * 115)
    )
    x[: len(a)] += noise(a, rng, 92, 580) * 2.6 * np.exp(-a * 85)
    for fr in (91, 116, 183, 252, 339, 439, 565, 763, 1013, 1483, 2060, 2711):
        x[: len(a)] += (
            (0.176 + 0.064 * upper)
            * np.sin(tau * fr * a + rng.uniform(0, tau))
            * np.exp(-a * (28 + fr / 55))
        )
    # 早期反射和临近非制音弦的共鸣。
    s = t[:SR]
    for m in (0, 4, 7, 12, 16, 19, 24):
        freq = pitch(max(76, key) + m)
        x[: len(s)] += (
            (0.066 + 0.013 * bright)
            * np.sin(tau * freq * s + rng.uniform(0, tau))
            * (1 - np.exp(-s * 90))
            * np.exp(-s * (6 + freq / 900))
        )
    body = np.zeros_like(x)
    for hz, weight in (
        (127, 0.26),
        (197, 0.21),
        (376, 0.18),
        (801, 0.16),
        (1345, 0.13),
        (2557, 0.099),
    ):
        b, a = iirpeak(hz * (1.12 if bright else 0.97), 9 + hz / 64, fs=SR)
        body += weight * lfilter(b, a, x)
    x += body * (0.79 if bright else 1.6)
    # 低音区的音板、弦枕与邻接弦，避免高音过重。
    u = t[: int(2.4 * SR)]
    for j in (1, 2, 3, 5):
        partial = j * f
        w = (0.134 if bright else 0.205) * np.clip(1.44 - key / 91, 0.18, 1) / j
        x[: len(u)] += (
            w
            * np.sin(tau * partial * 1.0029 * u + 0.19 * j)
            * np.exp(-u * (1.8 + j * 0.49))
            * (1 - np.exp(-32 * u))
        )
    if kind == "oldkeys":
        x = np.tanh(x * 0.57) + 0.14 * np.sin(tau * 2.001 * f * t) * np.exp(-2.1 * t)
    if kind == "felt":
        x += 0.43 * np.sin(tau * f * t + 0.23) * np.exp(-1.23 * t)
    fade = int(SR * min(duration * 0.12, 0.88))
    x[-fade:] *= np.linspace(1, 0, fade) ** 1.7
    for ms, level in [
        (5.6, 0.093),
        (11.9, 0.072),
        (18.6, -0.055),
        (27.2, 0.051),
        (36, -0.052),
        (52, 0.041),
    ]:
        lag = round(SR * 0.001 * ms)
        x[lag:] += level * x[:-lag]
    return finish(x)


def pedal(key, rng):
    t = time(2.75)
    f = pitch(key)
    x = np.zeros_like(t)
    for a in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0]:
        for j in [-1, 1]:
            if f * a > 14000:
                continue
            x += (
                np.sin(tau * a * f * (1 + 0.0014 * j) * t + rng.uniform(0, 6.28))
                * np.exp(-(1.95 + 0.27 * a) * t)
                / (1 + a * 0.42)
            )
    return finish(normalize(x * (1 - np.exp(-t * 22)), 0.13))


def damper(key, rng):
    t = time(0.36)
    f = pitch(key)
    x = noise(t, rng, 270, 2150) * np.exp(-t * 53)
    for r in (1, 1.994, 2.998):
        x += 0.53 * np.sin(tau * f * r * t + 0.04 * r) * np.exp(-t * (24 + 7 * r))
    x += (
        0.41 * np.sin(tau * (125 * t + 0.12 * (1 - np.exp(-t * 116)))) * np.exp(-t * 36)
    )
    return finish(normalize(x * (1 - np.exp(-t * 490)), 0.148))
