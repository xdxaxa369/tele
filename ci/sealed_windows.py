import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile
import zipfile


def package(build, destination, source=None):
    build = build.resolve()
    source = source.resolve() if source else build.parent.parent
    if destination.suffix.lower() != '.zip':
        raise ValueError('The output filename must end in .zip')
    helper = 'modules/x64/TelegramWidgetHelper.exe'
    members = (
        (build, 'tele.exe', 'Tele Sealed.exe'),
        (build, helper, helper),
        (source, 'LICENSE', 'LICENSE'),
        (source, 'LEGAL', 'LEGAL'),
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as staging:
        archive = Path(staging) / 'archive.zip'
        with zipfile.ZipFile(archive, 'w') as bundle:
            marker = zipfile.ZipInfo('Tele Sealed/TelegramForcePortable/')
            marker.external_attr = (0o40755 << 16) | 0x10
            bundle.writestr(marker, b'')
            for root, relative, name in members:
                path = (root / relative).resolve(strict=True)
                if not path.is_relative_to(root) or not path.is_file():
                    raise ValueError(f'Invalid package input: {root / relative}')
                entry = zipfile.ZipInfo('Tele Sealed/' + name)
                entry.compress_type = zipfile.ZIP_DEFLATED
                entry.external_attr = (0o100755 if name.endswith('.exe') else 0o100644) << 16
                entry.file_size = path.stat().st_size
                if not entry.file_size:
                    raise ValueError(f'Empty package input: {path}')
                with path.open('rb') as original, bundle.open(entry, 'w') as packed:
                    shutil.copyfileobj(original, packed, 1024 * 1024)
        with archive.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        checksum = Path(staging) / 'checksum'
        checksum.write_bytes(f'{digest}  {destination.name}\n'.encode('utf-8'))
        archive.replace(destination)
        checksum.replace(destination.with_name(destination.name + '.sha256'))


def main():
    parser = argparse.ArgumentParser(description='Package the portable Tele Sealed build for Windows.')
    commands = parser.add_subparsers(dest='command', required=True)
    command = commands.add_parser('package')
    command.add_argument('build', type=Path, help='directory containing tele.exe and modules/x64')
    command.add_argument('destination', type=Path, help='output .zip path')
    command.add_argument('--source', type=Path, help='tdesktop checkout with LICENSE and LEGAL (default: <source>/out/Release layout)')
    args = parser.parse_args()
    try:
        package(args.build, args.destination, args.source)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
