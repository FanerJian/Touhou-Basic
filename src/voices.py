# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""管乐、合唱和持续音。先调整弦乐声部的局部能量，再整形弓头和循环。"""

from acoustic import pitch, noise, tau, normalize
from settings import SR, TRUMPETS, STRINGS
from sustain import table, bowed, synth
from scipy.ndimage import uniform_filter1d
import numpy as np


def brass(kind, t, f, v, rng):
    style = kind
    kind = {
        "vintage": "classic",
        "mellow": "soft",
        "sunburst": "power",
        "bloom": "legato",
    }.get(kind, kind)
    # 气流建立时间、唇振滑入、号口共振、光泽和高频衰减。
    rise, bend, form, color, roll = {
        "classic": (0.012, 0.021, 2170, 1.0, 6800),
        "power": (0.007, 0.032, 2660, 1.28, 8200),
        "section": (0.015, 0.016, 1980, 0.95, 5900),
        "soft": (0.027, 0.012, 1420, 0.64, 3500),
        "legato": (0.009, 0.004, 1880, 0.87, 4900),
        "short": (0.005, 0.024, 2350, 1.12, 6900),
        "lowbrass": (0.021, 0.018, 865, 0.93, 3400),
    }[kind]
    rise *= rng.uniform(0.925, 1.076)
    n = np.arange(1, min(114, int(15400 / f) + 1))
    y = np.zeros_like(t)
    players = [-6.2, 0, 5.8] if kind == "section" else [0]
    for j, cen in enumerate(players):
        u = np.maximum(t - 0.006 * j, 0)
        freq = f * 2 ** (cen / 1200)
        dur = rise * rng.uniform(0.82, 1.2) * (1.15 - 0.28 * v)
        settle = dur * 1.5 + 0.008
        cycle = freq * (
            u
            + bend * settle * np.exp(-u / settle)
            + 0.000055 * np.sin(24.4 * u + rng.uniform(-1, 1))
        )
        # 唇振深度随力度、音区及演奏时间变化，起音后渐入。
        rate = rng.uniform(4.69, 5.48)
        vibrato = np.clip((u - 0.14) / (0.45 + 0.2 * (1 - v)), 0, 1)
        depth = (0.000137 + 0.000153 * v) * (
            0.57 if kind == "section" else 1.18 if kind == "soft" else 0.86
        )
        cycle += freq * (
            vibrato * depth * np.sin(tau * rate * u + 0.34 * np.sin(7.8 * u))
            + 0.000061 * np.sin(4.86 * u + j)
        )
        hz = n * freq
        brassiness = color * (0.63 + 0.55 * v)
        lip = (
            0.42
            + 0.56 * np.exp(-(((hz - 680) / 650) ** 2))
            + brassiness * np.exp(-(((hz - form) / (0.57 * form)) ** 2))
        )
        edge = roll * (0.51 + 0.58 * v) * np.clip((1150 / f) ** 0.23, 0.68, 1.09)
        amps = (
            lip
            * n ** (-1.28 + 0.62 * brassiness)
            * np.exp(-((hz / edge) ** 1.7))
            * rng.uniform(0.92, 1.08, len(n))
        )
        amps[0] *= 1 + 0.24 / (1 + np.exp((740 - f) / 107))
        if kind == "classic":
            # 独奏小号保留偏亮的号口共振；高音区逐渐收窄。
            lip = (
                1
                + 0.57 * np.exp(-(((hz - 1170) / 690) ** 2))
                + 1.04 * np.exp(-(((hz - 2460) / 970) ** 2))
            )
            amps = (
                lip
                * n ** (-0.92 + 0.53 * v)
                * np.exp(-((hz / (2820 + 3650 * v + 0.27 * f)) ** 1.65))
            )
            amps *= np.exp(
                -np.maximum(0, f - 670) * np.maximum(0, hz - 2650) / 24000000
            )
            amps *= rng.uniform(0.956, 1.046, len(n))
            cycle += freq * (0.00097 + 0.00022 * v) * np.exp(-u / 0.016)
        phase = 0.17 * n + 0.043 * n**1.35 + rng.normal(0, 0.085, len(n)) + 0.63 * j * n
        if kind == "classic":
            phase = 0.19 * n + 0.19 * np.sin(n * 1.71) - np.pi * 0.5
        if style == "vintage":
            amps *= 0.62 + 1.38 * np.exp(-(((hz - 1640) / 1070) ** 2))
        if style == "sunburst":
            amps *= 0.76 + 1.07 * np.exp(-(((hz - 3070) / 1070) ** 2))
        if style == "mellow":
            amps *= np.exp(-hz / 2260) * (
                0.65 + 0.62 * np.exp(-(((hz - 853) / 570) ** 2))
            )
        amps *= 1 + 0.37 * min(1, f / 930) ** 2 * np.exp(-(((hz - 2580) / 1080) ** 2))
        amps *= np.exp(-np.maximum(0, hz - 6280) / 6100)
        full = table(cycle, amps, phase)
        roundtone = table(cycle, amps * np.exp(-(n - 1) * 0.85), phase)
        bright = (1 - np.exp(-u / (dur * 1.7))) * (
            0.88 + 0.12 * np.exp(-u * 7) + 0.033 * np.sin(24 * u + j)
        )
        if kind in ("classic", "power", "short"):
            bright += 0.28 * np.exp(-(((u - 0.042) / 0.026) ** 2))
        bright += (0.052 + 0.037 * v) * np.sin(6.73 * u + 1.7 * j) * vibrato
        if style == "bloom":
            bright *= 0.45 + 0.54 * np.clip(u / 1.15, 0, 1)
        y += (roundtone * (1 - bright) + full * bright) * (1 - np.exp(-u / dur))
    y /= np.sqrt(len(players))
    air = 0.073 if kind == "legato" else 0.32 if kind == "power" else 0.206
    y += (
        (air * np.exp(-t * 76) + 0.017 + 0.013 * v)
        * noise(t, rng, 1300, 7000)
        * (1 - np.exp(-t * 1020))
    )
    return y


