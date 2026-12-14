import argparse
import importlib.util
import json
import runpy
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("test_worker", Path(__file__).with_name("test_worker.py"))
helper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(helper)


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.worker = runpy.run_path(str(helper.script("worker.py")))["handle"].__globals__
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.paths = []
        files = patch.object(Path, "glob", side_effect=lambda _: iter(self.paths))
        files.start()
        self.addCleanup(files.stop)

    def model(self, source, target, tokenizer="sentencepiece.model"):
        path = self.folder / f"{source}_{target}.argosmodel"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("pack/metadata.json", json.dumps({"from_code": source, "to_code": target}))
            archive.writestr("pack/" + tokenizer, b"model")
            archive.writestr("pack/model/model.bin", b"model")
        self.paths.append(path)

    def run_request(self, source, target, texts):
        data = json.dumps(helper.request(target, *texts)).encode()
        with patch.dict(self.worker, language=lambda _: source):
            return json.loads(self.worker["response"](data))

    def test_direct_before_pivot(self):
        self.model("es", "en")
        self.model("en", "pt")
        self.model("es", "pt")
        steps = self.worker["route"]("es", "pt")
        self.assertEqual([self.worker["pair"](key) for key in steps], [("es", "pt")])

    def test_pivot_keeps_segments(self):
        self.model("es", "en")
        self.model("en", "ru")
        self.model("es", "ru", "bpe.model")
        calls = []

        def translate(texts, key):
            source, target = self.worker["pair"](key)
            calls.append((source, target))
            return [t + target if t.isalpha() else t for t in texts]

        with patch.dict(self.worker, translate=translate):
            result = self.run_request("es", "ru", ["Hola", "123", "🚀", "mundo"])
        self.assertEqual(calls, [("es", "en"), ("en", "ru")])
        self.assertEqual(result, {"texts": ["Holaenru", "123", "🚀", "mundoenru"]})

    def test_missing_leg_never_starts_translation(self):
        self.model("es", "en")
        self.model("ru", "en")
        with patch.dict(self.worker, translate=lambda *_: self.fail("translating without both models")):
            self.assertEqual(self.run_request("es", "ru", ["Hola"]), helper.MISSING)
            self.assertEqual(self.run_request("en", "ru", ["Hello"]), helper.MISSING)

    def test_malformed_archive_skipped(self):
        damaged = self.folder / "damaged.argosmodel"
        damaged.write_bytes(b"bad")
        self.paths.append(damaged)
        self.model("de", "en")
        steps = self.worker["route"]("de", "en")
        self.assertEqual([self.worker["pair"](key) for key in steps], [("de", "en")])

    def test_bad_intermediate_rejected(self):
        self.model("es", "en")
        self.model("en", "de")
        for intermediate in (["x" * (self.worker["MAX_TEXT"] + 1)], ["x", "y"], []):
            with patch.dict(self.worker, translate=lambda *_: intermediate):
                self.assertEqual(self.run_request("es", "de", ["Hola"]), helper.FAILED)

    def test_aliases_and_same_language(self):
        self.assertEqual(self.run_request("nb", "no", ["Hei"]), {"texts": ["Hei"]})
        self.assertEqual(self.run_request("tl", "fil", ["Kumusta"]), {"texts": ["Kumusta"]})
        self.model("no", "en")
        steps = self.worker["route"]("nb", "en")
        self.assertEqual([self.worker["pair"](key) for key in steps], [("nb", "en")])


class RealRouteTests(unittest.TestCase):
    def require_packs(self, language):
        for code in ("ru", language):
            for pair in (f"en_{code}", f"{code}_en"):
                if helper.MODELS is None or not any(helper.MODELS.glob(f"translate-{pair}-*.argosmodel")):
                    self.skipTest(f"Pass --models with Russian and {language} packs for this test.")

    def test_ukrainian(self):
        self.require_packs("uk")
        replies = helper.run_worker(helper.MODELS, [
            helper.request("uk", "Hello, how are you today?"),
            helper.request("en", "Завтра я йду в кіно."),
            helper.request("ru", "Доброго ранку! Як у тебе справи?"),
        ], audit=True)
        self.assertEqual(len(replies), 3)
        self.assertRegex(replies[0]["texts"][0].lower(), r"привіт|сьогодні")
        self.assertIn("tomorrow", replies[1]["texts"][0].lower())
        self.assertRegex(replies[2]["texts"][0].lower(), r"доброе|утро")

    def test_spanish_russian(self):
        self.require_packs("es")
        replies = helper.run_worker(helper.MODELS, [
            helper.request("ru", "Hola, ¿cómo estás hoy?", "123", "🚀"),
            helper.request("es", "Доброе утро! Как твои дела?"),
            helper.request("en", "Buenos días, ¿cómo estás hoy?"),
        ], audit=True)
        self.assertEqual(len(replies), 3)
        self.assertRegex(replies[0]["texts"][0], "[А-Яа-я]")
        self.assertEqual(replies[0]["texts"][1:], ["123", "🚀"])
        self.assertRegex(replies[1]["texts"][0].lower(), r"días|cómo|buen")
        self.assertRegex(replies[2]["texts"][0].lower(), r"morning|how|today")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tdesktop", type=Path, default=helper.TREE)
    parser.add_argument("--python", type=Path, default=Path(helper.PYTHON))
    parser.add_argument("--models", type=Path)
    args, other = parser.parse_known_args()
    helper.TREE = args.tdesktop.resolve()
    helper.PYTHON = args.python.absolute()
    helper.MODELS = args.models.resolve() if args.models else None
    unittest.main(argv=[sys.argv[0], *other])
