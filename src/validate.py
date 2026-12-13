# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic | FANER
from settings import *
import struct
from pack import split
import numpy as np


def validate(bank):
    import mmap

    with bank.open("rb") as f:
        raw = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    assert (
        raw[:4] == b"RIFF"
        and len(raw) - 8 == struct.unpack_from("<I", raw, 4)[0]
        and raw[8:12] == b"sfbk"
    )
    off = raw.rfind(b"pdta")
    data = dict(split(raw[off + 4 :]))
    pcmstart = raw.find(b"smpl") + 8
    pcm = memoryview(raw)[pcmstart : off - 8]
    headers = list(struct.iter_unpack("<20sIIIIIBbHH", data[b"shdr"]))[:-1]
    used = set()
    for n, a, b, s, e, sr, k, _, _, kind in headers:
        assert (
            a <= s < e <= b
            and sr in (SR, SR // 2, 29400)
            and 0 <= k <= 127
            and kind == 1
        )
        if b - e >= 32:
            assert pcm[2 * e : 2 * e + 64] == pcm[2 * s : 2 * s + 64]
        assert pcm[2 * b : 2 * (b + 46)] == bytes(92)
    ph = list(struct.iter_unpack("<20sHHHIII", data[b"phdr"]))[:-1]
    assert [(b, p) for _, p, b, *_ in ph] == list(byid)
    instr = [x[1] for x in struct.iter_unpack("<20sH", data[b"inst"])]
    bags = [x[0] for x in struct.iter_unpack("<HH", data[b"ibag"])]
    gens = list(struct.iter_unpack("<HH", data[b"igen"]))
    probes = []
    for i, patch in enumerate(patches):
        coverage = np.zeros((128, 128), int)
        pairs = set()
        for z in range(instr[i], instr[i + 1]):
            elements = gens[bags[z] : bags[z + 1]]
            if z == instr[i] and elements[-1][0] != 53:
                continue
            assert [t for t, v in elements[:2]] == [43, 44] and elements[-1][0] == 53
            pars = dict(elements)
            lo = pars[43] & 255
            hi = pars[43] >> 8
            lv = pars[44] & 255
            hv = pars[44] >> 8
            h = pars[53]
            assert h < len(headers) and lv <= hv and lo <= hi
            coverage[lo : hi + 1, lv : hv + 1] += 1
            pairs.add((headers[h][6], max(1, (lv + hv) // 2)))
            used.add(h)
        span = coverage[35:82, :] if patch.bank else coverage
        assert span.min() == span.max() and span.min() > 0, (
            patch,
            span.min(),
            span.max(),
        )
        probes.append(pairs)
    assert used == set(range(len(headers)))
    print(len(ph), "presets,", len(used), "sample ids used. zone coverage ok.")
    del pcm
    raw.close()
    return probes
