from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tele import git, run_git, submodule_commit


def commit(repo, link=None, revision=None):
    if link:
        git(repo, 'update-index', '--add', '--cacheinfo', f'160000,{revision},{link}')
    git(repo, '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
        '-c', 'commit.gpgsign=false', 'commit', '--quiet', '--allow-empty', '-m', 'fixture')
    return git(repo, 'rev-parse', 'HEAD')


class SubmoduleSyncTests(unittest.TestCase):
    def test_shallow_nested_revisions_are_fetched_without_moving_heads(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root, parent, child = (base / name for name in ('root', 'parent', 'child'))
            for repo in (root, parent, child):
                git(base, 'init', '--quiet', str(repo))
            old_child = commit(child)
            new_child = commit(child)
            old_parent = commit(parent, 'packages/quickjs', old_child)
            new_parent = commit(parent, 'packages/quickjs', new_child)
            pinned = commit(root, 'vendor/widget', old_parent)
            commit(root, 'vendor/widget', new_parent)

            widget = root / 'vendor/widget'
            quickjs = widget / 'packages/quickjs'
            for source, checkout, old in ((parent, widget, old_parent), (child, quickjs, old_child)):
                git(base, 'clone', '--quiet', '--depth', '1', source.as_uri(), str(checkout))
                self.assertNotEqual(run_git(checkout, 'cat-file', '-e', old).returncode, 0)

            path = 'vendor/widget/packages/quickjs'
            self.assertEqual(submodule_commit(root, pinned, path), old_child)
            for checkout, old, new in ((widget, old_parent, new_parent), (quickjs, old_child, new_child)):
                self.assertEqual(git(checkout, 'rev-parse', 'HEAD'), new)
                self.assertEqual(git(checkout, 'cat-file', '-t', old), 'commit')
                self.assertEqual(git(checkout, 'rev-parse', '--is-shallow-repository'), 'true')
                git(checkout, 'remote', 'remove', 'origin')
            self.assertEqual(submodule_commit(root, pinned, path), old_child)


if __name__ == '__main__':
    unittest.main()
