"""Reproduce the v3.0 release archives from the checked-out source on Windows."""
# SPDX-License-Identifier: CC-BY-4.0
# FANER
from pathlib import Path
from hashlib import sha256, file_digest
from zipfile import ZipInfo, ZipFile, ZIP_DEFLATED
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "release/v3.0.json").read_text(encoding="utf-8"))
BUILD = ROOT / "rebuilt"
DIST = ROOT / "dist"


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def check(value, expected, label):
    if value != expected:
        raise ValueError(f"{label}: expected {expected}, got {value}")
    print(label, value, flush=True)


def source_items():
    for name, style in CONFIG["contents"].items():
        file = ROOT / ("GUIDE.md" if name == "README.md" else name)
        data = file.read_bytes()
        if style != "binary":
            data = data.replace(b"\r\n", b"\n")
            if style == "CRLF":
                data = data.replace(b"\n", b"\r\n")
        yield name, data


def assemble(stem, font=None, plus=False):
    cfg = CONFIG[stem]
    archive = DIST / (stem + ".zip")
    sums = []
    date = None
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=1) as z:
        def put(name, data, last=False):
            nonlocal date
            date = cfg["timestamps"].get(str(len(sums)), date)
            entry = ZipInfo(stem + "/" + name, tuple(date))
            entry.create_system = 0
            if isinstance(data, Path):
                entry.external_attr = 0x81B60000
                entry.file_size = data.stat().st_size
                entry.compress_type = ZIP_DEFLATED
                entry._compresslevel = 1
                h = sha256()
                with data.open("rb") as stream, z.open(entry, "w") as f:
                    while chunk := stream.read(1024 * 1024):
                        h.update(chunk)
                        f.write(chunk)
                sha = h.hexdigest()
            else:
                sha = sha256(data).hexdigest()
                z.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=1)
            if not last:
                sums.append(sha + "  " + name)

        if font:
            check(digest(BUILD / font), cfg["sf2_sha256"], font)
            put(font, BUILD / font)
        if plus:
            directory = BUILD / "Touhou-Basic-Plus"
            files = sorted(p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file())
            check(len(files), 13520, "Plus files")
            for name in files:
                put(name, (directory / name).read_bytes())
        for name, data in source_items():
            put(name, data)
        manifest = ("\n".join(sums) + "\n").encode("utf-8")
        check(sha256(manifest).hexdigest(), cfg["manifest"], stem + " contents")
        put("SHA256SUMS.txt", manifest, True)
    check(digest(archive), CONFIG["sha256"][archive.name], archive.name)
    if plus:
        with archive.open("rb") as f:
            for i in range(1, 4):
                part = DIST / (archive.name + f".{i:03}")
                with part.open("wb") as out:
                    for _ in range(225):
                        if not (chunk := f.read(4 * 1024**2)):
                            break
                        out.write(chunk)
                check(digest(part), CONFIG["sha256"][part.name], part.name)
            if f.read(1):
                raise ValueError("Unexpected trailing bytes")


if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    assemble("Touhou-Basic-Source-v3.0")
    if "--source-only" not in sys.argv:
        assemble("Touhou-Basic-Lite-v3.0", "Touhou-Basic-3-Lite.sf2")
        assemble("Touhou-Basic-v3.0", "Touhou-Basic-3.sf2")
        assemble("Touhou-Basic-Plus-v3.0", plus=True)
