from pathlib import Path
import contextlib
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'ci'))
import qt_prerelease as qt


TAG = 'qt-v7.5.3.5'
SHA = 'a' * 40


def artifact(target, number, attempt=1):
    return {'name': f'{TAG}-{target}-{attempt}', 'id': number, 'expired': False, 'digest': 'sha256:' + 'b' * 64,
            'workflow_run': {'id': 42, 'head_sha': SHA}}


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.run_data = {'path': qt.WORKFLOW, 'repository': {'full_name': qt.REPO},
                         'head_repository': {'full_name': qt.REPO}, 'event': 'push', 'head_branch': TAG,
                         'head_sha': SHA, 'id': 42, 'run_attempt': 2, 'status': 'completed', 'conclusion': 'success'}
        self.items = [artifact('win64', 1), artifact('linux64', 2), artifact('win64', 3, 2),
                      artifact('macos-arm64-test', 4)]

    def select(self, targets='all', current=False, windows_id=''):
        return qt.select(self.run_data, self.items, TAG, SHA, qt.TARGETS[targets], current, windows_id)

    def test_select_latest_tested_artifact_for_each_platform(self):
        self.assertEqual(self.select(), ['3', '2'])
        self.assertEqual(self.select('linux'), ['2'])
        self.assertEqual(self.select('windows-linux'), ['3', '2'])

    def test_automatic_prerelease_is_windows_only(self):
        self.run_data.update(status='in_progress', conclusion=None)
        self.assertEqual(self.select('windows', True, '3'), ['3'])
        for args in [('windows', True, '999'), ('windows', True, ''), ('linux', True, '2'),
                     ('windows-linux', True, '3'), ('all', False, '')]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.select(*args)

    def test_unrelated_mac_failure_does_not_block_completed_downloads(self):
        self.run_data.update(conclusion='failure', event='workflow_dispatch', head_branch='qt')
        self.assertEqual(self.select(), ['3', '2'])
        self.items.pop(1)
        with self.assertRaises(ValueError):
            self.select()
        self.assertEqual(self.select('windows'), ['3'])

    def test_invalid_runs(self):
        original = self.run_data
        for changes in [{'path': '.github/workflows/other.yml'}, {'head_sha': '0' * 40},
                        {'event': 'pull_request'}, {'head_repository': {'full_name': 'someone/else'}},
                        {'repository': {'full_name': 'someone/else'}}, {'head_branch': 'other'},
                        {'conclusion': 'cancelled'}, {'status': 'in_progress'}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.run_data = {**original, **changes}
                self.select()

    def test_invalid_downloads(self):
        original = self.items
        for changes in [{'expired': True}, {'workflow_run': {'id': 13, 'head_sha': SHA}},
                        {'digest': None}, {'workflow_run': {'id': 42, 'head_sha': '0' * 40}},
                        {'name': TAG + '-win64-3'}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.items = copy.deepcopy(original)
                self.items[2].update(changes)
                self.select()
        self.items = original + [original[1]]
        with self.assertRaises(ValueError):
            self.select()

    def test_only_exact_completed_previews_can_be_reused(self):
        preview = dict(self.run_data, event='workflow_dispatch', head_branch='qt', conclusion='failure')
        runs = [dict(preview, status='in_progress'), dict(preview, head_sha='0' * 40), preview]
        with patch.object(qt, 'api', side_effect=[
                {'workflow_runs': runs}, {'total_count': 4, 'artifacts': self.items}]) as api:
            self.assertEqual(qt.find_previews(TAG, SHA), {
                'windows': (42, '3'), 'linux': (42, '2'), 'macos': (42, '4')})
            self.assertEqual(api.call_count, 2)

    def test_expired_or_missing_preview_builds_only_that_target(self):
        preview = dict(self.run_data, event='workflow_dispatch', head_branch='qt')
        self.items[2]['expired'] = True
        with patch.object(qt, 'api', side_effect=[
                {'workflow_runs': [preview]}, {'total_count': 3, 'artifacts': self.items[:3]}]):
            self.assertEqual(qt.find_previews(TAG, SHA), {'linux': (42, '2')})

    def test_tag_cannot_move(self):
        with patch.dict(os.environ, GITHUB_REPOSITORY=qt.REPO, GITHUB_REF='refs/tags/' + TAG):
            with patch.object(qt, 'command', side_effect=[SHA, SHA + '\trefs/tags/' + TAG]):
                self.assertEqual(qt.check_ref(TAG), SHA)
            with patch.object(qt, 'command', side_effect=[SHA, 'c' * 40 + '\trefs/tags/' + TAG]):
                with self.assertRaises(ValueError):
                    qt.check_ref(TAG)


class PublishTests(unittest.TestCase):
    def setUp(self):
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(contextlib.chdir(self.stack.enter_context(tempfile.TemporaryDirectory())))
        self.dist = Path('dist')
        self.dist.mkdir()
        for target in qt.TARGETS['all']:
            archive = self.dist / f'{TAG}-{target}.zip'
            archive.write_bytes(b'local sample')
            archive.with_suffix('.zip.sha256').write_bytes(f'{qt.digest(archive)}  {archive.name}\n'.encode())
        self.inputs = qt.verify(TAG, qt.TARGETS['all'])
        for target in qt.TARGETS['all']:
            (self.dist / f'qt-update-{target}.json').write_bytes(b'sample')
        self.files = qt.verify(TAG, qt.TARGETS['all'], signed=True)
        self.command = self.stack.enter_context(patch.object(qt, 'command'))
        self.view = self.stack.enter_context(patch.object(qt.subprocess, 'run'))

    def existing(self, files, draft=False, stable=False):
        data = {'isDraft': draft, 'isPrerelease': not stable,
                'assets': [{'name': f.name, 'digest': 'sha256:' + qt.digest(f)} for f in files]}
        self.view.return_value = subprocess.CompletedProcess([], 0, json.dumps(data))

    def test_detect_mismatches_and_extra_files(self):
        self.inputs[0].write_bytes(b'changed')
        with self.assertRaises(ValueError):
            qt.verify(TAG, qt.TARGETS['all'], signed=True)
        self.inputs[0].write_bytes(b'local sample')
        (self.dist / 'unknown').write_bytes(b'extra')
        with self.assertRaises(ValueError):
            qt.verify(TAG, qt.TARGETS['all'], signed=True)

    def test_existing_identical_files_are_not_republished(self):
        self.existing(self.files)
        qt.publish(TAG, self.files)
        self.command.assert_not_called()

    def test_add_only_missing_files(self):
        self.existing(self.files[:3])
        qt.publish(TAG, self.files)
        self.command.assert_called_once_with('gh', 'release', 'upload', TAG, '-R', qt.REPO, *map(str, self.files[3:]))

    def test_existing_release_cannot_be_overwritten(self):
        for key in ('draft', 'stable'):
            self.existing([], **{key: True})
            with self.assertRaises(ValueError):
                qt.publish(TAG, self.files)
        self.existing([self.files[-1]])
        self.files[-1].write_bytes(b'changed')
        with self.assertRaises(ValueError):
            qt.publish(TAG, self.files)
        self.command.assert_not_called()

    def test_lookup_failure_never_creates_a_release(self):
        self.view.return_value = subprocess.CompletedProcess([], 1, '', 'network unavailable')
        with self.assertRaises(ValueError):
            qt.publish(TAG, self.files)
        self.command.assert_not_called()

    def test_new_release_remains_prerelease(self):
        Path('docs').mkdir()
        Path('docs/qt-release-notes.md').write_text('Example only')
        self.view.return_value = subprocess.CompletedProcess([], 1, '', 'release not found')
        qt.publish(TAG, self.files)
        args = self.command.call_args.args
        self.assertEqual(args[:4], ('gh', 'release', 'create', TAG))
        self.assertTrue({'--verify-tag', '--prerelease', '--latest=false'} <= set(args))


if __name__ == '__main__':
    unittest.main()
