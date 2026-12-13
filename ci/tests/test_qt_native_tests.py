import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from qt_native_tests import check_profile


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
