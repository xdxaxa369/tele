import argparse
import base64
from contextlib import contextmanager
import ctypes
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import tempfile
import warnings
import zipfile
import zlib

from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


PIN_FILE = Path(__file__).with_name('qt-update-public-key.hex')
DPAPI_HEADER = b'Quantum-Tele Ed25519 DPAPI v1\x00'
ENCRYPTED_PEM = b'-----BEGIN ENCRYPTED PRIVATE KEY-----'
BASE_URL = 'https://github.com/xdxaxa369/tele/releases/download'
EXE = 'QT/QT.exe'
HELPER = 'QT/modules/x64/TelegramWidgetHelper.exe'
MARKER = 'QT/TelegramForcePortable/'
MEMBERS = {EXE, HELPER, MARKER, 'QT/LICENSE', 'QT/LEGAL'}
ZIP_LIMIT = 512 * 1024 * 1024
MEMBER_LIMIT = 1024 * 1024 * 1024


def version(tag):
    match = re.fullmatch(r'qt-v(0|[1-9][0-9]{0,9})\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\.([1-9][0-9]{0,9})', tag)
    if not match:
        raise ValueError('Expected a canonical qt-vMAJOR.MINOR.PATCH.COUNTER tag')
    major, minor, patch, counter = map(int, match.groups())
    base = major * 1_000_000 + minor * 1000 + patch
    if not 0 < base <= 0xffffffff or counter > 0xffffffff:
        raise ValueError('Version exceeds the updater format')
    return base, counter


def public_hex(key):
    return key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def passphrase(message, confirm=False):
    with warnings.catch_warnings():
        warnings.simplefilter('error', getpass.GetPassWarning)
        value = getpass.getpass(message)
        if not value:
            raise ValueError('A nonempty passphrase is required')
        if confirm and value != getpass.getpass('Confirm passphrase: '):
            raise ValueError('Passphrases do not match')
    return value.encode('utf-8')


def encrypted_pem(key, password):
    return key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                             serialization.BestAvailableEncryption(password))


