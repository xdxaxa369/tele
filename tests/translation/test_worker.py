import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

TREE = Path(__file__).resolve().parents[3] / "tdesktop"
PYTHON = sys.executable
MODELS = None
MISSING = {"error": "missing"}
FAILED = {"error": "failed"}


def script(name):
    return TREE / "Telegram" / "Resources" / "tele" / "translate" / name


def request(target, *texts):
    return {"to": target, "texts": texts}


def run_worker(models, requests, tail=b"", audit=False, catalog=None):
    program = script("worker.py").read_text(encoding="utf-8")
    if audit:
        program = """
import os
import sys
def reject_network_and_writes(event, args):
    if event.startswith(("socket.", "subprocess.", "os.system", "os.spawn", "os.exec")):
        raise PermissionError()
    if event == "open" and args[2] & 3 and args[0] != os.devnull:
        raise PermissionError()
sys.addaudithook(reject_network_and_writes)
""" + program
    command = [str(PYTHON), "-I", "-B", "-u", "-c", program, str(models)]
    if catalog is not None:
        command.append(json.dumps(catalog))
    if len(subprocess.list2cmdline(command)) >= 32767:
        raise AssertionError("Worker exceeds the Windows command-line limit.")
    data = b"".join(json.dumps(r, ensure_ascii=False).encode() + b"\n" for r in requests)
    result = subprocess.run(command, input=data + tail, capture_output=True, timeout=90, check=True)
    for line in result.stderr.splitlines():
        if not line or (catalog and "gemma" in catalog and line.startswith((
                b"ggml_vulkan:", b"llama_kv_cache_iswa:", b"ggml_metal_", b"ggml_cuda_init:"))):
            continue
        raise AssertionError("Unexpected worker diagnostics.")
    return [json.loads(line) for line in result.stdout.splitlines()]


class SetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("qt_setup", script("setup.py"))
        cls.setup = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.setup)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve()
        self.data = b"test pack"
        self.args = (self.folder, "Test", "https://example.invalid/model",
                     len(self.data), hashlib.sha256(self.data).hexdigest())
        self.path = self.folder / "model"
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.urlopen = self.enterContext(patch.object(self.setup.urllib.request, "urlopen"))

    def source(self, data):
        stream = io.BytesIO(data)
        stream.status = 200
        stream.url = self.args[2]
        self.urlopen.return_value = stream

    def test_integrity_and_reuse(self):
        self.source(self.data)
        self.setup.fetch(*self.args)
        self.assertEqual(self.path.read_bytes(), self.data)
        self.setup.fetch(*self.args)
        self.urlopen.assert_called_once()

    def test_bad_download_and_interruption(self):
        self.path.write_bytes(b"old")
        for data in (b"short", self.data + b"!", b"x" * len(self.data)):
            self.source(data)
            with self.assertRaises(RuntimeError):
                self.setup.fetch(*self.args)
        self.urlopen.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.setup.fetch(*self.args)
        self.assertEqual(self.path.read_bytes(), b"old")
        self.assertEqual(list(self.folder.iterdir()), [self.path])

    def test_existing_environment(self):
        with self.assertRaises(RuntimeError):
            self.setup.install_engine(self.folder)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_only_pinned_wheels(self):
        with patch.object(self.setup.venv, "create"), patch.object(self.setup.subprocess, "run") as run:
            def verify(command, **kwargs):
                if "pip" not in command:
                    return
                for option in ("--require-hashes", "--isolated", "--only-binary=:all:", "--no-deps"):
                    self.assertIn(option, command)
                self.assertEqual(kwargs["env"]["PIP_CONFIG_FILE"], os.devnull)
                pins = Path(command[-1]).read_text(encoding="ascii").splitlines()
                self.assertEqual(len(pins), len(self.setup.WHEELS))
                for line in pins:
                    self.assertRegex(line, r"^[\w-]+==[0-9.]+( --hash=sha256:[0-9a-f]{64})+$")
            run.side_effect = verify
            self.setup.install_engine(self.folder / "venv")
            self.assertEqual(run.call_count, 2)


