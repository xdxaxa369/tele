import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'ci'))
import qt_update_sign as publisher


PROBE = Path(sys.argv.pop(1)).resolve()
TAG = 'qt-v7.5.1.3'


class UpdateTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='quantum-update-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.install = self.root / 'portable QT'
        self.exe = self.install / 'QT.exe'
        self.helper = self.install / 'modules/x64/TelegramWidgetHelper.exe'
        self.profile = {
            self.install / 'TelegramForcePortable/tdata/test-profile': b'portable profile\0',
            self.install / 'tdata/test-profile': b'existing data\xff',
            self.install / 'modules/x64/other': b'unrelated module',
            self.install / 'LICENSE': b'existing license',
        }
        for path, content in {**self.profile, self.exe: b'old exe', self.helper: b'old helper'}.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)

        sample = Path(sys.executable).read_bytes()
        self.members = {
            publisher.EXE: sample + b'new app fixture',
            publisher.HELPER: sample + b'new helper fixture',
            publisher.MARKER: b'',
            'QT/LICENSE': b'fixture license',
            'QT/LEGAL': b'fixture legal',
        }
        self.archive = self.root / f'{TAG}-win64.zip'
        self.write_zip(self.members)
        self.key = Ed25519PrivateKey.generate()
        self.pin = self.root / 'test-public-key'
        self.pin.write_bytes(bytes.fromhex(publisher.public_hex(self.key)))
        self.envelope = self.root / 'signed.json'
        publisher.sign(self.archive, TAG, self.envelope, self.key, self.pin.read_bytes())
        self.signed = json.loads(self.envelope.read_bytes())
        self.feed = json.loads(base64.b64decode(self.signed['feed']))

    def write_zip(self, members):
        with zipfile.ZipFile(self.archive, 'w', zipfile.ZIP_DEFLATED) as archive:
            for name, content in members.items():
                archive.writestr(name, content)

    def probe(self, command, *args, ok=True, executable=PROBE):
        result = subprocess.run([executable, command, self.envelope, self.pin, *args],
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr or result.stdout)
        return result.stdout.strip()

    def resign(self, **changes):
        data = publisher.compact_json({**self.feed, **changes})
        self.envelope.write_bytes(publisher.compact_json({
            'feed': base64.b64encode(data).decode('ascii'),
            'signature': base64.b64encode(self.key.sign(data)).decode('ascii'),
        }))

    def stage(self, mode='full', ok=True):
        self.probe('stage', self.install, mode, self.archive, ok=ok)

    def apply(self, mode='full', ok=True):
        self.probe('install', self.install, mode, ok=ok)

    def assert_profile(self):
        for path, expected in self.profile.items():
            self.assertEqual(path.read_bytes(), expected, path)

    def assert_originals(self):
        self.assertEqual(self.exe.read_bytes(), b'old exe')
        self.assertEqual(self.helper.read_bytes(), b'old helper')
        self.assert_profile()

    def test_publisher_and_installed_version(self):
        self.assertEqual(self.probe('verify'), TAG)
        for base, counter, action in [
            (0, 3, 'latest'), (7005001, 0, 'latest'),
            (7005000, 0xffffffff, 'install'), (7005001, 2, 'install'),
            (7005001, 3, 'check-helper'), (7005001, 4, 'latest'), (7005002, 1, 'latest'),
        ]:
            with self.subTest(base=base, counter=counter):
                self.assertEqual(self.probe('action', str(base), str(counter)), action)

    def test_signature_and_envelope(self):
        for field in ('feed', 'signature'):
            raw = base64.b64decode(self.signed[field])
            changed = raw + b' ' if field == 'feed' else bytes([raw[0] ^ 1]) + raw[1:]
            for replacement in (base64.b64encode(changed).decode(), self.signed[field] + '!', ''):
                with self.subTest(field=field, length=len(replacement)):
                    self.envelope.write_bytes(publisher.compact_json({**self.signed, field: replacement}))
                    self.probe('verify', ok=False)
        self.envelope.write_bytes(publisher.compact_json(self.signed))
        self.pin.write_bytes(bytes.fromhex(publisher.public_hex(Ed25519PrivateKey.generate())))
        self.probe('verify', ok=False)

    def test_signed_manifest_fields(self):
        url = self.feed['url']
        cases = {
            'base': [0, 7005002, -1, 2**32, '7005001'],
            'counter': [0, 2, 3.5, 2**32, '3'],
            'platform': ['win', 'linux', None],
            'tag': ['qt-v7.5.1.03', 'qt-v7.5.2.3', 'v7.5.1-tele.3'],
            'url': [url.replace('/xdxaxa369/', '/other/'), url.replace('win64', 'winarm'),
                    url.replace(TAG + '/', 'qt-v7.5.1.2/'), url + '?redirect=1'],
            'zip_sha256': [None, '0' * 63],
            'exe_sha256': ['X' * 64],
            'helper_sha256': [None, 'F' * 64, '0' * 65],
        }
        for field, values in cases.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    self.resign(**{field: value})
                    self.probe('verify', ok=False)

    def test_full_install(self):
        self.stage()
        self.assert_originals()
        self.apply()
        self.assertEqual(self.exe.read_bytes(), self.members[publisher.EXE])
        self.assertEqual(self.helper.read_bytes(), self.members[publisher.HELPER])
        self.assertEqual(self.exe.with_suffix('.exe.old').read_bytes(), b'old exe')
        self.assertEqual(self.helper.with_suffix('.exe.old').read_bytes(), b'old helper')
        self.assertFalse(list(self.install.rglob('*.new')))
        self.assert_profile()

    def test_helper_repair(self):
        self.helper.unlink()
        self.exe.write_bytes(self.members[publisher.EXE])
        self.stage('helper')
        self.assertFalse(self.exe.with_suffix('.exe.new').exists())
        self.apply('helper')
        self.assertEqual(self.exe.read_bytes(), self.members[publisher.EXE])
        self.assertFalse(self.exe.with_suffix('.exe.old').exists())
        self.assertEqual(self.helper.read_bytes(), self.members[publisher.HELPER])
        self.assert_profile()

    def test_replace_running_windows_executable(self):
        old = PROBE.read_bytes()
        self.exe.write_bytes(old)
        self.stage()
        self.probe('install', self.install, 'full', executable=self.exe)
        self.assertEqual(self.exe.read_bytes(), self.members[publisher.EXE])
        self.assertEqual(self.exe.with_suffix('.exe.old').read_bytes(), old)
        self.assertEqual(self.helper.read_bytes(), self.members[publisher.HELPER])
        self.assert_profile()

    def test_refuse_wrong_archive_or_member_hash(self):
        for field in ('zip_sha256', 'exe_sha256', 'helper_sha256'):
            with self.subTest(field=field):
                self.resign(**{field: '0' * 64})
                self.stage(ok=False)
                self.assertFalse(list(self.install.rglob('*.new')))
                self.assert_originals()
        self.resign()
        with self.archive.open('ab') as stream:
            stream.write(b'changed after signing')
        self.stage(ok=False)
        self.assert_originals()

    def test_expected_binary_members_required(self):
        for name in (publisher.EXE, publisher.HELPER):
            with self.subTest(name=name):
                members = self.members.copy()
                members[name + '.unused'] = members.pop(name)
                self.write_zip(members)
                self.resign(zip_sha256=hashlib.sha256(self.archive.read_bytes()).hexdigest())
                self.stage(ok=False)
                self.assertFalse(list(self.install.rglob('*.new')))
                self.assert_originals()

    def test_recheck_staged_bytes_before_swap(self):
        for path in (self.exe, self.helper):
            with self.subTest(binary=path.name):
                self.stage()
                path.with_suffix('.exe.new').write_bytes(b'changed after extraction')
                self.apply(ok=False)
                self.assert_originals()

    def test_restore_helper_if_app_swap_fails(self):
        self.stage()
        blocked = self.exe.with_suffix('.exe.old')
        blocked.mkdir()
        (blocked / 'keep').write_bytes(b'prevent removal')
        self.apply(ok=False)
        self.assert_originals()


if __name__ == '__main__':
    unittest.main(verbosity=2)
