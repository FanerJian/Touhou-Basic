# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic | FANER
"""Touhou Basic 音色表。编号按 MIDI 从零起算，时间以秒为单位。"""

from pathlib import Path
from dataclasses import dataclass


BASE = Path(__file__).resolve().parent
OUT = BASE.parent
BUILD = BASE / "build"
BANK = "Touhou-Basic-3.sf2"
NAME = "Touhou Basic 3.0"
AUTHOR = "FANER"
LICENSE = "CC BY 4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
SR = 44100
SEED = 1597


@dataclass(frozen=True)
class Source:
    roots: tuple
    cuts: tuple
    sustain: bool = False


def src(a, b, step, cuts=(), loop=False):
    return Source(tuple(range(a, b + 1, step)), cuts, loop)


P8 = (32, 48, 63, 77, 90, 103, 116)
V3 = (63, 96)
V4 = (54, 79, 101)
V5 = (44, 66, 86, 108)
samples = {
    "grand": Source(
        tuple(range(21, 48, 3)) + tuple(range(48, 85)) + tuple(range(87, 109, 3)), P8
    ),
    "bright": Source(
        tuple(range(21, 48, 3)) + tuple(range(48, 85)) + tuple(range(87, 109, 3)), P8
    ),
    "ep": src(27, 99, 4, (66, 95)),
    "glock": src(48, 108, 4, (78,)),
    "box": src(45, 105, 4, (74,)),
    "drawbar": src(28, 100, 6, (), True),
    "pipes": src(24, 102, 6, (), True),
    "guitar": src(39, 90, 3, V3),
    "bass": src(23, 71, 3, V5),
    "pulse": src(22, 70, 4, (77,), True),
    "violin": src(54, 102, 3, V4, True),
    "cello": src(33, 81, 3, V3, True),
    "harp": src(32, 104, 4, V3),
    "strings": src(32, 100, 3, V4, True),
    "veil": src(32, 100, 3, V3, True),
    "flute": src(53, 101, 3, V4, True),
    "square": src(36, 100, 4, (80,), True),
    "lead": src(36, 100, 4, (76, 103), True),
    "pad": src(30, 102, 6, (), True),
    "drops": src(42, 102, 4, (75,)),
    "kit": src(35, 81, 1, V4),
    "harpsi": src(30, 96, 3, (75,)),
    "celesta": src(45, 105, 4, V3),
    "vibes": src(48, 96, 4, (81,)),
    "clean": src(39, 90, 3, V3),
    "drive": src(36, 90, 3, V3, True),
    "fretless": src(23, 71, 3, V3),
    "viola": src(45, 93, 3, V3, True),
    "contrabass": src(26, 71, 3, V3, True),
    "spiccato": src(35, 98, 3, V4),
    "pizz": src(35, 98, 3, V3),
    "timpani": src(31, 64, 3, V4),
    "legstrings": src(34, 94, 4, V3, True),
    "choirah": src(36, 90, 3, (79,), True),
    "choiroo": src(36, 90, 3, (79,), True),
    "hit": src(36, 84, 4, V3),
    "lowbrass": src(29, 77, 3, V3, True),
    "shaku": src(48, 96, 3, V3, True),
    "eastern": src(36, 96, 4, V3, True),
    "koto": src(36, 96, 3, V4),
    "taiko": src(31, 61, 3, V4),
    "reverse": src(42, 78, 6, ()),
}
TRUMPETS = ("classic", "soft", "section", "power", "short", "legato")
for name in TRUMPETS:
    samples[name] = src(
        43,
        97,
        2 if name in ("classic", "power") else 3,
        V5 if name in ("classic", "power") else V4,
        name != "short",
    )
STRINGS = ("strings", "veil", "legstrings", "violin", "viola", "cello", "contrabass")


@dataclass(frozen=True)
class Patch:
    pc: int
    name: str
    cn: str
    source: str
    release: float = 0.24
    attack: float = 0.001
    cutoff: int = 13500
    ambient: int = 90
    voices: tuple = ((0, 0, 0, 0),)
    vib: int = 0
    bank: int = 0

    @property
    def id(self):
        return self.bank, self.pc