def extra(kind, t, f, v, rng):
    h = np.arange(1, min(102, int(13500 / f) + 1))
    a = h * f
    p = t * f
    if kind.startswith("choir"):
        form = (
            [(784, 225, 1), (1230, 240, 0.72), (2630, 290, 0.32), (3520, 270, 0.12)]
            if kind == "choirah"
            else [(329, 128, 1), (775, 130, 0.52), (2220, 211, 0.17)]
        )
        y = np.zeros_like(t)
        for i in range(4):
            amp = 0.043 + sum(
                w * np.exp(-(((a - hz * rng.uniform(0.95, 1.05)) / width) ** 2))
                for hz, width, w in form
            )
            phi = p * (1 + 0.0034 * (i - 1.5)) + f * 0.00025 * np.sin(
                (28 + i * 2) * t + i
            )
            y += table(phi, amp * h**-0.97, rng.uniform(-1, 1, len(h)) + 1.51 * i * h)
        return (y * 0.5 + noise(t, rng, 550, 4200) * 0.045) * (1 - np.exp(-t / 0.068))
    if kind == "shaku":
        ph = (
            p
            + 0.00185 * f * np.exp(-t * 18)
            + 0.00046 * f * np.sin(28 * t) * (1 - np.exp(-t * 4))
        )
        y = table(ph, np.exp(-h * 0.48) * (0.56 + 0.52 * (h % 2)), h * 0.412)
        return (
            y * (1 - np.exp(-t * 20))
            + (0.23 + 0.17 * v + 0.79 * np.exp(-t * 22)) * noise(t, rng, 870, 6150)
        ) * (1 - np.exp(-t * 130))
    if kind == "drive":
        # 先生成非线性失真波形，再在频域施加箱体频响和带限。
        z = tau * np.arange(2048) / 2048
        wave = np.tanh(
            (2.8 + 3.5 * v)
            * (
                np.sin(z)
                + 0.44 * np.sin(2 * z + 0.36)
                + 0.31 * np.sin(3 * z)
                + 0.14 * np.sin(5 * z)
            )
        )
        sp = np.fft.rfft(wave)[1 : len(h) + 1]
        amp = (
            np.abs(sp)
            * (0.8 + 0.73 * np.exp(-(((a - 1930) / 1200) ** 2)))
            * np.exp(-((a / 4800) ** 3))
        )
        return table(p + 0.00066 * f * np.exp(-t * 28), amp, np.angle(sp)) * (
            0.67 + 0.33 * np.exp(-t * 7)
        ) + 0.47 * noise(t, rng, 800, 4900) * np.exp(-t * 58)
    w = p + 0.00051 * f * np.exp(-t * 34) + 0.009 * np.sin(32 * t)
    lead = table(
        w,
        h ** (-0.84 + 0.25 * v)
        * (0.47 + 0.6 * (h % 2))
        * np.exp(-a / (3200 + v * 1410)),
        h * 0.29,
    )
    return (
        0.65 * lead
        + 0.36 * np.sin(tau * w * 1.002)
        + 0.21 * np.sin(tau * w * 2.001)
        + 0.13 * np.sin(tau * w * 3.996) * np.exp(-t * 6)
    )


