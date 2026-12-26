import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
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

    def test_main_commit_change_outside_the_patch_queue(self):
        reviewed, head = "2" * 40, "3" * 40
        warnings, summary = tracker.report("v1", "a", "v1", "a", "a", reviewed, head)
        self.assertEqual(len(warnings), 1)
        self.assertIn("main", warnings[0])
        self.assertIn(f"https://github.com/{tracker.REPO}/compare/{reviewed}...{head}", summary)
        warnings, summary = tracker.report("v1", "a", "v1", "a", "a", head, head)
        self.assertEqual(warnings, [])
        self.assertNotIn("/compare/", summary)

    def test_changed_main_queue_has_one_warning_and_full_review_link(self):
        warnings, summary = tracker.report("v1", "a", "v1", "a", "b", "1" * 40, "2" * 40)
        self.assertEqual(len(warnings), 1)
        self.assertIn("different patch queue", warnings[0])
        self.assertIn("/compare/", summary)

    def test_current_and_historical_pins(self):
        tree, head = "a" * 40, "b" * 40
        self.assertEqual(tracker.read_pin(f"v1 {tree} {head}\n"), ("v1", tree, head))
        self.assertEqual(tracker.read_pin(f"v1 {tree}\n"), ("v1", tree, None))
        for line in ("", "v1", "v1 short", f"v1 {tree} short", f"v1 {tree} {head} extra"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                tracker.read_pin(line)

    def test_main_tree_is_read_at_the_reported_commit(self):
        tree, reviewed, head = "a" * 40, "b" * 40, "c" * 40
        responses = {"releases/latest": {"tag_name": "v1"}, "git/ref/heads/main": {"object": {"sha": head}}}
        with tempfile.TemporaryDirectory() as directory, patch.object(tracker, "ROOT", Path(directory)), \
                patch.object(tracker, "check_missing_patches", return_value=(1, 0, 9)), \
                patch.object(tracker, "api", side_effect=responses.__getitem__), \
                patch.object(tracker, "patch_tree", return_value=tree) as trees, \
                patch.object(tracker.os, "environ", {"GITHUB_STEP_SUMMARY": ""}), redirect_stdout(StringIO()) as output:
            (tracker.ROOT / "TELE_UPSTREAM").write_text(f"v1 {tree} {reviewed}")
            tracker.main()
        self.assertEqual([call.args for call in trees.call_args_list], [("v1",), (head,)])
        self.assertIn(f"/compare/{reviewed}...{head}", output.getvalue())
        self.assertIn("carries 1 of 10", output.getvalue())
        self.assertIn("intentionally excludes 9", output.getvalue())
        self.assertNotIn("wrapped-table-text", output.getvalue())

    def test_github_transport_failure_retries_once(self):
        failed = subprocess.CompletedProcess([], 1, b"", b"error connecting to api.github.com")
        with patch.object(tracker.subprocess, "run", return_value=failed), patch.object(tracker.time, "sleep"), \
                patch.object(tracker.subprocess, "check_output", return_value=b"ok") as retry:
            self.assertEqual(tracker.github_api("endpoint"), b"ok")
            retry.assert_called_once_with(["gh", "api", "endpoint"])
            retry.side_effect = subprocess.CalledProcessError(1, [])
            with self.assertRaises(subprocess.CalledProcessError):
                tracker.github_api("endpoint")
            self.assertEqual(retry.call_count, 2)

    def test_github_http_failure_is_not_retried(self):
        failed = subprocess.CompletedProcess([], 1, b"", b"HTTP 403")
        with patch.object(tracker.subprocess, "run", return_value=failed), \
                patch.object(tracker.subprocess, "check_output") as retry, redirect_stderr(StringIO()):
            with self.assertRaises(subprocess.CalledProcessError):
                tracker.github_api("endpoint")
            retry.assert_not_called()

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
            with patch.object(tracker, "api", return_value=inventory), patch.object(tracker, "ROOT", root), \
                    patch.object(tracker, "raw_file") as fetch:
                (folder.parent / "0001-feat-badge.patch").touch()
                with self.assertRaisesRegex(ValueError, "ui/feat-badge.patch"):
                    tracker.check_missing_patches("a")
                (folder / "0099-feat-badge.patch").touch()
                self.assertEqual(tracker.check_missing_patches("a"), (1, 0, 0))
                fetch.assert_not_called()

    def test_only_reviewed_tele_33_exclusions_are_accepted(self):
        files = tracker.TELE_33_EXCLUSIONS
        self.assertEqual({int(Path(path).name[:4]) for path in files}, {396, 397, 400, 409, 410, 413, 414, 415, 440})
        rows = [{"type": "blob", "path": path, "sha": sha} for path, sha in files.items()]
        rows.append({"type": "blob", "path": "tdesktop/0401-fix-kept-messages.patch"})
        with tempfile.TemporaryDirectory() as directory, patch.object(tracker, "ROOT", Path(directory)), \
                patch.object(tracker, "api", return_value={"truncated": False, "tree": rows}):
            local = tracker.ROOT / "patches" / "tdesktop"
            local.mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, "fix-kept-messages"):
                tracker.check_missing_patches(tracker.TELE_33_TREE)
            (local / "0010-fix-kept-messages.patch").touch()
            self.assertEqual(tracker.check_missing_patches(tracker.TELE_33_TREE), (1, 0, 9))
            with self.assertRaises(ValueError):
                tracker.check_missing_patches("a" * 40)
            (local / Path(rows[0]["path"]).name).touch()
            self.assertEqual(tracker.check_missing_patches(tracker.TELE_33_TREE), (2, 0, 8))

    def test_changed_or_ambiguous_exclusions_fail(self):
        path, blob = next(iter(tracker.TELE_33_EXCLUSIONS.items()))
        row = {"type": "blob", "path": path, "sha": blob}
        renamed = dict(row, path="tdesktop/0999-" + tracker.patch_name(path)[1])
        for rows in ([dict(row, sha="a" * 40)], [dict(row, sha=None)], [renamed],
                     [dict(row, path="tdesktop/0396-another.patch")], [row, renamed],
                     [dict(row, path=path.replace("tdesktop/", "ui/"))]):
            inventory = {"truncated": False, "tree": rows}
            with self.subTest(rows=rows), tempfile.TemporaryDirectory() as directory, \
                    patch.object(tracker, "ROOT", Path(directory)), patch.object(tracker, "api", return_value=inventory):
                with self.assertRaisesRegex(ValueError, "missing tracked Tele patches"):
                    tracker.check_missing_patches(tracker.TELE_33_TREE)

    def check_table(self, source=b"after\n", blob=tracker.TABLE_PATCH_BLOB, present=False, extra=None):
        folder, name = tracker.TABLE_PATCH
        path = f"{folder}/0377-{name}"
        inventory = {"truncated": False, "tree": [{"type": "blob", "path": path, "sha": blob}]}
        if extra:
            inventory["tree"].append({"type": "blob", "path": extra})
        target = tracker.TABLE_LAYOUT
        body = f"--- a/{target}\n+++ b/{target}\n@@ -1 +1 @@\n-before\n+after\n".encode()
        with tempfile.TemporaryDirectory() as directory, patch.object(tracker, "ROOT", Path(directory)), \
                patch.object(tracker, "api", return_value=inventory), \
                patch.object(tracker, "raw_file", side_effect=[body, source]) as fetch:
            (tracker.ROOT / "UPSTREAM").write_text("v7.5.2\n", encoding="utf-8")
            if present:
                local = tracker.ROOT / "patches" / path
                local.parent.mkdir(parents=True)
                local.touch()
            counts = tracker.check_missing_patches("tree")
            if present:
                fetch.assert_not_called()
            else:
                self.assertEqual([call.args for call in fetch.call_args_list], [
                    (tracker.REPO, f"git/blobs/{blob}"),
                    ("telegramdesktop/tdesktop", f"contents/{target}?ref=v7.5.2"),
                ])
            return counts

    def test_absorbed_patch_verified_against_upstream(self):
        self.assertEqual(self.check_table(), (0, 1, 0))

    def test_carried_table_patch_needs_no_upstream_files(self):
        self.assertEqual(self.check_table(present=True), (1, 0, 0))

    def test_upstream_reverted_table_fix(self):
        with self.assertRaisesRegex(ValueError, "fix-table-cells"):
            self.check_table(source=b"before\n")

    def test_different_official_patch_blob_is_not_assumed_absorbed(self):
        with self.assertRaisesRegex(ValueError, "fix-table-cells"):
            self.check_table(blob="c" * 40)

    def test_absorbed_fix_does_not_hide_an_unrelated_missing_patch(self):
        with self.assertRaisesRegex(ValueError, "tdesktop/another-fix.patch$") as error:
            self.check_table(extra="tdesktop/0399-another-fix.patch")
        self.assertNotIn("fix-table-cells", str(error.exception))

    def test_upstream_fetch_failure_propagates(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.check_table(source=subprocess.CalledProcessError(1, ["gh", "api"]))


if __name__ == "__main__":
    unittest.main()