# 叠奏参数依次为音分、声像、衰减、延迟毫秒。
double = ((-4, -220, 36, 0), (4, 220, 36, 8))
wide = ((-3, -475, 25, 0), (3, 475, 25, 7))
strings_pan = ((-3, -475, 127, 0), (3, 475, 127, 7))
brass_pan = ((-3, -475, 65, 0), (3, 475, 65, 7))
triple = ((0, 0, 39, 0), (-8, -330, 72, 8), (7, 330, 72, 13))
patches = [
    Patch(0, "Moonlit Grand", "月光三角钢琴", "grand", 0.45, cutoff=13400, ambient=166),
    Patch(1, "Spark Grand", "流星亮钢琴", "bright", 0.205, ambient=94),
    Patch(4, "Rain Tines", "雨滴电钢琴", "ep", 0.34, ambient=124),
    Patch(9, "Ice Glockenspiel", "冰晶钟琴", "glock", 1.68, ambient=190),
    Patch(10, "Memory Box", "星屑八音盒", "box", 1.05, ambient=156),
    Patch(16, "Festival Organ", "祭典电风琴", "drawbar", 0.102, ambient=86),
    Patch(
        19,
        "Cathedral Pipes",
        "绯月管风琴",
        "pipes",
        0.48,
        0.019,
        ambient=235,
        voices=((-3, -208, 94, 0), (3, 208, 94, 6)),
    ),
    Patch(25, "Amber Steel", "琥珀钢弦吉他", "guitar", 0.2),
    Patch(33, "Quick Finger Bass", "疾行指弹贝斯", "bass", 0.108, ambient=12),
    Patch(38, "Night Pulse", "夜行合成贝斯", "pulse", 0.085, ambient=8),
    Patch(40, "Silk Violin", "绢弦小提琴", "violin", 0.262, 0.006, ambient=156, vib=10),
    Patch(42, "Ember Cello", "暮色大提琴", "cello", 0.32, 0.011, ambient=148, vib=9),
    Patch(46, "Ripple Harp", "涟漪竖琴", "harp", 0.71, ambient=172),
    Patch(
        48,
        "Wind Strings",
        "疾风弦乐群",
        "strings",
        0.29,
        0.011,
        ambient=126,
        voices=strings_pan,
    ),
    Patch(
        49,
        "Veil Strings",
        "薄雾慢弦乐",
        "veil",
        0.62,
        0.15,
        cutoff=12600,
        ambient=178,
        voices=strings_pan,
    ),
    Patch(56, "Dawn Lead", "独奏小号", "classic", 0.155, ambient=145, vib=14),
    Patch(57, "Moon Cantabile", "抒情小号", "soft", 0.295, 0.012, ambient=166, vib=22),
    Patch(
        58,
        "Scarlet Section",
        "小号齐奏",
        "section",
        0.21,
        ambient=156,
        voices=brass_pan,
        vib=7,
    ),
    Patch(73, "Bamboo Air", "清风长笛", "flute", 0.227, 0.004, ambient=175, vib=13),
    Patch(80, "Glass Square", "琉璃方波", "square", 0.19, 0.005, ambient=113, vib=8),
    Patch(
        81,
        "Solar Ribbon",
        "日轮合成主奏",
        "lead",
        0.214,
        0.006,
        ambient=124,
        voices=triple,
        vib=10,
    ),
    Patch(89, "Cloud Sea", "云海铺底", "pad", 0.84, 0.129, ambient=185, voices=double),
    Patch(98, "Star Drops", "星雨拨奏", "drops", 0.55, ambient=195),
    Patch(0, "Standard Kit", "标准鼓组", "kit", bank=128),
]
patches.extend(
    [
        Patch(6, "Harpsichord", "大键琴", "harpsi", 0.135),
        Patch(8, "Celesta", "钢片琴", "celesta", 0.73, ambient=155),
        Patch(11, "Vibraphone", "颤音琴", "vibes", 0.62, ambient=110),
        Patch(27, "Clean Electric", "清音电吉他", "clean", 0.16),
        Patch(30, "Overdrive", "失真电吉他", "drive", 0.126, ambient=73),
        Patch(35, "Fretless", "无品贝斯", "fretless", 0.17, ambient=13),
        Patch(41, "Viola", "中提琴", "viola", 0.25, 0.006, vib=6),
        Patch(43, "Double Bass", "低音提琴", "contrabass", 0.226, 0.006, ambient=62),
        Patch(44, "Spiccato", "弦乐断奏", "spiccato", 0.16),
        Patch(45, "Pizzicato", "弦乐拨奏", "pizz", 0.32),
        Patch(47, "Timpani", "定音鼓", "timpani", 2.1, ambient=134),
        Patch(
            50,
            "Legato Strings",
            "连奏弦乐",
            "legstrings",
            0.39,
            0.034,
            ambient=154,
            voices=strings_pan,
        ),
        Patch(
            52, "Choir Ah", "合唱 A", "choirah", 0.51, 0.068, ambient=182, voices=wide
        ),
        Patch(
            54, "Choir Oo", "合唱 U", "choiroo", 0.65, 0.103, ambient=197, voices=wide
        ),
        Patch(55, "Orchestra Hit", "管弦重击", "hit", 0.62, ambient=169),
        Patch(59, "Power Trumpet", "强奏小号", "power", 0.145, ambient=126, vib=17),
        Patch(60, "Short Trumpet", "短奏小号", "short", 0.117, ambient=114),
        Patch(
            61, "Legato Trumpet", "连奏小号", "legato", 0.24, 0.005, ambient=137, vib=13
        ),
        Patch(62, "Low Brass", "低音铜管", "lowbrass", 0.23, ambient=110),
        Patch(77, "Shakuhachi", "尺八", "shaku", 0.29, ambient=160, vib=16),
        Patch(
            82, "Eastern Lead", "东方合成主奏", "eastern", 0.192, ambient=126, vib=10
        ),
        Patch(107, "Koto", "日本筝", "koto", 0.33, ambient=145),
        Patch(116, "Taiko", "太鼓", "taiko", 1.8, ambient=112),
        Patch(119, "Reverse Cymbal", "反向镲", "reverse", 4.5, ambient=121),
    ]
)

