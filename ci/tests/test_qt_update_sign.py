import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qt_update_sign as signer
import qt_windows


TAG = 'qt-v7.5.1.2'


def exe_fixture(payload):
    data = bytearray(0x180)
    data[:2] = b'MZ'
    struct.pack_into('<I', data, 60, 0x80)
    data[0x80:0x86] = b'PE\0\0\x64\x86'
    struct.pack_into('<HHH', data, 0x94, 0xf0, 0x22, 0x20b)
    return bytes(data) + payload


def payloads():
    return {
        signer.EXE: exe_fixture(b'QT synthetic data'),
        signer.HELPER: exe_fixture(b'helper synthetic data'),
        signer.MARKER: b'', 'QT/LICENSE': b'license fixture', 'QT/LEGAL': b'legal fixture',
    }


def write_archive(path, entries):
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            for name, contents in entries:
                archive.writestr(name, contents)


class SignerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.local = self.folder / 'signing' / 'test-key'
        self.backup = self.folder / 'encrypted.pem'
        self.output = self.folder / 'qt-update-win64.json'
        self.zip = self.folder / (TAG + '-win64.zip')
        self.pin_file = self.folder / 'public.hex'

    def run_cli(self, command, *args, key=None, answers=()):
        out = io.StringIO()
        with patch('getpass.getpass', side_effect=answers), redirect_stdout(out), redirect_stderr(io.StringIO()):
            signer.main([command, '--key', str(key or self.local), *map(str, args)])
        return out.getvalue()

    def generate(self, target=None):
        return self.run_cli('generate', key=target, answers=['test local pass'] * 2).strip()

    def sign(self, key=None):
        return self.run_cli('sign', '--archive', self.zip, '--tag', TAG, '--output', self.output,
                            '--public-key-file', self.pin_file, key=key, answers=['test local pass'])

    def test_local_key_and_encrypted_portable_backup(self):
        pin = self.generate()
        self.assertRegex(pin, r'^[0-9a-f]{64}$')
        self.assertEqual(self.run_cli('public', answers=['test local pass']).strip(), pin)
        prior = self.local.read_bytes()
        self.assertTrue(prior.startswith(signer.DPAPI_HEADER if os.name == 'nt' else signer.ENCRYPTED_PEM))
        if os.name != 'nt':
            self.assertEqual(self.local.stat().st_mode & 0o077, 0)
        with self.assertRaises(SystemExit):
            self.generate()
        self.assertEqual(self.local.read_bytes(), prior)
        key_password = [] if os.name == 'nt' else ['test local pass']
        with self.assertRaises(SystemExit):
            self.run_cli('backup', '--output', self.backup, answers=key_password + ['one', 'two'])
        self.assertFalse(self.backup.exists())
        self.assertEqual(self.run_cli('backup', '--output', self.backup,
                                     answers=key_password + ['test backup pass'] * 2), '')
        exported = self.backup.read_bytes()
        self.assertTrue(exported.startswith(signer.ENCRYPTED_PEM))
        with self.assertRaises((TypeError, ValueError)):
            serialization.load_pem_private_key(exported, password=None)
        with self.assertRaises(SystemExit):
            self.run_cli('backup', '--output', self.backup, answers=key_password + ['another'] * 2)
        self.assertEqual(self.backup.read_bytes(), exported)
        restored = self.folder / 'other-user-key'
        with self.assertRaises(SystemExit):
            self.run_cli('restore', '--backup', self.backup, key=restored, answers=['wrong password'])
        self.assertFalse(restored.exists())
        self.assertEqual(self.run_cli('restore', '--backup', self.backup, key=restored,
                                      answers=['test backup pass']).strip(), pin)
        self.assertEqual(self.run_cli('public', key=restored, answers=['test backup pass']).strip(), pin)
        with self.assertRaises(SystemExit):
            self.run_cli('restore', '--backup', self.backup, answers=['test backup pass'])
        self.assertEqual(self.local.read_bytes(), prior)

    @unittest.skipUnless(os.name == 'nt', 'DPAPI requires Windows')
    def test_tampered_dpapi_rejected(self):
        self.generate()
        data = bytearray(self.local.read_bytes())
        data[-3] ^= 1
        self.local.write_bytes(data)
        with self.assertRaises(SystemExit):
            self.run_cli('public')

    def test_wrong_or_plaintext_backup_is_rejected(self):
        key = Ed25519PrivateKey.generate()
        plain = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                  serialization.NoEncryption())
        encrypted = signer.encrypted_pem(key, b'test')
        other = signer.encrypted_pem(ec.generate_private_key(ec.SECP256R1()), b'test')
        for payload in (plain, encrypted + plain, encrypted + encrypted, encrypted[:-42], other):
            self.backup.write_bytes(payload)
            with self.assertRaises(SystemExit):
                self.run_cli('restore', '--backup', self.backup, answers=['test'])
            self.assertFalse(self.local.exists())

    def test_concurrent_writes_preserve_first_complete_file(self):
        def store(number):
            contents = bytes([number]) * 4096
            try:
                signer.write_new(self.local, contents)
            except FileExistsError:
                return None
            return contents

        with ThreadPoolExecutor(max_workers=8) as pool:
            winners = [data for data in pool.map(store, range(16)) if data is not None]
        self.assertEqual(winners, [self.local.read_bytes()])
        self.assertEqual(list(self.local.parent.iterdir()), [self.local])

    def test_ci_key_and_release_packager(self):
        members = payloads()
        for src, entry in [('out/tele.exe', signer.EXE), ('out/modules/x64/TelegramWidgetHelper.exe', signer.HELPER),
                           ('LICENSE', 'QT/LICENSE'), ('LEGAL', 'QT/LEGAL')]:
            source = self.folder / src
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(members[entry])
        qt_windows.package(self.folder / 'out', self.zip, self.folder)
        key = Ed25519PrivateKey.generate()
        seed = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
        encoded = base64.b64encode(seed).decode('ascii')
        self.pin_file.write_text(signer.public_hex(key), encoding='ascii')
        command = [sys.executable, signer.__file__, 'sign', '--ci-key', '--archive', self.zip,
                   '--tag', TAG, '--public-key-file', self.pin_file, '--output', self.output]
        env = dict(os.environ)
        env.pop('QT_UPDATE_SIGNING_KEY', None)
        for invalid in (None, '!!!', base64.b64encode(b'short').decode('ascii'), encoded + '\n',
                        base64.b64encode(bytes(b ^ 1 for b in seed)).decode('ascii')):
            with self.subTest(value=invalid is None):
                environment = env if invalid is None else {**env, 'QT_UPDATE_SIGNING_KEY': invalid}
                result = subprocess.run(command, env=environment, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, '')
                self.assertRegex(result.stderr, r'QT_UPDATE_SIGNING_KEY|does not match the pinned public key')
                if invalid and len(invalid) > 4:
                    self.assertNotIn(invalid.strip(), result.stderr)
                self.assertFalse(self.output.exists())
        result = subprocess.run(command, env={**env, 'QT_UPDATE_SIGNING_KEY': encoded}, capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, '', ''))
        envelope = json.loads(self.output.read_bytes())
        feed = base64.b64decode(envelope['feed'])
        key.public_key().verify(base64.b64decode(envelope['signature']), feed)
        checksum = self.zip.with_suffix('.zip.sha256').read_text(encoding='ascii').split()[0]
        self.assertEqual(json.loads(feed)['zip_sha256'], checksum)

    def test_portable_owner_provided_pem(self):
        key = Ed25519PrivateKey.generate()
        pin = signer.public_hex(key)
        self.backup.write_bytes(signer.encrypted_pem(key, b'portable pass'))
        with patch.object(signer.os, 'name', 'posix'), patch('getpass.getpass', return_value='portable pass'):
            self.assertEqual(signer.public_hex(signer.read_key(self.backup)), pin)
        self.backup.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                  serialization.NoEncryption()))
        with patch.object(signer.os, 'name', 'posix'):
            self.assertEqual(signer.public_hex(signer.read_key(self.backup)), pin)

    def test_signature_content_and_deterministic_retry(self):
        pin = self.generate()
        self.pin_file.write_text(pin + '\n', encoding='ascii')
        members = payloads()
        write_archive(self.zip, members.items())
        self.assertEqual(self.sign(), '')
        first = self.output.read_bytes()
        signed = json.loads(first)
        feed = base64.b64decode(signed['feed'], validate=True)
        signature = base64.b64decode(signed['signature'], validate=True)
        verify = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pin))
        verify.verify(signature, feed)
        with self.assertRaises(InvalidSignature):
            verify.verify(signature, feed.replace(b'win64', b'linux'))
        with self.assertRaises(InvalidSignature):
            verify.verify(bytes(64), feed)
        self.assertEqual(json.loads(feed), {
            'tag': TAG, 'base': 7005001, 'counter': 2, 'platform': 'win64',
            'url': f'https://github.com/xdxaxa369/tele/releases/download/{TAG}/{self.zip.name}',
            'zip_sha256': hashlib.sha256(self.zip.read_bytes()).hexdigest(),
            'exe_sha256': hashlib.sha256(members[signer.EXE]).hexdigest(),
            'helper_sha256': hashlib.sha256(members[signer.HELPER]).hexdigest(),
        })
        self.assertEqual(self.sign(), '')
        self.assertEqual(self.output.read_bytes(), first)
        self.output.write_bytes(b'existing output')
        with self.assertRaises(SystemExit):
            self.sign()
        self.assertEqual(self.output.read_bytes(), b'existing output')

    def test_pin_tag_filename_and_bounds(self):
        self.generate()
        self.pin_file.write_text('00' * 32, encoding='ascii')
        write_archive(self.zip, payloads().items())
        with self.assertRaises(SystemExit):
            self.sign()
        self.assertFalse(self.output.exists())
        for tag in ('qt-v7.05.1.2', 'qt-v7.5.1.0', 'qt-v7.1000.1.1', 'qt-v7.5.1000.1',
                    'qt-v7.5.1.4294967296', 'qt-v4295.0.0.1', 'qt-v7.5.1.2/../x', 'qt-v0.0.0.1'):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                signer.version(tag)
        self.assertEqual(signer.version('qt-v4294.967.295.4294967295'), (0xffffffff, 0xffffffff))
        for pin in ('', 'ab', '0' * 65, 'g0' * 32):
            with self.subTest(pin=pin), self.assertRaises(ValueError):
                signer.read_pin(pin)
        key = Ed25519PrivateKey.generate()
        with self.assertRaises(ValueError):
            signer.sign(self.zip, 'qt-v7.5.1.3', self.output, key, bytes.fromhex(signer.public_hex(key)))
        self.assertFalse(self.output.exists())

    def test_invalid_layout_and_corrupt_payloads(self):
        members = payloads()
        link = zipfile.ZipInfo(signer.HELPER)
        link.external_attr = 0o120777 << 16
        cases = [
            [*members.items(), (signer.EXE, members[signer.EXE])],
            [(n, v) for n, v in members.items() if n != signer.HELPER],
            [*members.items(), ('QT/../rogue.dll', b'x')],
            [(n.lower() if n == signer.EXE else n, v) for n, v in members.items()],
            [(link if n == signer.HELPER else n, v) for n, v in members.items()],
            [(n, b'x' if n == signer.MARKER else v) for n, v in members.items()],
            [(n, b'' if n == signer.EXE else v) for n, v in members.items()],
            [(n, b'MZ' if n == signer.HELPER else v) for n, v in members.items()],
            [(n, v.replace(b'PE\0\0\x64\x86', b'PE\0\0\x4c\x01') if n == signer.EXE else v)
             for n, v in members.items()],
        ]
        for i, case in enumerate(cases):
            with self.subTest(case=i):
                write_archive(self.zip, case)
                with self.assertRaises(ValueError):
                    signer.archive_hashes(self.zip)
        with zipfile.ZipFile(self.zip, 'w', compression=zipfile.ZIP_STORED) as archive:
            for name, data in members.items():
                archive.writestr(name, data)
        self.zip.write_bytes(self.zip.read_bytes().replace(b'legal fixture', b'LEGAL fixture'))
        with self.assertRaises(zipfile.BadZipFile):
            signer.archive_hashes(self.zip)


if __name__ == '__main__':
    unittest.main()
