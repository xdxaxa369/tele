import argparse
import hashlib
import json
import runpy
import sys
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

TREE = Path(__file__).resolve().parents[3] / "tdesktop"
MODELS = None


def unique_object(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate entry in the translation catalog")
    return result


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resources = TREE / "Telegram" / "Resources"
        cls.folder = cls.resources / "tele" / "translate"
        cls.worker = runpy.run_path(str(cls.folder / "worker.py"))
        cls.catalog = json.loads((cls.folder / "packs.json").read_text(encoding="utf-8"),
                                 object_pairs_hook=unique_object)

    def test_pack_pairs(self):
        self.assertIsInstance(self.catalog, dict)
        self.assertLessEqual(len(self.catalog) * 2, 128)
        self.assertNotIn("en", self.catalog)
        expected = {"ru", "es", "uk", "de", "fr", "it", "pt", "ar", "hi", "zh", "ja", "tr"}
        self.assertFalse(expected.difference(self.catalog))
        hashes = set()
        for language, entries in self.catalog.items():
            with self.subTest(language=language):
                self.assertRegex(language, r"\A[a-z]{2}\Z")
                self.assertEqual(self.worker["canonical"](language), language)
                self.assertIsInstance(entries, list)
                self.assertEqual(len(entries), 2)
                for entry, direction in zip(entries, (f"en_{language}", f"{language}_en")):
                    self.assertIsInstance(entry, dict)
                    self.assertEqual(set(entry), {"name", "size", "sha256"})
                    filename = rf"\Atranslate-{direction}-[0-9]+(?:_[0-9]+){{1,2}}\.argosmodel\Z"
                    self.assertRegex(entry["name"], filename)
                    self.assertIs(type(entry["size"]), int)
                    self.assertGreater(entry["size"], 1024 * 1024)
                    self.assertLessEqual(entry["size"], self.worker["MAX_ARCHIVE"])
                    self.assertRegex(entry["sha256"], r"\A[0-9a-f]{64}\Z")
                    self.assertNotIn(entry["sha256"], hashes)
                    hashes.add(entry["sha256"])

    def test_setup_installs_detector_only(self):
        files = runpy.run_path(str(self.folder / "setup.py"))["FILES"]
        self.assertEqual(len(files), 1)
        _, url, size, digest = files[0]
        self.assertEqual(url, "https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.ftz")
        self.assertEqual(size, 938013)
        self.assertEqual(digest, self.worker["DETECTOR_SHA256"])

    def test_embedded_catalog(self):
        qrc = self.resources / "qrc" / "telegram" / "telegram.qrc"
        root = ET.parse(qrc)
        entries = root.findall("./qresource[@prefix='/tele']/file[@alias='translate/packs.json']")
        self.assertEqual(len(entries), 1)
        self.assertEqual((qrc.parent / entries[0].text.strip()).resolve(), self.folder / "packs.json")

    def test_local_models(self):
        if MODELS is None:
            self.skipTest("Pass --models to verify downloaded packs.")
        self.assertTrue(MODELS.is_dir())
        available = {path.name: path for path in MODELS.glob("*.argosmodel")}
        self.assertTrue(any(e["name"] in available for pair in self.catalog.values() for e in pair),
                        "No catalog models in the supplied folder")
        for language, entries in self.catalog.items():
            for entry, direction in zip(entries, (("en", language), (language, "en"))):
                path = available.get(entry["name"])
                if path is None:
                    continue
                with self.subTest(model=path.name):
                    key = self.worker["local_file"](path, self.worker["MAX_ARCHIVE"])
                    self.assertEqual(key[2], entry["size"])
                    with path.open("rb") as source:
                        self.assertEqual(hashlib.file_digest(source, "sha256").hexdigest(), entry["sha256"])
                    self.assertEqual(self.worker["pair"](key), direction)
                    with zipfile.ZipFile(path) as archive:
                        root = self.worker["metadata"](archive)[0]
                        self.assertTrue(any(name.startswith(root + "model/") and "vocabulary." in name
                                            for name in archive.namelist()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tdesktop", type=Path, default=TREE)
    parser.add_argument("--models", type=Path)
    args, other = parser.parse_known_args()
    TREE = args.tdesktop.resolve()
    MODELS = args.models.resolve() if args.models else None
    unittest.main(argv=[sys.argv[0], *other])