PIANOS = ("grand", "bright", "oldkeys", "felt")
DRUMS = ("kit", "rockkit", "retrokit")
ORCH = (
    "strings",
    "veil",
    "legstrings",
    "section",
    "choirah",
    "choiroo",
    "tremolo",
    "cresstrings",
)
HORN = ("vintage", "sunburst", "mellow", "bloom")
TRUMPETS += HORN
STRINGS += ("tremolo", "cresstrings")
for pc, en, cn, n, spec, rel, atk in [
    (2, "Arcade Piano", "复古亮钢琴", "oldkeys", src(24, 108, 4, V4), 0.22, 0.001),
    (3, "Felt Piano", "柔音钢琴", "felt", src(24, 108, 4, V4), 0.54, 0.003),
    (
        51,
        "Tremolo Strings",
        "震音弦乐",
        "tremolo",
        src(36, 96, 4, V3, True),
        0.24,
        0.009,
    ),
    (
        53,
        "String Swell",
        "渐强弦乐",
        "cresstrings",
        src(36, 96, 4, V3, True),
        0.52,
        0.03,
    ),
    (
        63,
        "Bloom Trumpet",
        "渐强收束小号",
        "bloom",
        src(45, 96, 3, V3, True),
        0.26,
        0.01,
    ),
    (
        64,
        "Classic Trumpet",
        "复古小号",
        "vintage",
        src(45, 96, 3, V4, True),
        0.18,
        0.001,
    ),
    (
        65,
        "Brilliant Trumpet",
        "辉煌小号",
        "sunburst",
        src(45, 96, 3, V4, True),
        0.155,
        0.001,
    ),
    (66, "Warm Trumpet", "温暖小号", "mellow", src(45, 96, 3, V4, True), 0.29, 0.006),
    (68, "Oboe", "双簧管", "oboe", src(53, 95, 3, V3, True), 0.22, 0.005),
    (71, "Clarinet", "单簧管", "clarinet", src(42, 96, 3, V3, True), 0.17, 0.006),
    (72, "Piccolo", "短笛", "piccolo", src(64, 106, 3, V3, True), 0.153, 0.002),
    (78, "Shinobue", "篠笛", "shinobue", src(59, 101, 3, V3, True), 0.22, 0.003),
    (83, "FM Lead", "FM 主奏", "fm", src(36, 96, 4, V3, True), 0.19, 0.001),
    (84, "Retro Saw", "复古锯齿波", "saw", src(36, 96, 4, (73,), True), 0.148, 0.003),
    (
        90,
        "Analog Pad",
        "模拟合成铺底",
        "analog",
        src(30, 102, 6, (78,), True),
        0.83,
        0.12,
    ),
    (99, "Fantasy Bells", "幻想铃音", "bells", src(42, 106, 4, V3), 1.14, 0.002),
    (106, "Shamisen", "三味线", "shamisen", src(36, 96, 3, V4), 0.2, 0.001),
]:
    samples[n] = spec
    patches.append(Patch(pc, en, cn, n, rel, atk, ambient=130))
for pc, n, en, cn in [
    (16, "rockkit", "Rock Kit", "摇滚鼓组"),
    (25, "retrokit", "Retro Kit", "复古鼓组"),
]:
    samples[n] = samples["kit"]
    patches.append(Patch(pc, en, cn, n, bank=128))
from dataclasses import replace

# 主体和独立的左右演奏者，左右声部采样内已调整增益。
trio = ((0, 0, 0, 0), (0, -395, 0, 0), (0, 395, 0, 0))
patches = [
    replace(p, voices=trio)
    if p.source in ORCH
    else replace(p, vib=0)
    if p.source in TRUMPETS
    else p
    for p in patches
]
patches.sort(key=lambda x: x.id)
assert len(patches) == len(samples) == 67
byid = {p.id: p for p in patches}
assert len(byid) == len(patches) and all(len(p.name) < 20 for p in patches)
kit_names = "深底鼓 底鼓 边击 军鼓 拍手 电子军鼓 低落地嗵 闭镲 高落地嗵 踏镲 低嗵 开镲 中低嗵 中高嗵 强音镲1 高嗵 叮叮镲1 中国镲 镲帽 铃鼓 水镲 牛铃 强音镲2 颤音器 叮叮镲2 高邦戈 低邦戈 闷高康加 开高康加 低康加 高廷巴莱 低廷巴莱 高阿戈戈 低阿戈戈 卡巴萨 沙槌 短哨 长哨 短刮瓜 长刮瓜 响棒 高木鱼 低木鱼 短库伊卡 长库伊卡 闷三角铁 开三角铁".split()
assert len(kit_names) == 47
