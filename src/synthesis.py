# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""分音区生成合成采样。缓存只在构建期使用。"""

import numpy as np
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
import sys
from settings import BUILD, SR, SEED, samples, STRINGS, TRUMPETS, PIANOS, DRUMS, ORCH
from acoustic import tine, pluck, finish
from piano import piano


def cache(n, rr=0):
    return BUILD / (n + (f"_{rr}" if rr else "") + ".npz")


def rms(y):
    return max(1e-9, float(np.sqrt(np.mean(y * y))))


def set_level(y, target, interval=0.43):
    x = y * (target / rms(y[: round(SR * interval)]))
    if np.max(abs(x)) > 0.93:
        for _ in range(3):
            v = np.maximum(0, abs(x) - 0.65)
            x = np.sign(x) * (np.minimum(0.65, abs(x)) + 0.33 * np.tanh(v / 0.33))
            x *= target / rms(x[: round(SR * interval)])
    return np.clip(x, -0.985, 0.985)


def targets(kind, k, v):
    if kind in PIANOS:
        return (0.144 + 0.011 * v) * np.clip(1 - (k - 68) * 0.0038, 0.79, 1.08)
    if kind in ("classic", "power", "legato", "soft", "section", "lowbrass"):
        return {
            "classic": 0.183,
            "power": 0.188,
            "legato": 0.18,
            "soft": 0.174,
            "section": 0.188,
            "lowbrass": 0.176,
        }[kind] * (0.974 + 0.046 * v)
    if kind in ("cresstrings", "bloom"):
        return None
    if kind in TRUMPETS and kind != "short":
        return 0.181
    if kind in STRINGS:
        return (0.194 if kind in ("veil", "legstrings", "strings") else 0.172) * (
            0.977 + 0.05 * v
        )
    if kind in ("flute", "shaku"):
        return 0.17 + 0.008 * v
    return None


def make(arg, rr=0):
    name, k, lev = arg
    src = samples[name]
    phase_index = 0 if name in (*ORCH, "analog") else lev
    rng = np.random.default_rng([SEED, *name.encode("ascii"), k, phase_index, rr])
    v = lev / max(1, len(src.cuts)) if src.cuts else 0.68
    a = b = 0
    if name in PIANOS:
        y = piano(name, k, v, rng)
    elif name in ("guitar", "harp", "bass"):
        y = pluck(name, k, v, rng)
    elif name in ("box", "glock", "ep", "drops"):
        y = tine(name, k, v, rng)
    elif name in DRUMS:
        from percussion import kit

        y = kit(k, v, rng, rr, name)
    elif src.sustain:
        from voices import sustain

        y, a, b = sustain(name, k, v, rng, rr)
    else:
        from attacks import transient

        y = transient(name, k, v, rng, rr)
    target = targets(name, k, v)
    if name in DRUMS:
        target = (
            0.071
            if k in (35, 36)
            else 0.075
            if k in (38, 40)
            else 0.067
            if k in (41, 43, 45, 47, 48, 50)
            else 0.039
            if k in (42, 44, 46)
            else 0.063
            if k in (49, 51, 52, 55, 57, 59, 81)
            else 0.048
        )
        y = set_level(y, target * (0.94 + v * 0.083), 0.25)
    elif name in ("spiccato", "short", "pizz", "hit"):
        y = set_level(
            y,
            {"spiccato": 0.113, "short": 0.124, "pizz": 0.127, "hit": 0.134}[name]
            * (0.965 + 0.048 * v),
            0.32,
        )
    elif name in ("bloom", "harpsi"):
        y = set_level(
            y, (0.052 if name == "bloom" else 0.121) * (0.955 + 0.064 * v), 0.32
        )
    elif name in (
        "analog",
        "shamisen",
        "taiko",
        "timpani",
        "bells",
        "oboe",
        "clarinet",
        "piccolo",
        "shinobue",
        "fm",
        "saw",
    ):
        y = set_level(
            y,
            {
                "shamisen": 0.095,
                "taiko": 0.18,
                "timpani": 0.184,
                "bells": 0.12,
                "analog": 0.144,
            }.get(name, 0.166)
            * (0.966 + 0.052 * v),
            0.32,
        )
    elif target:
        y = set_level(y, target, 0.41 if name in ORCH else 0.43)
    if name in ORCH:
        if name in ("choirah", "choiroo", "cresstrings"):
            y = set_level(y, 0.143, 0.32 if name != "cresstrings" else 2.0)
        y *= 0.218 if rr >= 2 else 0.712
    if b:
        y[b:] = y[a : a + len(y) - b]
    assert np.isfinite(y).all() and 0.006 < np.max(abs(y)) <= 1.001, (name, k, lev)
    pcm = np.rint(y * 32765).astype("<i2")
    return pcm, (k, lev, a, b, len(pcm))


def jobs(kind):
    s = samples[kind]
    return [(kind, k, l) for k in s.roots for l in range(len(s.cuts) + 1)]


def read_wave(n, j=0):
    with np.load(cache(n, j)) as db:
        w, d = db["wave"], db["desc"]
    if n in ORCH and j in (2, 3):
        with np.load(cache(n, 5 - j)) as db:
            assert np.array_equal(db["desc"], d)
            # 保留独立声部的差异，同时限制低频叠加对中央声像的影响。
            w = np.rint(0.83 * w - 0.59 * db["wave"]).astype("<i2")
    return w, d


def generate(kinds, threads=4, rr=0):
    BUILD.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(threads) as pool:
        for kind in kinds:
            t = perf_counter()
            waves, desc = zip(*pool.map(lambda job: make(job, rr), jobs(kind)))
            np.savez(cache(kind, rr), wave=np.concatenate(waves), desc=desc)
            print(
                kind,
                rr,
                len(waves),
                round(cache(kind, rr).stat().st_size / 1e6, 1),
                "MB",
                round(perf_counter() - t, 2),
                "s",
                flush=True,
            )


if __name__ == "__main__":
    generate(sys.argv[1:] or samples)
