import contextlib
import io
import ntpath
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import build
from ihu import manifest, vbf


class UsbPackageTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.pkg = self.root / "pkg"
        self.pkg.mkdir()
        (self.root / "ihu").mkdir()
        shutil.copyfile(build.HERE / "ihu" / "vbf.py", self.root / "ihu" / "vbf.py")
        shutil.copyfile(build.HERE / "app.conf", self.root / "app.conf")
        self.conf = manifest.read_conf(str(self.root / "app.conf"))
        manifest.write_manifest(self.conf, str(self.pkg / "ManifestFile.ini"))
        (self.pkg / self.conf["ViewProcess"]).write_bytes(b"MZ" + bytes(range(256)) * 8)
        (self.pkg / "qml").mkdir()
        (self.pkg / "qml" / "main.qml").write_text("import QtQuick 2.0\nItem {}\n")
        for name in ("app_pane.png", "icon.png", "mini.png", "tile_icon.png"):
            build.icon(self.pkg / name, 8)

    def build_usb(self, *args):
        with patch.object(build, "HERE", self.root), patch.object(build, "package", return_value=self.pkg):
            build.main(["usb", *args])
        files = list((self.root / "build" / "usb").glob("*.vbf"))
        self.assertEqual(len(files), 1)
        return files[0].read_bytes()

    def test_usb_build_preserves_files_and_installs_both_icon_slots(self):
        for part in (None, "32218469"):
            with self.subTest(part=part):
                data = self.build_usb("AB", *([part] if part else []))
                header, _, modules, payload = vbf.check(data)
                self.assertIn('sw_part_number = "%s"' % (part or "31667039"), header)
                self.assertIn('sw_version = "AB"', header)
                paths = [ntpath.normpath(ntpath.join(module["P"], name))
                         for module in modules for name, _, _ in module["files"]]
                installed = dict(zip(paths, payload))
                self.assertEqual(len(installed), len(payload))
                pid = "0x%08X" % int(self.conf["PackageID"], 0)
                expected = {
                    ntpath.join("HDD3", "Qt", pid, "app", str(path.relative_to(self.pkg)).replace("/", "\\")):
                    path.read_bytes() for path in self.pkg.rglob("*") if path.is_file()
                }
                for slot, icon in (("APPICON", "app_pane.png"), ("OTAICON", "icon.png")):
                    expected[ntpath.join("SD", "Qt", slot, pid + "001.png")] = (self.pkg / icon).read_bytes()
                self.assertIn(ntpath.join("HDD3", "Qt", pid, "data", "placeholder.txt"), installed)
                del installed[ntpath.join("HDD3", "Qt", pid, "data", "placeholder.txt")]
                self.assertEqual(installed, expected)

    def test_invalid_usb_arguments_fail_before_compilation(self):
        cases = (["usb"], ["usb", "ab"], ["usb", "A1"], ["usb", "ABC"],
                 ["usb", "AA\n"], ["usb", "AA", "123"], ["usb", "AA", "12345678\n"],
                 ["package", "AA"])
        for args in cases:
            with self.subTest(args=args), patch.object(build, "package") as package:
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                    build.main(args)
                self.assertEqual(error.exception.code, 2)
                package.assert_not_called()

    def test_native_package_drops_stale_generated_files(self):
        output = self.root / "build" / "pkg"
        output.mkdir(parents=True)
        (output / "stale.txt").write_text("must not be installed")
        shutil.copytree(self.pkg / "qml", self.root / "qml")
        for name in ("LICENSE.md", "THIRD-PARTY.md"):
            shutil.copyfile(build.HERE / name, self.root / name)
        with patch.object(build, "HERE", self.root), patch.object(build.toolchain, "Ihu") as toolchain:
            toolchain.return_value.link.return_value = str(self.pkg / self.conf["ViewProcess"])
            with patch.object(build.subprocess, "check_call"), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(build.package(), output)
        self.assertFalse((output / "stale.txt").exists())
        self.assertEqual((output / self.conf["ViewProcess"]).read_bytes(),
                         (self.pkg / self.conf["ViewProcess"]).read_bytes())

    def test_missing_manifest_icon_prevents_output(self):
        (self.pkg / "app_pane.png").unlink()
        output = self.root / "usb"
        result = subprocess.run([
            sys.executable, str(self.root / "ihu" / "vbf.py"), "pack", str(self.pkg), str(output),
            "--sw-version", "AB",
        ], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("is not in the package", result.stderr)
        self.assertFalse(output.exists())

    def test_changed_container_fails_verification(self):
        data = bytearray(self.build_usb("AB"))
        data[-1] ^= 1
        with self.assertRaisesRegex(ValueError, "file_checksum does not match"):
            vbf.check(bytes(data))
