#!/usr/bin/env python3
"""Build a native Sensus package: python build.py package."""
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "ihu"))
import manifest
import toolchain


def icon(path, size):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(
            ">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            inside = (x - size / 2) ** 2 + (y - size / 2) ** 2 < (size * .34) ** 2
            h = (size * .32 < x < size * .41 or size * .59 < x < size * .68 or
                 size * .45 < y < size * .55) and size * .28 < y < size * .72
            rows.extend((16, 25, 34, 255) if inside and h else
                        (109, 220, 207, 255) if inside else (0, 0, 0, 0))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
                     chunk(b"IDAT", zlib.compress(bytes(rows))) + chunk(b"IEND", b""))


def package():
    out = HERE / "build" / "ihu"
    sdk = HERE / "ihu" / "openihu"
    tc = toolchain.Ihu(str(sdk), str(out))
    tc.imports("coredll", [str(sdk / "spec" / "coredll.spec"),
                           str(HERE / "ihu" / "coredll_store.spec")])
    tc.cxx_imports("qt", str(HERE / "view" / "qt.imports"))
    objects = []
    for name in ("main", "shell", "tracker", "monitor"):
        obj = out / (name + ".o")
        subprocess.check_call(tc.cxx + tc.cflags + tc.cxxflags +
                              ["-Wall", "-Wextra", "-I", str(HERE / "view"), "-c",
                               str(HERE / "view" / (name + ".cpp")), "-o", str(obj)])
        objects.append(str(obj))
    conf = manifest.read_conf(str(HERE / "app.conf"))
    exe = tc.link(conf["ViewProcess"], objects, ["coredll", "qt"])
    pkg = HERE / "build" / "pkg"
    pkg.mkdir(parents=True, exist_ok=True)
    shutil.copytree(HERE / "qml", pkg / "qml", dirs_exist_ok=True)
    shutil.copy2(exe, pkg)
    for name in ("LICENSE.md", "THIRD-PARTY.md"):
        shutil.copy2(HERE / name, pkg)
    for name, size in (("app_pane.png", 256), ("icon.png", 128),
                       ("mini.png", 64), ("tile_icon.png", 256)):
        icon(pkg / name, size)
    manifest.write_manifest(conf, str(pkg / "ManifestFile.ini"))
    print(f"Built {pkg}")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["package"]):
        sys.exit(__doc__)
    package()
