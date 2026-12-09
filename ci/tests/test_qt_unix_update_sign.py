import base64
import hashlib
import json
from pathlib import Path
import stat
import struct
import sys
import tempfile
import unittest
import warnings
import zipfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qt_update_sign as signer


TAG = 'qt-v7.5.2.1'
LINUX = ('QT/QT', 'QT/TelegramHelpers/TelegramWidgetHelper')
MAC = ('QT.app/Contents/MacOS/QT', 'QT.app/Contents/Helpers/TelegramWidgetHelper')
EXECUTABLE = stat.S_IFREG | 0o755
FILE = stat.S_IFREG | 0o644


def elf(payload=b'', machine=62, kind=3):
    ident = b'\x7fELF\x02\x01\x01' + bytes(9)
    size = 64 + 56 + len(payload)
    header = struct.pack('<16sHHIQQQIHHHHHH', ident, kind, machine, 1, 0x100078,
                         64, 0, 0, 64, 56, 1, 0, 0, 0)
    load = struct.pack('<IIQQQQQQ', 1, 5, 0, 0x100000, 0x100000, size, size, 4096)
    return header + load + payload


def universal(payload=b'', wide=False):
    archs = ((0x01000007, 3), (0x0100000c, 0))
    data = bytearray(3 * 4096)
    struct.pack_into('>II', data, 0, 0xcafebabf if wide else 0xcafebabe, len(archs))
    for i, (cpu, subtype) in enumerate(archs):
        offset = (i + 1) * 4096
        body = struct.pack('<IIIIIIII', 0xfeedfacf, cpu, subtype, 2, 0, 0, 0, 0) + payload
        data[offset:offset + len(body)] = body
        if wide:
            struct.pack_into('>IIQQII', data, 8 + i * 32, cpu, subtype, offset, len(body), 12, 0)
        else:
            struct.pack_into('>IIIII', data, 8 + i * 20, cpu, subtype, offset, len(body), 12)
    return bytes(data[:offset + len(body)])


def write_zip(path, members, method=zipfile.ZIP_DEFLATED):
    with zipfile.ZipFile(path, 'w') as archive:
        for name, data, mode in members:
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = mode << 16
            archive.writestr(info, data, compress_type=method)


class UnixFeedTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.key = Ed25519PrivateKey.generate()
        self.pin = bytes.fromhex(signer.public_hex(self.key))

    def archive(self, platform, members):
        path = self.directory / f'{TAG}-{platform}.zip'
        write_zip(path, members)
        return path

    def check_feed(self, platform, names, binary, helper, other_members=()):
        members = [(names[0], binary, EXECUTABLE), (names[1], helper, EXECUTABLE), *other_members]
        archive = self.archive(platform, members)
        output = self.directory / f'qt-update-{platform}.json'
        signer.sign(archive, TAG, output, self.key, self.pin, platform)
        envelope = json.loads(output.read_bytes())
        feed = base64.b64decode(envelope['feed'], validate=True)
        self.key.public_key().verify(base64.b64decode(envelope['signature'], validate=True), feed)
        self.assertEqual(json.loads(feed), {
            'tag': TAG, 'base': 7005002, 'counter': 1, 'platform': platform,
            'url': f'https://github.com/xdxaxa369/tele/releases/download/{TAG}/{archive.name}',
            'zip_sha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
            'zip_size': archive.stat().st_size,
            'exe_sha256': hashlib.sha256(binary).hexdigest(),
            'helper_sha256': hashlib.sha256(helper).hexdigest(),
        })
        output.unlink()

    def test_linux_feed_with_optional_directory_records(self):
        for entries in ([], [('QT/', b'', stat.S_IFDIR | 0o755),
                             ('QT/TelegramHelpers/', b'', stat.S_IFDIR | 0o755)]):
            with self.subTest(directories=bool(entries)):
                self.check_feed('linux64', LINUX, elf(b'app', kind=2), elf(b'helper'), entries)

    def test_macos_feed_preserves_resources_and_framework_links(self):
        framework = 'QT.app/Contents/Frameworks/Example.framework/Versions/'
        entries = [('QT.app/Contents/Info.plist', b'<plist/>', FILE),
                   (framework + 'A/Resources/data', b'data', FILE),
                   (framework + 'Current', b'A', stat.S_IFLNK | 0o777)]
        for wide in (False, True):
            with self.subTest(wide=wide):
                self.check_feed('macos', MAC, universal(b'app', wide), universal(b'helper', wide), entries)

    def test_both_platforms_require_their_own_executable_pair(self):
        for platform, names, binary, wrong in (
                ('linux64', LINUX, elf(), universal()), ('macos', MAC, universal(), elf())):
            members = [(name, binary, EXECUTABLE) for name in names]
            invalid = [members[:1], [members[0], (names[1], wrong, EXECUTABLE)],
                       [(names[0], binary, FILE), members[1]],
                       [(names[0], b'alias', stat.S_IFLNK | 0o777), members[1]],
                       [*members, members[0]]]
            for i, bad in enumerate(invalid):
                with self.subTest(platform=platform, case=i), warnings.catch_warnings():
                    warnings.filterwarnings('ignore', category=UserWarning, message='Duplicate name.*')
                    path = self.archive(platform, bad)
                    with self.assertRaises(ValueError):
                        signer.unix_hashes(path, platform)

    def test_linux_layout_rejects_extra_files_and_wrong_cpu(self):
        members = [(name, elf(), EXECUTABLE) for name in LINUX]
        for bad in ([*members, ('QT/obsolete.debug', b'data', FILE)],
                    [(LINUX[0], elf(machine=183), EXECUTABLE), members[1]],
                    [(LINUX[0], elf(kind=1), EXECUTABLE), members[1]],
                    [(LINUX[0], elf()[:64], EXECUTABLE), members[1]]):
            with self.assertRaises(ValueError):
                signer.unix_hashes(self.archive('linux64', bad), 'linux64')

    def test_macos_checks_bundle_and_both_slices(self):
        app, helper = [(name, universal(), EXECUTABLE) for name in MAC]
        dylib = bytearray(universal())
        struct.pack_into('<I', dylib, 4096 + 12, 6)
        for bad in ([app, helper, ('__MACOSX/sidecar', b'data', FILE)],
                    [app, (MAC[1], universal()[4096:8192], EXECUTABLE)],
                    [app, (MAC[1], universal()[:48], EXECUTABLE)],
                    [app, (MAC[1], dylib, EXECUTABLE)]):
            with self.assertRaises(ValueError):
                signer.unix_hashes(self.archive('macos', bad), 'macos')

    def test_macos_checks_resource_crc_before_signing(self):
        members = [(name, universal(), EXECUTABLE) for name in MAC]
        members.append(('QT.app/Contents/Resources/test.txt', b'original-test-resource', FILE))
        path = self.directory / f'{TAG}-macos.zip'
        write_zip(path, members, zipfile.ZIP_STORED)
        original = path.read_bytes()
        self.assertEqual(original.count(b'original-test-resource'), 1)
        path.write_bytes(original.replace(b'original-test-resource', b'damaged--test-resource'))
        output = self.directory / 'damaged.json'
        with self.assertRaises((ValueError, zipfile.BadZipFile)):
            signer.sign(path, TAG, output, self.key, self.pin, 'macos')
        self.assertFalse(output.exists())
