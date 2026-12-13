# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""Plus 补充采样。包括按音程构建的换音声、共鸣、反射尾音及半开踩镲。"""

from settings import *
from synthesis import read_wave
from piano import pedal, damper
from acoustic import normalize, finish, time, pitch, tau, noise
from scipy.signal import fftconvolve
import numpy as np
import wave
from variants import rounds

SOLO = (
    "legato",
    "violin",
    "viola",
    "cello",
    "shaku",
    "flute",
    "oboe",
    "clarinet",
    "shinobue",
    "vintage",
    "sunburst",
    "mellow",
    "classic",
    "power",
    "soft",
)


def write(dest, rel, y):
    f = dest / rel
    f.parent.mkdir(exist_ok=True, parents=True)
    if y.dtype != np.int16:
        y = np.rint(np.clip(y, -0.999, 0.999) * 32765).astype("<i2")
    with wave.open(str(f), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(y.tobytes())


def motion(n, delta, glide):
    # 以目标音为准，滑音经过上个音高；普通连奏只触及音程的一部分。
    rng = np.random.default_rng([SEED, *n.encode(), delta + 12, glide])
    span = 0.028 + 0.0023 * abs(delta)
    if glide:
        span *= 2.24
    t = time(span + 0.083)
    u = np.minimum(t / span, 1)
    rem = 1 - u * u * (3 - 2 * u)
    extent = 1 if glide else 0.13 if n in STRINGS else 0.086
    freq = 440 * 2 ** (-delta * rem * extent / 12)
    ph = tau * np.cumsum(freq) / SR
    strength = 1 if n in TRUMPETS else 0.8 if n in STRINGS else 0.35
    y = np.sin(ph) + strength * (
        0.58 * np.sin(ph * 2 + 0.06)
        + 0.4 * np.sin(ph * 3 + 0.16)
        + 0.23 * np.sin(ph * 4)
    )
    y += 0.15 * noise(t, rng, 780, 6540) * np.exp(-t * 54)
    y *= (1 - np.exp(-t * 492)) * np.exp(-np.maximum(t - span * 0.47, 0) * 47)
    return finish(normalize(y, 0.16))


def additions(dest):
    keys = set(k for n in PIANOS for k in samples[n].roots)
    for k in sorted(keys):
        for ix, (name, fn) in enumerate([("pedal", pedal), ("damper", damper)]):
            write(
                dest,
                f"Samples/action/{name}-{k}.wav",
                fn(k, np.random.default_rng([SEED, k, ix])),
            )
    for n in SOLO:
        for delta in range(-12, 13):
            if not delta:
                continue
            for slide in (0, 1):
                write(
                    dest,
                    f"Samples/join/{n}-{delta}-{slide}.wav",
                    motion(n, delta, slide),
                )


def writebank(dest, n):
    s = samples[n]
    for j in range(4 if n in ORCH else rounds(n)):
        data, desc = read_wave(n, j)
        pos = 0
        for k, l, a, b, length in desc.tolist():
            y = data[pos : pos + length]
            pos += length
            write(dest, f"Samples/{n}/{k:03}-{l}-{j}.wav", y)
            if n in DRUMS and k == 46:
                t = np.arange(length, dtype="f") / SR
                for index, rate in [(1, 21), (2, 8.4)]:
                    write(
                        dest,
                        f"Samples/{n}/hat-{index}-{l}-{j}.wav",
                        (y / 32768) * np.exp(-rate * t),
                    )
            if j == 0 and l == len(s.cuts) // 2:
                # 模拟房间的反射尾音，滤除超低频，避免直接叠放干声。
                seed = np.random.default_rng([SEED, k, *n.encode()])
                t = time(1.19)
                ir = noise(t, seed, 150, 7800) * np.exp(-t * 5.67)
                ir[:939] = 0
                window = (
                    y[:5800]
                    if n in DRUMS
                    else y[4600:15800]
                    if n != "reverse"
                    else y[-7300:]
                )
                tail = fftconvolve(window.astype("f") * np.hanning(len(window)), ir)
                write(dest, f"Samples/room/{n}-{k}.wav", finish(normalize(tail, 0.139)))
        assert pos == len(data)
    print(n, flush=True)
