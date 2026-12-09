import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qt_track_tele as tracker


class TeleTrackingTests(unittest.TestCase):
    def test_unchanged_patch_tree(self):
        warnings, summary = tracker.report("v1", "a", "v1", "a", "a")
        self.assertEqual(warnings, [])
        self.assertIn("match the recorded patch queue", summary)

    def test_new_release_even_when_patches_did_not_change(self):
        warnings, _ = tracker.report("v1", "a", "v2", "a", "a")
        self.assertEqual(len(warnings), 1)
        self.assertIn("stable", warnings[0])

    def test_same_tag_with_changed_patches(self):
        warnings, _ = tracker.report("v1", "a", "v1", "b", "b")
        self.assertEqual(len(warnings), 1)

    def test_unreleased_changes(self):
        warnings, _ = tracker.report("v1", "a", "v1", "a", "b")
        self.assertEqual(len(warnings), 1)
        self.assertIn("main", warnings[0])

    def test_two_distinct_updates(self):
        warnings, _ = tracker.report("v1", "a", "v2", "b", "c")
        self.assertEqual(len(warnings), 2)

    def test_missing_or_incomplete_tree_fails(self):
        for tree in ({"tree": []}, {"truncated": True, "tree": []}):
            with self.subTest(tree=tree), patch.object(tracker, "api", return_value=tree):
                with self.assertRaises(ValueError):
                    tracker.patch_tree("main")

    def test_missing_patch_in_its_submodule_fails(self):
        inventory = {"truncated": False, "tree": [{"type": "blob", "path": "ui/0001-feat-badge.patch"}]}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            folder = root / "patches" / "ui"
            folder.mkdir(parents=True)
            with patch.object(tracker, "api", return_value=inventory), patch.object(tracker, "ROOT", root):
                (folder.parent / "0001-feat-badge.patch").touch()
                with self.assertRaisesRegex(ValueError, "ui/feat-badge.patch"):
                    tracker.check_missing_patches("a")
                (folder / "0099-feat-badge.patch").touch()
                self.assertEqual(tracker.check_missing_patches("a"), 1)


if __name__ == "__main__":
    unittest.main()
