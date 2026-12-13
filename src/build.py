# SPDX-License-Identifier: CC-BY-4.0
# Touhou Basic 3 | FANER
"""从合成算法重新构建，使用独立的临时目录，不覆盖已有版本。"""

from pathlib import Path
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
from settings import OUT, BANK
import synthesis, pack, plus, variants
from validate import validate


def run():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--format", choices=["full", "lite", "plus", "all"], default="full")
    ap.add_argument("--output", type=Path, default=OUT / "rebuilt")
    ap.add_argument("--threads", type=int, default=4)
    args = ap.parse_args()
    root = args.output.resolve()
    root.mkdir(exist_ok=True, parents=True)
    modes = {"full": BANK, "lite": pack.LITE, "plus": "Touhou-Basic-Plus"}
    targets = {k: n for k, n in modes.items() if args.format in (k, "all")}
    for name in targets.values():
        if (root / name).exists():
            ap.error(f"{root / name} 已存在，请使用 --output 指定其他目录。")
    with TemporaryDirectory(dir=root, prefix="render-") as tmp:
        stage = Path(tmp)
        synthesis.BUILD = pack.BUILD = stage
        variants.render(args.format, max(1, args.threads))
        for mode, name in targets.items():
            if mode == "plus":
                plus.build(stage / name)
            else:
                pack.build(mode == "lite")
                validate(stage / name)
        for name in targets.values():
            (stage / name).rename(root / name)
            print("Saved", root / name)


if __name__ == "__main__":
    run()
