import argparse
import contextlib
import importlib.util
import io
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TREE = Path(__file__).resolve().parents[3] / "tdesktop"


class GemmaSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = TREE / "Telegram" / "Resources" / "tele" / "translate" / "setup.py"
        spec = importlib.util.spec_from_file_location("qt_setup", script)
        cls.installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.installer)

    def setUp(self):
        home = self.enterContext(tempfile.TemporaryDirectory())
        self.home = Path(home).resolve()
        self.folder = self.home / ".quantum-tele" / "translation" / "venv"
        self.marker = self.folder / ".qt-gemma"
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(patch.object(self.installer.venv, "create"))
        self.enterContext(patch.object(self.installer, "fetch"))
        self.enterContext(patch.object(sys, "version_info", (3, 12)))
        self.enterContext(patch.object(sys, "platform", "linux"))
        self.machine = self.enterContext(patch.object(self.installer.platform, "machine", return_value="x86_64"))
        self.run = self.enterContext(patch.object(self.installer.subprocess, "run"))
        self.run.side_effect = self.inspect_command

    def inspect_command(self, command, **kwargs):
        self.assertTrue(kwargs["check"])
        self.assertEqual(command[1:3], ["-I", "-B"])
        if "pip" in command:
            for flag in ("--isolated", "--no-deps", "--only-binary=:all:", "--require-hashes"):
                self.assertIn(flag, command)
            self.assertEqual(kwargs["env"]["PIP_CONFIG_FILE"], os.devnull)
            self.assertEqual(command[command.index("--index-url") + 1], "https://pypi.org/simple")
            self.pins = Path(command[-1]).read_text(encoding="ascii").splitlines()
            for line in self.pins:
                self.assertRegex(line, r"^[^ ]+( --hash=sha256:[0-9a-f]{64})+$")
        else:
            self.assertIn("-c", command)
            self.imports = command[-1]
            if "llama_cpp" in self.imports:
                self.assertFalse(self.marker.exists())

    def test_default_and_existing_install(self):
        self.installer.setup(self.home)
        self.assertFalse(self.marker.exists())
        self.assertEqual({line.split()[0] for line in self.pins}, set(self.installer.WHEELS))
        self.assertNotIn("llama_cpp", self.imports)
        self.installer.setup(self.home, gemma=True)
        self.assertEqual(self.marker.read_bytes(), b"QT")
        self.assertIn("llama_cpp", self.imports)
        self.installer.setup(self.home)
        self.assertEqual(self.marker.read_bytes(), b"QT")
        self.assertNotIn("llama_cpp", self.imports)
        self.assertEqual({line.split()[0] for line in self.pins}, set(self.installer.WHEELS))

    def test_exported_setup(self):
        exporter = TREE / "Telegram" / "SourceFiles" / "tele" / "tele_translate_packs.cpp"
        cpp = exporter.read_text(encoding="utf-8")
        self.assertIn('gemma ? QStringLiteral("QT-TranslateGemma.py") : QStringLiteral("QT-translate.py")', cpp)
        self.assertIn('bytes.replace("INSTALL_GEMMA = False", "INSTALL_GEMMA = True")', cpp)
        script = Path(self.installer.__file__).read_text(encoding="utf-8")
        self.assertEqual(script.count("INSTALL_GEMMA = False"), 1)
        self.installer.setup(self.home)
        renamed = self.home / "renamed.py"
        self.enterContext(patch.object(Path, "home", return_value=self.home))
        self.enterContext(patch.object(self.installer.urllib.request, "urlopen", side_effect=AssertionError))
        _, url, size, digest = self.installer.FILES[0]
        detector = self.folder.parent / "models" / url.rsplit("/", 1)[1]
        detector.write_bytes(bytes(size))
        hashed = self.enterContext(patch.object(self.installer.hashlib, "file_digest"))
        hashed.return_value.hexdigest.return_value = digest
        for newline in ("\n", "\r\n"):
            for gemma in (False, True):
                data = script.replace("INSTALL_GEMMA = False", f"INSTALL_GEMMA = {gemma}")
                renamed.write_text(data, encoding="utf-8", newline=newline)
                for flag in (False, True):
                    args = [str(renamed)] + (["--gemma"] if flag else [])
                    with self.subTest(newline=newline, gemma=gemma, flag=flag), patch.object(sys, "argv", args):
                        self.marker.unlink(missing_ok=True)
                        runpy.run_path(str(renamed), run_name="__main__")
                        self.assertEqual(self.marker.is_file(), gemma or flag)
                        self.assertEqual("llama_cpp" in self.imports, gemma or flag)
                        self.assertEqual(any("llama_cpp_python" in pin for pin in self.pins), gemma or flag)

    def test_platform_wheels(self):
        for system, machine, backend, tag in (
            ("win32", "AMD64", "vulkan", "win_amd64"),
            ("linux", "x86_64", "vulkan", "manylinux2014_x86_64.manylinux_2_17_x86_64"),
            ("darwin", "arm64", "metal", "macosx_11_0_arm64"),
        ):
            with self.subTest(system=system), patch.object(sys, "platform", system):
                self.machine.return_value = machine
                self.installer.setup(self.home, gemma=True)
                urls = [line.split()[0] for line in self.pins if "://" in line]
                self.assertEqual(urls, [
                    f"https://github.com/abetlen/llama-cpp-python/releases/download/v0.3.38-{backend}/"
                    f"llama_cpp_python-0.3.38-py3-none-{tag}.whl"
                ])
                packages = {line.split("==")[0] for line in self.pins if "==" in line}
                self.assertTrue({"diskcache", "jinja2", "markupsafe", "numpy", "typing-extensions"} <= packages)
                self.assertEqual(self.marker.read_bytes(), b"QT")

    def test_unsupported_platform(self):
        with patch.object(sys, "platform", "darwin"), self.assertRaises(RuntimeError):
            self.installer.setup(self.home, gemma=True)
        self.run.assert_not_called()
        self.assertFalse(self.marker.exists())

    def test_import_or_install_failure_leaves_no_marker(self):
        for failure in (0, 1):
            with self.subTest(failure=failure):
                self.installer.setup(self.home, gemma=True)
                self.run.side_effect = [None] * failure + [subprocess.CalledProcessError(1, "python")]
                with self.assertRaises(subprocess.CalledProcessError):
                    self.installer.setup(self.home, gemma=True)
                self.assertFalse(self.marker.exists())
                self.assertEqual((self.folder / ".qt-translation").read_bytes(), b"QT")
                self.run.side_effect = self.inspect_command

    def test_unrelated_environment_is_untouched(self):
        self.folder.mkdir(parents=True)
        self.marker.write_bytes(b"other")
        with self.assertRaises(RuntimeError):
            self.installer.setup(self.home, gemma=True)
        self.assertEqual(self.marker.read_bytes(), b"other")
        self.run.assert_not_called()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tdesktop", type=Path, default=TREE)
    args, other = parser.parse_known_args()
    TREE = args.tdesktop.resolve()
    unittest.main(argv=[sys.argv[0], *other])
