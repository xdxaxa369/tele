import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qt_native_tests as native
from qt_native_tests import check_profile


class NativeTargetTests(unittest.TestCase):
    def test_754_requires_the_full_platform_suite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cmake = root / "Telegram" / "CMakeLists.txt"
            cmake.parent.mkdir()
            declarations = "".join(f"include(cmake/{name}.cmake)\n" for name in (*native.TARGETS, "test_tor_mac"))
            for platform, system in (("win32", "nt"), ("linux", "posix"), ("darwin", "posix")):
                with self.subTest(platform=platform), patch.object(native, "os", SimpleNamespace(name=system)), \
                        patch.object(native, "sys", SimpleNamespace(platform=platform)):
                    cmake.write_text(declarations, encoding="utf-8")
                    targets = native.available_targets(root, root / "out", "v7.5.4")
                    self.assertEqual("test_update_verify" in targets, system != "nt")
                    self.assertEqual("test_tor_mac" in targets, platform == "darwin")
                    self.assertEqual("test_core_settings" in targets, system == "nt")
                    cmake.write_text(declarations.replace("test_export_formats", "other"), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "test_export_formats"):
                        native.available_targets(root, root / "out", "v7.5.4")


class FreshProfileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.profile = Path(tmp.name)
        (self.profile / "tdata").mkdir()

    def initialize(self):
        for name in ("settingss", "key_datas"):
            (self.profile / "tdata" / name).touch()

    def test_both_storage_files_are_required(self):
        for name in ("settingss", "key_datas"):
            with self.subTest(name=name):
                self.initialize()
                (self.profile / "tdata" / name).unlink()
                with self.assertRaisesRegex(ValueError, "initialize"):
                    check_profile(self.profile)

    def test_normal_storage_is_allowed(self):
        self.initialize()
        (self.profile / "tdata" / "cache").mkdir()
        with redirect_stdout(StringIO()):
            check_profile(self.profile)

    def test_diagnostics_rejected(self):
        self.initialize()
        for name in ("LOG.TXT", "log_start1.txt", "test_log.txt", "DebugLogs", "tdata/working",
                     "tdata/dumps", "tdata/freeze", "tdata/withdebug", "tdata/diagnostic.log",
                     "tdata/report.dmp", "tdata/crash.mdmp"):
            with self.subTest(name=name):
                path = self.profile / name
                path.touch()
                with self.assertRaisesRegex(ValueError, "diagnostic"):
                    check_profile(self.profile)
                path.unlink()
