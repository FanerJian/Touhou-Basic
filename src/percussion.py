# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic | FANER
"""47 键打击乐，分为鼓皮、金属、木块及小打击乐。"""

import numpy as np
from acoustic import SR, noise, tau, time, normalize, finish


def kit(k, v, rng, rr=0, kind="kit"):
    from colors import skin

    center = (0.08, 0.61, 0.33, 0.82)[rr % 4]
    hit = 1 + 0.005 * (v - 0.5) + rng.uniform(-0.004, 0.004) + 0.008 * center
    duration = 1.0
    if k in (49, 51, 52, 55, 57, 59, 81):
        duration = 4.38
    if k in (35, 36, 41, 43, 45, 47, 48, 50, 46, 53, 54, 58, 72):
        duration = 1.24
    if k in (37, 39, 42, 44, 69, 70, 75, 80):
        duration = 0.5
    t = time(duration)

    def n(lo, hi, r):
        return noise(t, rng, lo, hi) * np.exp(-t * r)

    def res(f, r, fall=0, speed=52):
        return np.sin(
            tau
            * (
                f * hit * t
                + fall * (0.82 + 0.26 * v) * (1 - np.exp(-t * speed)) / speed
            )
        ) * np.exp(-t * r * (1.09 - 0.11 * v + 0.079 * center))

    def modes(f, ratios, rate):
        return sum(
            res(f * q, rate * (1 + 0.23 * j), f * 0.095) / (1 + j * 0.72)
            for j, q in enumerate(ratios)
        )

    level = 0.20
    if k in (35, 36):
        base = 49 if k == 35 else 56
        y = res(base, 8.8 if k == 35 else 11.4, 99 + v * 32, 36) + 0.25 * res(
            base * 2, 16, 143, 49
        )
        y += 0.42 * res(175, 94, 1750, 180) + (0.2 + 0.35 * v) * n(1500, 7300, 178)
        y = np.tanh(y * 1.67)
        level = 0.42
    elif k in (38, 40):
        y = (
            0.72 * res(182 if k == 38 else 228, 17, 82)
            + 0.38 * res(335, 21, 48)
            + 0.31 * res(574, 48, 119)
        )
        y += (0.55 + 0.37 * v) * n(1390, 10500, 17 if k == 38 else 13) + 0.34 * n(
            650, 2750, 21
        )
        y += 0.25 * res(2100, 126, 1970, 180)
        y += (0.06 + 0.23 * center) * res(788, 32, 96)
        y += (0.2 + 0.74 * v) * n(2950, 12700, 155)
        y += (0.15 + 0.25 * center) * np.roll(
            n(2090, 8360, 32), round(SR * (0.003 + 0.004 * center))
        )
        y = np.tanh((0.94 + 0.43 * v) * y)
        level = 0.242
    elif k == 39:
        y = sum(
            np.roll(n(930, 8300, 140), int(offset * SR))
            for offset in [0, 0.009, 0.018, 0.031]
        )
        y += n(850, 7600, 16) * 0.49
        level = 0.157
    elif k in (41, 43, 45, 47, 48, 50):
        f = [86, 105, 124, 151, 175, 210][[41, 43, 45, 47, 48, 50].index(k)]
        y = (
            res(f, 8.6, f * 0.46, 24)
            + 0.35 * res(f * 1.575, 15, f * 0.25)
            + 0.11 * res(f * 2.71, 29)
        )
        y += 0.54 * res(255, 77, 1450, 134) + (0.3 + 0.3 * v) * n(850, 8600, 78)
        level = 0.34
    elif k in (42, 44, 46, 49, 51, 52, 53, 55, 57, 59):
        rate = {
            42: 55,
            44: 36,
            46: 8.3,
            49: 2.13,
            51: 3.02,
            52: 2.8,
            53: 4.7,
            55: 3.92,
            57: 1.9,
            59: 2.85,
        }[k]
        rate *= 1.15 - 0.23 * v + 0.07 * center
        metal = np.zeros_like(t)
        for j in range(48):
            f = rng.uniform(2380, 14800)
            metal += np.sin(tau * f * t + rng.uniform(0, tau)) * np.exp(
                -t * rate * (0.85 + f * 0.000055)
            )
        hat = k in [42, 44, 46]
        y = (0.035 + 0.019 * center) * metal + n(
            6120 if hat else 3420, 12300 + 5500 * v, rate * 1.12
        )
        y += (0.18 + 0.26 * v) * n(3030, 13100, 192)
        if not hat:
            y += (
                (0.17 + 0.17 * center)
                * n(1430, 8500, rate * 0.87)
                * (1 - np.exp(-32 * t))
                * (1 + 0.09 * np.sin(36 * t))
            )
        y += 0.29 * n(3650 if hat else 2010, 9900, rate * 0.87) + 0.7 * n(
            7300, 14700, 99
        )
        if k in (51, 53, 59):
            y += (
                modes(860 if k == 53 else 1370, [1, 1.58, 2.48, 4.3], rate * 1.6) * 0.74
            )
        if k == 52:
            y += 0.5 * n(750, 3500, rate * 1.3)
        if not hat:
            y *= 0.38 + 0.62 * (1 - np.exp(-t * 68))
        level = 0.206 if hat else 0.18
    elif k in (37, 75, 76, 77):
        f = {37: 460, 75: 2270, 76: 1300, 77: 960}[k]
        y = modes(f, [1, 1.39, 2.94, 3.89], 60 if k == 37 else 41) + 0.68 * n(
            2300, 11500, 146
        )
    elif k in (54, 58, 69, 70):
        y = n(4020, 15200, 13 if k == 54 else 26)
        if k in (54, 58):
            for f in [2480, 5060, 6393, 10203]:
                y += 0.15 * res(f, 12.2)
        if k == 58:
            y += res(195, 11, 300, 13) * 0.39
        level = 0.16
    elif k in (56, 67, 68, 80, 81):
        f = {56: 540, 67: 835, 68: 634, 80: 1750, 81: 1680}[k]
        y = modes(f, [1, 1.48, 2.41, 3.51, 5.21], {56: 16, 80: 57, 81: 2.05}.get(k, 10))
        y += n(4100, 11500, 97) * 0.25
        level = 0.142
    elif 60 <= k <= 66:
        f = [436, 346, 292, 253, 195, 324, 255][k - 60]
        y = (
            modes(f, [1, 1.59, 2.13, 2.89], 38 if k == 62 else 14)
            + n(1650, 5800, 83) * 0.42
        )
    elif k in (71, 72):
        gate = (1 - np.exp(-55 * t)) * np.exp(
            -np.maximum(t - (0.093 if k == 71 else 0.43), 0) * 68
        )
        y = np.sin(2070 * hit * tau * t + 2.4 * np.sin(58 * t)) * gate
        level = 0.095
    elif k in (73, 74):
        gate = np.maximum(0, np.sin(tau * (47 * t - 13 * t * t))) ** 5
        y = gate * n(1870, 10030, 16 if k == 73 else 5)
    else:
        y = res(239, 13 if k == 78 else 6, 655, 7.2) + n(575, 2000, 21) * 0.23
    y = skin(kind, k, v, t, y, rng, rr)
    return finish(normalize(y, level * (0.91 + 0.09 * v)))