class WorkerTests(unittest.TestCase):
    def test_bad_requests_and_missing_detector(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp).resolve()
            requests = [
                request("ru", "Hello"),
                request("ru", "123", "🚀"),
                request("ru", "line\nbreak"),
                request("ru", "a" * 32769),
                request("ru", *(["x"] * 513)),
                request("RU", "hello"), {}, None,
            ]
            self.assertEqual(run_worker(directory, requests, b'{"to":"ru"'),
                             [MISSING, {"texts": ["123", "🚀"]}] + [FAILED] * 7)
            self.assertEqual(run_worker(directory, [], b"x" * 262145 + b"\n"), [FAILED])

    def test_bad_archive(self):
        worker = runpy.run_path(str(script("worker.py")))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.argosmodel"
            for member in ("../metadata.json", "other/sub/metadata.json", "other/metadata.json"):
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr(member, b" " * 65537)
                with zipfile.ZipFile(path) as archive, self.assertRaises(ValueError):
                    worker["metadata"](archive)

    def test_ctrl_c(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(sys, "stdin") as stdin:
            stdin.buffer.readline.side_effect = KeyboardInterrupt
            with patch.object(sys, "argv", ["worker.py", str(Path(temp).resolve())]), patch("os.chdir"):
                runpy.run_path(str(script("worker.py")), run_name="__main__")

    def test_image_and_outgoing_routes(self):
        if MODELS is None:
            self.skipTest("Provide --models and --python to test offline image and outgoing translation.")
        short = ["thanks bro", "hey man", "wait", "im good", "goodnight"]
        samples = [dict(request("ru", text), mode="outgoing") for text in short]
        samples.extend([
            dict(request("en", "New mail", "Доброе утро!", "12:45 PM", "123"), mode="image"),
            dict(request("ru", "Привет", "How are you today?", "123"), mode="outgoing"),
            dict(request("en", "Привет, how are you today?"), mode="outgoing"),
            dict(request("en", "Новый день", "مرحبا كيف حالك اليوم؟"), mode="image"),
            dict(request("en", "Good morning", "12:45 PM"), mode="image"),
            dict(request("ru", "Привет мир"), mode="outgoing"),
            dict(request("ru", "Bonjour mon ami"), mode="outgoing"),
            dict(request("en", "Hello"), mode="other"),
        ])
        results = run_worker(MODELS, samples, audit=True)
        for text, response in zip(short, results[:len(short)], strict=True):
            self.assertRegex(response["texts"][0], "[А-Яа-я]", text)
        mail, mixed, single, partial, unchanged, same, unavailable, invalid = results[len(short):]
        self.assertEqual(mail["texts"][0], "New mail")
        self.assertIn("morning", mail["texts"][1].lower())
        self.assertEqual(mail["texts"][2:], ["12:45 PM", "123"])
        self.assertEqual(mixed["texts"][0], "Привет")
        self.assertRegex(mixed["texts"][1], "[А-Яа-я]")
        self.assertEqual(mixed["texts"][2], "123")
        self.assertNotRegex(single["texts"][0], "[А-Яа-я]")
        self.assertTrue(single["texts"][0].endswith("how are you today?"))
        self.assertIn("day", partial["texts"][0].lower())
        self.assertEqual(partial["texts"][1], "مرحبا كيف حالك اليوم؟")
        self.assertEqual(unchanged["texts"], ["Good morning", "12:45 PM"])
        self.assertEqual(same["texts"], ["Привет мир"])
        self.assertEqual(unavailable, MISSING)
        self.assertEqual(invalid, FAILED)

    def test_casual_wording(self):
        worker = runpy.run_path(str(script("worker.py")))
        en = worker["conversational_english"]
        self.assertEqual(en("I am sure you will like it."), "I'm sure you'll like it.")
        self.assertEqual(en("I will not go."), "I won't go.")
        self.assertEqual(en("Yes, I am."), "Yes, I am.")
        choose = worker["conversational_russian"]
        best = "Вы не придете в 7?"
        informal = "Ты не придешь в 7?"
        self.assertEqual(choose("Won't you come at 7?", best, [
            "Ты придешь в 7?", "Ты не придешь в 8?", "Ты не придешь в 7, Саша?", informal]), informal)
        for plural in ["you guys", "all of you", "you both", "everyone", "you two"]:
            self.assertEqual(choose(plural, best, [informal]), best)

    def test_casual_is_outgoing_only(self):
        worker = runpy.run_path(str(script("worker.py")))["handle"].__globals__
        calls = []

        def render(texts, source, target, model, tone):
            calls.append(tone)
            return ["перевод"]

        with patch.dict(worker, language=lambda _: "en", source_for=lambda *_: "en", multilingual=render):
            for mode, flag in (("text", True), ("image", True), ("outgoing", False),
                               ("outgoing", "yes"), ("outgoing", True)):
                req = dict(request("ru", "Hello"), mode=mode, model="m2m100", casual=flag)
                worker["handle"](json.dumps(req).encode())
            worker["convert"](["Hello"], "en", "fr", "m2m100", True, True)
            self.assertEqual(worker["convert"](["Hello"], "en", "en", "m2m100", True, True), ["Hello"])
        self.assertEqual(calls, ["", "", "", "", "ru", ""])

    def test_casual_real(self):
        if not MODELS:
            self.skipTest("Provide --models to run offline chat examples.")
        replies = run_worker(MODELS, [
            dict(request("ru", "How are you?", "123", "🚀"), mode="outgoing", casual=True),
            dict(request("en", "Привет!", "Ты где?"), mode="outgoing", casual=True),
            dict(request("ru", "Привет"), mode="outgoing", casual=True),
            dict(request("ru", "wyd?"), mode="outgoing", casual=True),
        ], audit=True)
        self.assertEqual(replies, [
            {"texts": ["Как дела?", "123", "🚀"]}, {"texts": ["Hey!", "Where are you?"]},
            {"texts": ["Привет"]}, {"texts": ["Что делаешь?"]}])

    def test_real_english_russian(self):
        if MODELS is None:
            self.skipTest("Provide --models and --python to test real English and Russian packs.")
        samples = [
            request("ru", "Hello world!"),
            request("en", "Привет, мир!"),
            request("ru", "Hello", "world", "123", "🚀"),
            request("ru", "How are you?"),
            request("en", "Привет"),
            request("en", "Hello"),
            request("zz", "Hello world!"),
            request("xx", "Привет, мир!"),
            request("ru", "Hello world! " * 70 + "This is the final sentence."),
            request("ru", "Hi!"),
            request("en", "Доброе утро!"),
            request("en", "Иди на хуй!"),
            request("ru", "What the fuck?"),
        ]
        replies = run_worker(MODELS, samples, audit=True)
        self.assertEqual(len(replies), len(samples))
        self.assertIn("привет", replies[0]["texts"][0].lower())
        self.assertIn("world", replies[1]["texts"][0].lower())
        self.assertEqual(len(replies[2]["texts"]), 4)
        self.assertEqual(replies[2]["texts"][2:], ["123", "🚀"])
        self.assertIn("как", replies[3]["texts"][0].lower())
        self.assertTrue(replies[4]["texts"][0].isascii())
        self.assertEqual(replies[5], {"texts": ["Hello"]})
        self.assertEqual(replies[6:8], [MISSING, MISSING])
        self.assertIn("предложен", replies[8]["texts"][0].lower())
        self.assertRegex(replies[9]["texts"][0], "[А-Яа-я]")
        self.assertIn("morning", replies[10]["texts"][0].lower())
        self.assertIn("fuck", replies[11]["texts"][0].lower())
        self.assertIn("ху", replies[12]["texts"][0].lower())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tdesktop", type=Path, default=TREE)
    parser.add_argument("--python", type=Path, default=Path(PYTHON))
    parser.add_argument("--models", type=Path)
    args, other = parser.parse_known_args()
    TREE = args.tdesktop.resolve()
    PYTHON = args.python.absolute()
    MODELS = args.models.resolve() if args.models else None
    unittest.main(argv=[sys.argv[0], *other])
