# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""SFZ 映射、力度交叉淡化、独奏连奏和按键切换。"""

from settings import *
from variants import rounds, cache
from extra import additions, writebank, SOLO
from pack import envelope
import numpy as np

MASTERS = {
    "KS-Trumpets": (56, 59, 57, 58, 60, 61, 64, 65, 66, 63),
    "KS-Strings": (48, 49, 50, 44, 45, 51, 53),
    "KS-Pianos": (0, 1, 2, 3),
}


def filename(p):
    return f"{p.bank:03}-{p.pc:03}-{p.source}.sfz"


HEADER = """// Touhou Basic Plus 3.0 | FANER | CC BY 4.0
<control>
set_cc2=75 set_cc4=0 set_cc20=0 set_cc65=0 set_cc71=0 set_cc74=82 set_cc91=0
label_cc1=Vibrato
label_cc2=Breath
label_cc4=Hat
label_cc20=Speed
label_cc64=Pedal
label_cc65=Glide
label_cc71=Resonance
label_cc74=Brightness
label_cc91=Room
<global> bend_up=200 bend_down=-200
"""


def velocity(l, cuts, width):
    lo = 1 if not l else cuts[l - 1] + 1
    hi = 127 if l == len(cuts) else cuts[l]
    a = max(1, lo - width)
    b = min(127, hi + width)
    text = f" lovel={a} hivel={b}"
    if width:
        if l:
            text += f" xfin_lovel={a} xfin_hivel={lo + width - 1}"
        if hi < 127:
            text += f" xfout_lovel={hi - width + 1} xfout_hivel={b}"
    return text