def steady(y):
    power = uniform_filter1d(y * y, int(0.132 * SR), mode="reflect")
    gain = np.clip((0.03 + power) ** (-0.46), 0.46, 2.05)
    return y * uniform_filter1d(gain, int(0.058 * SR), mode="nearest")


def sustain(kind, k, v, rng, rr):
    slow = kind in (
        "veil",
        "pad",
        "choirah",
        "choiroo",
        "legstrings",
        "strings",
        "section",
    )
    slow = slow or kind in ("cresstrings", "tremolo", "analog", "bloom")
    period = (
        3.07
        if slow
        else 2.69
        if kind in TRUMPETS or kind in STRINGS or kind in ("flute", "shaku")
        else 1.68
    ) + 0.067 * np.sin(k * 1.519)
    if kind == "tremolo":
        period = 3.0
    f = pitch(k)
    cycles = max(4, round(f * period / 2) * 2)
    length = round(SR * cycles / f)
    f = SR * cycles / length
    a = round(
        (2.34 if kind in ("cresstrings", "bloom") else 1.06 if slow else 0.89) * SR
    )
    b = a + length
    t = np.arange(b + 128, dtype="f") / SR
    if kind in STRINGS:
        x = bowed(
            "strings" if kind in ("cresstrings", "tremolo") else kind, t, f, v, rng
        )
        x *= 1 + 0.09 * (1 - 2 * (rr % 2)) * np.exp(-t * 15)
        if rr % 2:
            x += 0.048 * noise(t, rng, 2050, 7060) * np.exp(-t * 31)
    elif kind in TRUMPETS or kind == "lowbrass":
        x = brass(kind, t, f, v, rng)
    elif kind in ("choirah", "choiroo", "drive", "shaku", "eastern"):
        x = extra(kind, t, f, v, rng)
    else:
        if kind in ("oboe", "clarinet", "piccolo", "shinobue", "fm", "saw", "analog"):
            from colors import reed

            x = reed(kind, t, f, v, rng)
        else:
            x = synth(kind, t, f, v, rng)
    diffuse = kind in (
        "strings",
        "veil",
        "legstrings",
        "section",
        "choirah",
        "choiroo",
        "pad",
    )
    if diffuse or kind in ("tremolo", "cresstrings", "analog"):
        x = steady(x)
        x = steady(x)
        x *= 1 - np.exp(-t / 0.023)
    if kind == "tremolo":
        x *= 0.68 + 0.31 * np.sin(tau * 11 * t + 0.18 * np.sin(4 * t))
    if kind == "cresstrings":
        x *= 0.11 + 0.89 * np.clip(t / 1.67, 0, 1) ** 1.34
    if kind == "bloom":
        x *= (0.17 + 0.83 * np.clip(t / 1.04, 0, 1)) * (
            1 - 0.42 * np.clip((t - 1.11) / 0.71, 0, 1)
        )
    x[:65] *= np.linspace(0, 1, 65)
    m = round(SR * (0.426 if slow else 0.293))
    w = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, m))).astype("f")
    source = x[a - m : a]
    dest = x[b - m : b]
    corr = np.clip(
        np.dot(source, dest) / np.sqrt(np.dot(source, source) * np.dot(dest, dest)),
        0,
        1,
    )
    dest[:] = ((1 - w) * dest + w * source) / np.sqrt(1 - 2 * w * (1 - w) * (1 - corr))
    x[b:] = x[a : a + 128]
    return (
        normalize(
            x,
            {
                "pulse": 0.223,
                "pad": 0.164,
                "lead": 0.172,
                "eastern": 0.163,
                "drive": 0.169,
            }.get(kind, 0.182),
        ),
        a,
        b,
    )
