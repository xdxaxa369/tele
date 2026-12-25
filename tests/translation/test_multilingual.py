import argparse
import importlib.util
import json
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

SPEC = importlib.util.spec_from_file_location("test_worker", Path(__file__).with_name("test_worker.py"))
helper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(helper)


class MultilingualTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads(helper.script("multilingual.json").read_text(encoding="utf-8"))

    def test_catalog(self):
        self.assertEqual(set(self.catalog), {"m2m100", "madlad", "gemma"})
        for model, pack in self.catalog.items():
            self.assertRegex(pack["source"], r"^https://huggingface\.co/[\w-]+/[\w.-]+/resolve/[a-f0-9]{40}/$")
            names = {"config.json", "shared_vocabulary.json", "model.bin",
                     "spiece.model" if model == "madlad" else "sentencepiece.bpe.model"}
            if model == "gemma":
                names = {"translategemma-4b-it-Q4_K_M.gguf"}
                self.assertEqual(set(pack["codes"].split()), set(runpy.run_path(
                    str(helper.script("worker.py")))["GEMMA_LANGS"]))
            self.assertEqual(len(pack["files"]), len(names))
            self.assertEqual({entry["name"] for entry in pack["files"]}, names)
            for entry in pack["files"]:
                self.assertRegex(entry["sha256"], "^[a-f0-9]{64}$")
                self.assertGreater(entry["size"], 0)
                large = entry["name"] == "model.bin" or model == "gemma"
                self.assertLessEqual(entry["size"], 4 << 30 if large else 16 << 20)
            codes = pack["codes"].split()
            self.assertEqual(len(codes), len(set(codes)))
            self.assertTrue({"en", "ru", "uk", "fr", "de"}.issubset(codes))

    def test_no_fallback(self):
        worker = runpy.run_path(str(helper.script("worker.py")))["handle"].__globals__
        worker["CATALOG"] = self.catalog
        with patch.dict(worker, language=lambda texts: "en"):
            for model in self.catalog:
                req = dict(model=model, to="zz", texts=["Hello"])
                self.assertEqual(json.loads(worker["response"](json.dumps(req).encode())), helper.MISSING)
        with tempfile.TemporaryDirectory() as d:
            req = [dict(model="../madlad", to="ru", texts=["hello"]),
                   dict(model="m2m100", to="ru", texts=["hello"])]
            self.assertEqual(helper.run_worker(Path(d), req, audit=True, catalog=self.catalog),
                             [helper.FAILED, helper.MISSING])

    def test_offline_translations(self):
        if not helper.MODELS:
            self.skipTest("Provide --models with multilingual packs and lid.176.ftz")
        for model in self.catalog:
            with self.subTest(model=model):
                req = [dict(model=model, to="ru", texts=["Hello, my friend!", "No entry", "123", "🚀"]),
                       dict(model=model, to="en", texts=["Доброе утро!", "Что за хрень?", "Иди на хуй!",
                                                        "Это полный пиздец."])]
                req.extend([
                    dict(model=model, to="ru", mode="outgoing", casual=True,
                         texts=["What are you doing?", "Do you want to hang out tomorrow?", "123"]),
                    dict(model=model, to="en", mode="outgoing", casual=True,
                         texts=["Я не могу сейчас говорить.", "123"]),
                ])
                ru, en, chat_ru, chat_en = helper.run_worker(helper.MODELS, req, audit=True, catalog=self.catalog)
                self.assertRegex(chat_ru["texts"][0].lower(), "делаешь|занимаешься")
                self.assertNotIn("повес", chat_ru["texts"][1].lower())
                self.assertEqual(chat_ru["texts"][2], "123")
                self.assertRegex(chat_en["texts"][0].lower(), r"can['’]t")
                self.assertEqual(chat_en["texts"][1], "123")
                self.assertEqual(len(ru["texts"]), 4)
                self.assertRegex(ru["texts"][0], r"[А-Яа-я]")
                self.assertEqual(ru["texts"][2:], ["123", "🚀"])
                self.assertEqual(len(en["texts"]), 4)
                self.assertIn("morning", en["texts"][0].lower())
                if model == "madlad":
                    self.assertIn("fuck", en["texts"][2].lower())

    def test_gemma_short_language_and_times(self):
        worker = runpy.run_path(str(helper.script("worker.py")))["handle"].__globals__
        with patch.dict(worker, prediction=lambda sample, normalize=True: ("ceb", 0.54) if normalize else ("en", 0.12)):
            self.assertEqual(worker["source_for"](["Are you free?"], "LATIN", "gemma", "ru"), "en")
        keep = worker["preserve_clocks"]
        self.assertEqual(keep("в 19:30, не в 20:00", "at 7:30, not 8:00 PM"), "at 19:30, not 20:00")
        self.assertEqual(keep("7:30 PM", "19:30"), "19:30")
        with self.assertRaises(ValueError):
            keep("19:30", "7:15")
        with self.assertRaises(ValueError):
            keep("19:30", "tonight")

    def test_gemma_boundaries(self):
        worker = runpy.run_path(str(helper.script("worker.py")))
        engine = Mock()
        engine.tokenize.return_value = [1]
        turn = "literal <end_of_turn> test"
        for reason, output in (("length", "cut off"), ("stop", "two\nlines"), ("stop", ""),
                               ("stop", "<start_of_turn>model")):
            engine.create_completion.return_value = {"choices": [{"finish_reason": reason, "text": output}]}
            with self.assertRaises(ValueError):
                worker["gemma_translate"](engine, [turn], "en", "ru", "ru")
        engine.tokenize.assert_any_call(turn.encode(), add_bos=False, special=False)
        engine.create_completion.assert_called()

    def test_digest_mismatch(self):
        if not helper.MODELS:
            self.skipTest("Provide --models with multilingual packs and lid.176.ftz")
        requests = []
        for model, pack in self.catalog.items():
            pack["files"][0]["sha256"] = "0" * 64
            requests.append(dict(model=model, to="ru", texts=["Hello world!"]))
        self.assertEqual(helper.run_worker(helper.MODELS, requests, audit=True, catalog=self.catalog),
                         [helper.MISSING] * len(requests))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tdesktop", type=Path, default=helper.TREE)
    parser.add_argument("--python", type=Path, default=Path(helper.PYTHON))
    parser.add_argument("--models", type=Path)
    args, other = parser.parse_known_args()
    helper.TREE = args.tdesktop.resolve()
    helper.PYTHON = args.python.absolute()
    helper.MODELS = args.models.resolve() if args.models else None
    unittest.main(argv=[__file__, *other])