def zones(p, sw=None, limit=0, mono=False, width=79, shape=""):
    n = p.source
    s = samples[n]
    rs = s.roots
    keys = [0] + [(i + j + 1) // 2 for i, j in zip(rs, rs[1:])] + [128]
    switch = (
        ""
        if sw is None
        else f" sw_lokey=12 sw_hikey={limit} sw_last={sw} sw_default=12 sw_label={p.name.replace(' ', '_')}"
    )
    yield "// " + p.name
    wind = n in TRUMPETS or n in (
        "lowbrass",
        "flute",
        "shaku",
        "piccolo",
        "shinobue",
        "oboe",
        "clarinet",
    )
    tone = (
        " fil_type=lpf_2p cutoff=4000 cutoff_oncc74=2150 resonance=0 resonance_oncc71=5"
    )
    if wind:
        tone = " fil_type=lpf_2p cutoff=2050 cutoff_oncc74=1920 cutoff_oncc2=2040 resonance=0 resonance_oncc71=5 volume_oncc2=5"
    if n in STRINGS or wind or p.vib:
        tone += f" pitchlfo_freq=5.13 pitchlfo_delay=0.155 pitchlfo_fade=0.28 pitchlfo_depth={0 if wind or n in ORCH else p.vib} pitchlfo_depthcc1=32"
    for j in range(rounds(n)):
        with np.load(cache(n, j)) as data:
            desc = data["desc"].tolist()
        for k, l, a, b, count in desc:
            i = rs.index(k)
            low, high = (k, k) if n in DRUMS else (keys[i], keys[i + 1] - 1)
            if sw is not None:
                low = max(low, limit + 1)
            rel, pan, choke = envelope(p, k)
            key = f"lokey={low} hikey={high} pitch_keycenter={k}" + switch
            common = "<region> " + key + velocity(l, s.cuts, 0 if n in DRUMS else 3)
            if n in ORCH:
                common += " xf_velcurve=gain"
            if rounds(n) > 1:
                common += f" seq_length={rounds(n)} seq_position={j + 1} amp_random=0.32 pitch_random={3 if n in DRUMS else 1}"
            if b:
                common += f" loop_mode=loop_continuous loop_start={a} loop_end={b - 1}"
            elif n in (*DRUMS, "reverse", "taiko", "timpani", "hit"):
                common += " loop_mode=one_shot"
            else:
                common += " loop_mode=no_loop"
            if choke:
                common += f" group={choke} off_by={choke} off_mode=fast"
            if n in PIANOS:
                common += " ampeg_release_oncc64=1.25"
            for sideid, (cents, side, att, lag) in enumerate(p.voices):
                stream = j
                volume = -4 - att * 0.04
                if wind:
                    volume -= 2.9
                if n in ORCH:
                    stream = (j, 2, 3)[sideid]
                    side = (0, -width * 5, width * 5)[sideid]
                    if sideid and width < 60:
                        volume -= 4.8
                elif len(p.voices) > 1:
                    volume -= 2.25
                line = (
                    common
                    + tone
                    + f" tune={cents} pan={(pan + side) / 5:.1f} volume={volume:.2f} delay={lag / 1000:.3f} ampeg_release={rel:.4f}"
                )
                snd = f" sample=Samples/{n}/{k:03}-{l}-{stream}.wav"
                if shape == "fall":
                    line += " ampeg_hold=0.072 ampeg_decay=1.48 ampeg_sustain=25"
                if shape == "rise":
                    line += " ampeg_hold=0.45 ampeg_decay=1.02 ampeg_sustain=69"
                atk = 0.51 if shape == "rise" else p.attack
                if mono:
                    line += " group=40 off_by=40 off_mode=time off_time=0.042"
                    start = {
                        "legato": 0.051,
                        "violin": 0.086,
                        "viola": 0.089,
                        "cello": 0.102,
                        "shaku": 0.107,
                        "flute": 0.072,
                    }.get(n, 0.057)
                    yield (
                        line
                        + f" trigger=first ampeg_attack={atk} offset_oncc20={int(SR * 0.009)}"
                        + snd
                    )
                    yield (
                        line
                        + f" trigger=legato ampeg_attack={start * 0.32:.4f} ampeg_attack_oncc20={-start * 0.18:.4f} offset={int(SR * start)} offset_oncc20={int(SR * 0.029)}"
                        + snd
                    )
                elif n in DRUMS and k == 46:
                    for no, (u, w) in enumerate(((0, 35), (36, 81), (82, 127))):
                        sound = (
                            snd
                            if not no
                            else f" sample=Samples/{n}/hat-{3 - no}-{l}-{stream}.wav"
                        )
                        yield line + f" locc4={u} hicc4={w} ampeg_attack=0.001" + sound
                else:
                    if n in STRINGS or wind:
                        line += " offset_oncc20=332"
                    yield line + f" ampeg_attack={atk}" + snd
            if l or j:
                continue
            if n in PIANOS:
                yield f"<region> {key} locc64=1 volume=-43 volume_oncc64=25 ampeg_release=0.14 ampeg_release_oncc64=1.6 loop_mode=no_loop sample=Samples/action/pedal-{k}.wav"
                yield f"<region> {key} trigger=release volume=-23 rt_decay=4 ampeg_release=0.13 loop_mode=one_shot sample=Samples/action/damper-{k}.wav"
            mode = (
                "attack"
                if n in DRUMS or n in ("reverse", "taiko", "hit", "timpani")
                else "release"
            )
            yield f"<region> {key} locc91=1 trigger={mode} volume=-38 volume_oncc91=25 loop_mode=one_shot sample=Samples/room/{n}-{k}.wav"
    if mono:
        # 每个方向各 12 个音程。当前音作调音目标，前音作换音条件。
        for k in range(rs[0], rs[-1] + 1):
            for delta in range(-12, 13):
                if not delta or not 0 <= k - delta < 128:
                    continue
                for slide in (0, 1):
                    cc = "locc65=64" if slide else "hicc65=63"
                    vol = -8 if slide else -15
                    yield f"<region> lokey={k} hikey={k} pitch_keycenter=69{switch} trigger=legato sw_previous={k - delta} {cc} volume={vol} loop_mode=one_shot sample=Samples/join/{n}-{delta}-{slide}.wav"


def definitions(dest):
    def write(name, regions):
        (dest / name).write_text(HEADER + "\n".join(regions) + "\n", encoding="utf-8")

    for p in patches:
        write(filename(p), zones(p))
        if p.source in SOLO:
            write("Solo-" + p.source + ".sfz", zones(p, mono=True))
        if p.source in ORCH:
            for mode, w in [("Wide", 98), ("Narrow", 37)]:
                write(mode + "-" + p.source + ".sfz", zones(p, width=w))
    for label, shape in [("Crescendo", "rise"), ("Diminuendo", "fall")]:
        write("Trumpet-" + label + ".sfz", zones(byid[0, 56], shape=shape))
    for title, pcs in MASTERS.items():
        lines = []
        for i, pc in enumerate(pcs):
            lines.extend(
                zones(byid[0, pc], sw=12 + i, limit=11 + len(pcs), mono=pc == 61)
            )
        write(title + ".sfz", lines)
    print(len(list(dest.glob("*.sfz"))), "SFZ", len(list(dest.rglob("*.wav"))), "WAV")


def build(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    additions(dest)
    for n in samples:
        writebank(dest, n)
    definitions(dest)


if __name__ == "__main__":
    build(BUILD / "Touhou-Basic-Plus")
