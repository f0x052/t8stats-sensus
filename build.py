#!/usr/bin/env python3
"""Build a native Sensus package, or a USB VBF: python build.py usb XX [PART]."""
import argparse
from pathlib import Path
import re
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
    if pkg.exists():
        shutil.rmtree(pkg)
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
    return pkg


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", choices=("package", "usb"), default="package")
    parser.add_argument("sw_version", nargs="?", help="USB update version: two uppercase letters")
    parser.add_argument("part", nargs="?", help="USB software part number (default: 31667039)")
    args = parser.parse_args(argv)
    if args.command == "usb":
        if not args.sw_version or not re.fullmatch(r"[A-Z]{2}", args.sw_version):
            parser.error("usb requires two uppercase version letters, for example: usb AB")
        if args.part is not None and not re.fullmatch(r"[0-9]{8}", args.part):
            parser.error("the USB software part number must contain exactly 8 digits")
    elif args.sw_version is not None or args.part is not None:
        parser.error("version letters and the software part number are only valid with usb")
    pkg = package()
    if args.command == "usb":
        conf = manifest.read_conf(str(HERE / "app.conf"))
        subprocess.check_call([
            sys.executable, str(HERE / "ihu" / "vbf.py"), "pack", str(pkg), str(HERE / "build" / "usb"),
            "--sw-version", args.sw_version, "--part", args.part or "31667039",
            "--app-version", conf["VersionName"],
        ])


if __name__ == "__main__":
    main()