def dpapi(data, protect):
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [('size', wintypes.DWORD), ('data', ctypes.POINTER(ctypes.c_ubyte))]

    crypt = ctypes.WinDLL('crypt32', use_last_error=True)
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    fn = crypt.CryptProtectData if protect else crypt.CryptUnprotectData
    description_type = wintypes.LPCWSTR if protect else ctypes.POINTER(wintypes.LPWSTR)
    fn.argtypes = [ctypes.POINTER(Blob), description_type, ctypes.POINTER(Blob),
                   ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    fn.restype = wintypes.BOOL
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
    source, output = Blob(len(data), buffer), Blob()
    try:
        if not fn(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(output)):
            raise OSError(f'Windows DPAPI failed (error {ctypes.get_last_error()})')
        return ctypes.string_at(output.data, output.size)
    finally:
        ctypes.memset(buffer, 0, len(data))
        if output.data:
            ctypes.memset(output.data, 0, output.size)
            kernel.LocalFree(output.data)


def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.qt-sign-')
    temp = Path(name)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if os.name == 'nt':
            os.rename(temp, path)
        else:
            os.link(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def small_file(path, limit=65536):
    with path.open('rb') as stream:
        data = stream.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError(f'Invalid file size: {path}')
    return data


def key_path(path):
    if path is not None:
        return path
    if os.name == 'nt' and os.environ.get('LOCALAPPDATA'):
        return Path(os.environ['LOCALAPPDATA']) / 'Quantum-Tele/signing/update-key.dpapi'
    raise ValueError('Provide --key with the path to your Ed25519 key')


def load_pem(data, password):
    key = serialization.load_pem_private_key(data, password=password)
    if not isinstance(key, Ed25519PrivateKey):
        raise ValueError('An Ed25519 private key is required')
    return key


def read_key(path):
    data = small_file(path)
    if data.startswith(DPAPI_HEADER):
        if os.name != 'nt':
            raise ValueError('Restore a password-protected backup on this operating system')
        return Ed25519PrivateKey.from_private_bytes(dpapi(data[len(DPAPI_HEADER):], False))
    if os.name == 'nt':
        raise ValueError('Use restore to import an encrypted backup into Windows DPAPI')
    password = passphrase('Signing key passphrase: ') if data.startswith(ENCRYPTED_PEM) else None
    return load_pem(data, password)


def store_key(path, key, password=None):
    if os.name == 'nt':
        raw = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                                serialization.NoEncryption())
        protected = DPAPI_HEADER + dpapi(raw, True)
    else:
        if password is None:
            password = passphrase('New signing key passphrase: ', confirm=True)
        protected = encrypted_pem(key, password)
    write_new(path, protected)


def read_pin(text):
    if not re.fullmatch(r'[0-9a-fA-F]{64}', text):
        raise ValueError('Expected a 32-byte public key in hexadecimal')
    return bytes.fromhex(text)


def ci_key():
    encoded = os.environ.pop('QT_UPDATE_SIGNING_KEY', '')
    try:
        seed = base64.b64decode(encoded, validate=True)
    except ValueError:
        seed = b''
    if len(seed) != 32 or base64.b64encode(seed).decode('ascii') != encoded:
        raise ValueError('QT_UPDATE_SIGNING_KEY must contain a base64-encoded 32-byte Ed25519 seed')
    return Ed25519PrivateKey.from_private_bytes(seed)


def check_executable(archive, member):
    with archive.open(member) as stream:
        header = stream.read(64)
        if len(header) == 64 and header[:2] == b'MZ':
            offset = int.from_bytes(header[60:64], 'little')
            if 64 <= offset <= member.file_size - 26:
                stream.seek(offset)
                pe = stream.read(26)
                if pe[:6] == b'PE\0\0\x64\x86' and pe[24:26] == b'\x0b\x02':
                    return
    raise ValueError(f'Expected a 64-bit Windows executable: {member.filename}')


@contextmanager
def package_snapshot(path):
    whole = hashlib.sha256()
    size = 0
    with path.open('rb') as source, tempfile.TemporaryFile() as snapshot:
        while block := source.read(1024 * 1024):
            size += len(block)
            if size > ZIP_LIMIT:
                raise ValueError('ZIP exceeds the native updater size limit')
            whole.update(block)
            snapshot.write(block)
        snapshot.seek(0)
        with zipfile.ZipFile(snapshot) as archive:
            yield archive, size, whole.hexdigest()


def archive_hashes(path):
    with package_snapshot(path) as (archive, _, digest):
        entries = archive.infolist()
        if len(entries) != len(MEMBERS) or {entry.filename for entry in entries} != MEMBERS:
            raise ValueError('ZIP members do not exactly match the QT Windows package')
        hashes = {}
        for entry in entries:
            directory = entry.filename == MARKER
            kind = stat.S_IFMT(entry.external_attr >> 16)
            size_allowed = entry.file_size == 0 if directory else 0 < entry.file_size <= MEMBER_LIMIT
            if (entry.orig_filename != entry.filename or entry.flag_bits & 1
                    or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                    or kind not in (0, stat.S_IFDIR if directory else stat.S_IFREG)
                    or not size_allowed):
                raise ValueError(f'Invalid ZIP member: {entry.filename}')
            if entry.filename in (EXE, HELPER):
                check_executable(archive, entry)
            with archive.open(entry) as stream:
                hashes[entry.filename] = hashlib.file_digest(stream, 'sha256').hexdigest()
        return digest, hashes[EXE], hashes[HELPER]


UNIX_BINARIES = {
    'linux64': ('QT/QT', 'QT/TelegramHelpers/TelegramWidgetHelper'),
    'macos': ('QT.app/Contents/MacOS/QT', 'QT.app/Contents/Helpers/TelegramWidgetHelper'),
}


def check_unix_binary(stream, platform, size):
    if platform == 'linux64':
        header = stream.read(64)
        if len(header) != 64 or header[:7] != b'\x7fELF\x02\x01\x01':
            return False
        kind, machine, version, _, offset = struct.unpack_from('<HHIQQ', header, 16)
        header_size, entry_size, entries = struct.unpack_from('<HHH', header, 52)
        return (kind in (2, 3) and machine == 62 and version == 1 and header_size == 64
                and entry_size == 56 and entries > 0 and header_size <= offset <= size - entries * entry_size)

    header = stream.read(8)
    if len(header) != 8:
        return False
    magic, count = struct.unpack('>II', header)
    if magic not in (0xcafebabe, 0xcafebabf) or count != 2:
        return False
    layout = '>IIIII' if magic == 0xcafebabe else '>IIQQII'
    end_of_table = 8 + count * struct.calcsize(layout)
    table = stream.read(end_of_table - 8)
    if len(table) + 8 != end_of_table:
        return False
    slices = sorted(((row[2], row[3], row[0]) for row in struct.iter_unpack(layout, table)))
    if {cpu for _, _, cpu in slices} != {0x01000007, 0x0100000c}:
        return False
    previous_end = end_of_table
    for offset, length, cpu in slices:
        if length < 32 or offset < previous_end or offset > size - length:
            return False
        stream.seek(offset)
        header = stream.read(32)
        magic, slice_cpu, _, kind = struct.unpack_from('<IIII', header)
        if (magic, slice_cpu, kind) != (0xfeedfacf, cpu, 2):
            return False
        previous_end = offset + length
    return True


def unix_hashes(path, platform):
    binaries = UNIX_BINARIES[platform]
    hashes = {}
    seen = set()
    files = set()
    directories = set()
    total = 0
    with package_snapshot(path) as (archive, size, digest):
        for entry in archive.infolist():
            name = entry.filename.rstrip('/')
            parts = name.split('/')
            kind = stat.S_IFMT(entry.external_attr >> 16)
            if (entry.orig_filename != entry.filename or '\\' in name or name in seen
                    or any(part in ('', '.', '..') for part in parts)
                    or entry.flag_bits & 1 or entry.file_size > MEMBER_LIMIT
                    or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                raise ValueError(f'Invalid ZIP member: {entry.filename}')
            parents = {'/'.join(parts[:i]) for i in range(1, len(parts))}
            total += entry.file_size
            if files & parents or (not entry.is_dir() and name in directories) or total > 3 * MEMBER_LIMIT:
                raise ValueError(f'Invalid ZIP layout or expanded size: {name}')
            directories.update(parents)
            if not entry.is_dir():
                files.add(name)
            seen.add(name)
            if platform == 'macos':
                if parts[0] != 'QT.app':
                    raise ValueError(f'Unexpected macOS package member: {entry.filename}')
            elif name not in (*binaries, 'QT', 'QT/TelegramHelpers') or (name not in binaries and not entry.is_dir()):
                raise ValueError(f'Unexpected Linux package member: {entry.filename}')
            if entry.is_dir():
                if kind not in (0, stat.S_IFDIR) or entry.file_size:
                    raise ValueError(f'Invalid directory: {name}')
                continue
            if name in binaries:
                if kind != stat.S_IFREG or not (entry.external_attr >> 16) & 0o100:
                    raise ValueError(f'Expected an executable file: {name}')
                with archive.open(entry) as stream:
                    if not check_unix_binary(stream, platform, entry.file_size):
                        raise ValueError(f'Unexpected architecture: {name}')
                with archive.open(entry) as stream:
                    hashes[name] = hashlib.file_digest(stream, 'sha256').hexdigest()
            elif kind == stat.S_IFLNK:
                if entry.file_size > 4096:
                    raise ValueError(f'Invalid link: {name}')
                link = archive.read(entry)
                if not link or link.startswith(b'/') or b'..' in link.split(b'/') or b'\x00' in link:
                    raise ValueError(f'Invalid link: {name}')
            elif kind in (0, stat.S_IFREG):
                with archive.open(entry) as stream:
                    while stream.read(1024 * 1024):
                        pass
            else:
                raise ValueError(f'Invalid member type: {name}')
        if set(hashes) != set(binaries):
            raise ValueError('ZIP is missing the application or widget helper')
        return digest, hashes[binaries[0]], hashes[binaries[1]], size


def compact_json(data):
    return json.dumps(data, separators=(',', ':')).encode('ascii')


def sign(archive, tag, output, key, pin, platform='win64'):
    base, counter = version(tag)
    if bytes.fromhex(public_hex(key)) != pin:
        raise ValueError('Signing key does not match the pinned public key')
    if platform not in ('win64', *UNIX_BINARIES) or archive.name != f'{tag}-{platform}.zip':
        raise ValueError('ZIP filename must match its release tag')
    extra = {}
    if platform == 'win64':
        zip_hash, exe_hash, helper_hash = archive_hashes(archive)
    else:
        zip_hash, exe_hash, helper_hash, extra['zip_size'] = unix_hashes(archive, platform)
    feed = compact_json({
        'tag': tag, 'base': base, 'counter': counter, 'platform': platform, **extra,
        'url': f'{BASE_URL}/{tag}/{archive.name}', 'zip_sha256': zip_hash,
        'exe_sha256': exe_hash, 'helper_sha256': helper_hash,
    })
    signature = key.sign(feed)
    key.public_key().verify(signature, feed)
    envelope = compact_json({'feed': base64.b64encode(feed).decode('ascii'),
                             'signature': base64.b64encode(signature).decode('ascii')}) + b'\n'
    try:
        write_new(output, envelope)
    except FileExistsError:
        if output.stat().st_size != len(envelope) or output.read_bytes() != envelope:
            raise


def main(argv=None):
    parser = argparse.ArgumentParser(description='Manage local QT signing keys and sign desktop update feeds.')
    commands = parser.add_subparsers(dest='command', required=True)
    for name, description in (
            ('generate', 'create a new protected signing key and print its public key'),
            ('public', 'print the public key for an existing signing key'),
            ('backup', 'write a password-protected portable backup'),
            ('restore', 'import a backup at a new key path and print its public key'),
            ('sign', 'validate the release ZIP and write its signed update feed')):
        cmd = commands.add_parser(name, help=description)
        keys = cmd.add_mutually_exclusive_group() if name == 'sign' else cmd
        keys.add_argument('--key', type=Path, help='local signing key (Windows defaults to the current userâ€™s DPAPI key)')
        if name in ('backup', 'sign'):
            cmd.add_argument('--output', type=Path, required=True)
        if name == 'restore':
            cmd.add_argument('--backup', type=Path, required=True, help='encrypted PKCS#8 backup')
        if name == 'sign':
            keys.add_argument('--ci-key', action='store_true', help='sign using the QT_UPDATE_SIGNING_KEY environment secret')
            cmd.add_argument('--platform', choices=('win64', *UNIX_BINARIES), default='win64')
            cmd.add_argument('--archive', type=Path, required=True)
            cmd.add_argument('--tag', required=True)
            pins = cmd.add_mutually_exclusive_group()
            pins.add_argument('--public-key', help='expected Ed25519 public hex')
            pins.add_argument('--public-key-file', type=Path, default=PIN_FILE,
                              help='file containing expected public hex (defaults to ci/qt-update-public-key.hex)')
    args = parser.parse_args(argv)
    try:
        if args.command == 'sign':
            expected = args.public_key
            if expected is None:
                expected = small_file(args.public_key_file, 256).decode('ascii').strip()
            pin = read_pin(expected)
            key = ci_key() if args.ci_key else read_key(key_path(args.key))
            sign(args.archive, args.tag, args.output, key, pin, args.platform)
            return
        path = key_path(args.key)
        if args.command == 'generate':
            key = Ed25519PrivateKey.generate()
            store_key(path, key)
            print(public_hex(key))
        elif args.command == 'restore':
            data = small_file(args.backup)
            if (not data.startswith(ENCRYPTED_PEM) or data.count(b'-----BEGIN ') != 1
                    or not data.rstrip().endswith(b'-----END ENCRYPTED PRIVATE KEY-----')):
                raise ValueError('Restore requires a password-protected PKCS#8 backup')
            password = passphrase('Backup passphrase: ')
            key = load_pem(data, password)
            store_key(path, key, password)
            print(public_hex(key))
        elif args.command == 'backup':
            key = read_key(path)
            password = passphrase('New backup passphrase: ', confirm=True)
            write_new(args.output, encrypted_pem(key, password))
        elif args.command == 'public':
            print(public_hex(read_key(path)))
    except (OSError, EOFError, ValueError, zipfile.BadZipFile, zlib.error,
            getpass.GetPassWarning, TypeError, UnsupportedAlgorithm) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
