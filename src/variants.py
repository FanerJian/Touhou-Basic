# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
from settings import *
from synthesis import cache, generate

RR2 = (
    set(
        "bass bright cello classic clean contrabass drive flute fretless grand guitar harp harpsi koto legato legstrings lowbrass pizz power section shaku short soft spiccato strings taiko timpani veil viola violin oldkeys felt shamisen oboe clarinet shinobue piccolo".split()
    )
    | set(ORCH)
    | set(TRUMPETS)
)


def rounds(n):
    return 4 if n in DRUMS else 2 if n in RR2 else 1


def jobs_for(mode, i):
    if i == 0:
        return list(samples)
    if mode == "lite":
        return []
    if mode == "full":
        return list(ORCH) if i in (2, 3) else []
    return [n for n in samples if rounds(n) > i or (n in ORCH and i in (2, 3))]


def render(mode, threads=4):
    for i in (0, 2, 3, 1):
        todo = [n for n in jobs_for(mode, i) if not cache(n, i).exists()]
        if todo:
            generate(todo, threads, i)


if __name__ == "__main__":
    render("both")
