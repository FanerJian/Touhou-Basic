# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""可选 MIDI 预处理。用相邻起音的时间间隔驱动 Plus 的 CC20，不改变音符。"""

from pathlib import Path


def attach(m):
    import mido

    elapsed = 0
    tempo = 500000
    tick = 0
    anchors = [(0, 0, tempo)]
    for e in mido.merge_tracks(m.tracks):
        elapsed += mido.tick2second(e.time, m.ticks_per_beat, tempo)
        tick += e.time
        if e.type == "set_tempo":
            tempo = e.tempo
            anchors.append((tick, elapsed, tempo))
    for tr in m.tracks:
        result = []
        last = {}
        tick = 0
        j = 0
        for e in tr:
            tick += e.time
            while j + 1 < len(anchors) and anchors[j + 1][0] <= tick:
                j += 1
            t, sec, tempo = anchors[j]
            now = sec + mido.tick2second(tick - t, m.ticks_per_beat, tempo)
            if e.type == "note_on" and e.velocity and e.channel != 9 and e.note >= 22:
                prev = last.get(e.channel, -10)
                if now - prev > 0.026:
                    val = round(127 * max(0, min(1, (0.35 - (now - prev)) / 0.265)))
                    result.append(
                        mido.Message(
                            "control_change",
                            channel=e.channel,
                            control=20,
                            value=val,
                            time=e.time,
                        )
                    )
                    e = e.copy(time=0)
                    last[e.channel] = now
            result.append(e)
        tr[:] = result
    return m


if __name__ == "__main__":
    import mido, sys

    inp = Path(sys.argv[1])
    dest = inp.with_name(inp.stem + "-speed.mid")
    if dest.exists():
        raise FileExistsError(dest)
    attach(mido.MidiFile(inp)).save(dest)
