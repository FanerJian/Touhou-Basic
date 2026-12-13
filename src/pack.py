# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic | FANER
"""生成独立 SoundFont 2.01 文件。"""

from settings import *
import struct, math, numpy as np


def p(fmt, *v):
    return struct.pack("<" + fmt, *v)


def chunk(name, data):
    return name.encode() + p("I", len(data)) + data + b"\0" * (len(data) % 2)


def label(name):
    return p("20s", name.encode("ascii"))


def txt(tag, s):
    v = s.encode() + b"\0"
    return chunk(tag, v + b"\0" * (len(v) % 2))


def listing(name, data):
    return chunk("LIST", name.encode() + data)


def tc(t):
    return max(-12000, min(8000, round(1200 * math.log2(t))))


def gen(k, v):
    return p("HH", k, int(v) & 65535)


def split(data):
    k = 0
    while k + 8 <= len(data):
        name = data[k : k + 4]
        ln = struct.unpack_from("<I", data, k + 4)[0]
        v = data[k + 8 : k + 8 + ln]
        yield name, v
        k += 8 + ln + (ln % 2)


def envelope(patch, k):
    release = patch.release
    pan = choke = 0
    if patch.source in DRUMS:
        release = 9.2 if k in (49, 51, 52, 53, 55, 57, 59, 81) else 4.9
        pan = {
            41: 178,
            43: 120,
            45: 73,
            47: -32,
            48: -100,
            50: -168,
            42: -99,
            44: -99,
            46: -99,
            49: -202,
            51: 160,
            57: 210,
            59: 152,
        }.get(k, 0)
        choke = (
            1
            if k in (42, 44, 46)
            else 2
            if k in (80, 81)
            else 3
            if k in (78, 79)
            else 0
        )
    if patch.source in (*PIANOS, "ep", "harp", "glock", "box"):
        pan = max(-145, min(145, round((k - 62) * 3.5)))
    return release, pan, choke


LITE = "Touhou-Basic-3-Lite.sf2"


def plan(name, lite):
    s = samples[name]
    if not lite:
        return s, list(range(len(s.cuts) + 1))
    if name in DRUMS or name == "reverse":
        rs = s.roots
    else:
        rs = tuple(
            sorted(
                set(
                    s.roots[:: 3 if name in ("grand", "bright") else 2] + (s.roots[-1],)
                )
            )
        )
    if not s.cuts:
        return Source(rs, (), s.sustain), [0]
    if len(s.cuts) >= 4:
        return Source(rs, (62, 97), s.sustain), [1, len(s.cuts) // 2, len(s.cuts)]
    return Source(rs, (80,), s.sustain), [0, len(s.cuts)]


def zones(patch, idx, lite):
    name = patch.source
    spec, layers = plan(name, lite)
    rs = spec.roots
    keys = [0] + [(k + q + 1) // 2 for k, q in zip(rs, rs[1:])] + [128]
    cuts = [0, *[i + 1 for i in spec.cuts], 128]
    # 公用生成器放在全局分区中，避免突破 SF2 的 16 位索引上限。
    rel = patch.release
    if name == "reverse":
        rel = 99.0
    if name in ("timpani", "taiko", "hit"):
        rel = 18.0
    if name in PIANOS:
        rel *= 1.33
    base = [
        (8, patch.cutoff),
        (16, patch.ambient),
        (34, tc(patch.attack)),
        (38, tc(rel)),
    ]
    if patch.vib:
        base.extend([(6, patch.vib), (23, tc(0.28)), (24, -32)])
    if spec.sustain:
        base.extend([(36, tc(0.65)), (37, 6)])
    yield b"".join(gen(*g) for g in sorted(base))
    for ix, k in enumerate(rs):
        low, high = (k, k) if name in DRUMS else (keys[ix], keys[ix + 1] - 1)
        r, pan, choke = envelope(patch, k)
        for i, (vl, vh) in enumerate(zip(cuts, cuts[1:])):
            for j, (cents, side, att, lag) in enumerate(patch.voices):
                if lite and name in ORCH and j:
                    continue
                stream = (0, 2, 3)[j] if name in ORCH else 0
                sid = idx[stream, k, layers[i]]
                pars = [(43, low + 256 * high), (44, vl + 256 * (vh - 1))]
                if pan + side:
                    pars.append((17, pan + side))
                if lag:
                    pars.append((33, tc(lag / 1000)))
                if name in DRUMS:
                    pars.append((38, tc(r)))
                if att:
                    pars.append((48, att))
                if cents:
                    pars.append((52, cents))
                if spec.sustain:
                    pars.append((54, 1))
                if choke:
                    pars.append((57, choke))
                yield b"".join(gen(*g) for g in pars) + gen(53, sid)


def wavebank(out, sh, ids, pcm, lite):
    from synthesis import read_wave
    from scipy.signal import resample_poly

    for name in samples:
        spec, layers = plan(name, lite)
        ids[name] = {}
        for j in (0, 2, 3) if name in ORCH and not lite else (0,):
            wave, desc = read_wave(name, j)
            ix = 0
            for k, l, st, en, count in desc:
                y = wave[ix : ix + count]
                ix += count
                if k not in spec.roots or l not in layers:
                    continue
                rate = SR
                if lite or j or name in PIANOS:
                    up, down = (1, 2) if lite or j else (2, 3)
                    rate = SR * up // down
                    y = np.rint(
                        np.clip(resample_poly(y.astype("f"), up, down), -32765, 32765)
                    ).astype("<i2")
                    if en:
                        st = round(st * up / down)
                        en = round(en * up / down)
                        y[en:] = y[st : st + len(y) - en]
                n = len(y)
                start = (out.tell() - pcm) // 2
                if not en:
                    st = 8
                    en = n - 8
                assert 8 <= st < en <= n - 8 and en - st >= 32
                ids[name][j, k, l] = len(sh) // 46
                sh.extend(
                    label(f"{name} {k}-{l}.{j}")
                    + p(
                        "IIIIIBbHH",
                        start,
                        start + n,
                        start + st,
                        start + en,
                        rate,
                        k,
                        0,
                        0,
                        1,
                    )
                )
                out.write(y.tobytes())
                out.write(bytes(92))


def build(lite=False):
    extra, base = b"", b""
    sh = bytearray(base)
    ids = {}
    info = listing(
        "INFO",
        chunk("ifil", p("HH", 2, 1))
        + txt("isng", "EMU8000")
        + txt("INAM", NAME + (" Lite" if lite else ""))
        + txt("IENG", AUTHOR)
        + txt("ICOP", AUTHOR + " | " + LICENSE + " | " + LICENSE_URL)
        + txt(
            "ICMT",
            "v3.0. 64 melodic presets and 3 drum kits. Synthesized samples. Independent fan project.",
        ),
    )
    dest = BUILD / (LITE if lite else BANK)
    with dest.open("wb") as out:
        out.write(b"RIFF" + bytes(4) + b"sfbk" + info)
        pos = out.tell()
        out.write(b"LIST" + bytes(4) + b"sdtasmpl" + bytes(4))
        pcm = out.tell()
        out.write(extra)
        wavebank(out, sh, ids, pcm, lite)
        size = out.tell() - pcm
        out.seek(pos + 4)
        out.write(p("I", 12 + size))
        out.seek(pcm - 4)
        out.write(p("I", size))
        out.seek(0, 2)
        ns = len(sh) // 46
        sh += label("EOS") + bytes(26)
        ph, pb, pg, ih, ib, ig = [bytearray() for j in range(6)]
        for i, patch in enumerate(patches):
            ph += label(patch.name) + p("HHHIII", patch.pc, patch.bank, i, 0, 0, 0)
            pb += p("HH", i, 0)
            pg += gen(41, i)
            ih += label(patch.name) + p("H", len(ib) // 4)
            rows = zones(patch, ids[patch.source], lite)
            for row in rows:
                ib += p("HH", len(ig) // 4, 0)
                ig += row
        assert len(ig) // 4 < 65535
        total = len(patches)
        ph += label("EOP") + p("HHHIII", 0, 0, total, 0, 0, 0)
        pb += p("HH", total, 0)
        pg += bytes(4)
        ih += label("EOI") + p("H", len(ib) // 4)
        ib += p("HH", len(ig) // 4, 0)
        ig += bytes(4)
        pd = listing(
            "pdta",
            b"".join(
                chunk(n, d)
                for n, d in zip(
                    (
                        "phdr",
                        "pbag",
                        "pmod",
                        "pgen",
                        "inst",
                        "ibag",
                        "imod",
                        "igen",
                        "shdr",
                    ),
                    (ph, pb, bytes(10), pg, ih, ib, bytes(10), ig, sh),
                    strict=True,
                )
            ),
        )
        out.write(pd)
        length = out.tell()
        out.seek(4)
        out.write(p("I", length - 8))
    print(
        ns,
        "samples",
        len(ib) // 4 - 1,
        "zones",
        len(ig) // 4 - 1,
        "gens",
        length,
        "bytes",
    )


if __name__ == "__main__":
    build()
