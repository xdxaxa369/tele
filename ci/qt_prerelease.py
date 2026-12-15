import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


REPO = 'xdxaxa369/tele'
WORKFLOW = '.github/workflows/qt-build.yml'
TARGETS = {
    'windows': ('win64',),
    'linux': ('linux64',),
    'windows-linux': ('win64', 'linux64'),
    'all': ('win64', 'linux64'),
}


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def api(endpoint):
    return json.loads(command('gh', 'api', f'repos/{REPO}/{endpoint}'))


def check_ref(tag):
    if (os.environ['GITHUB_REPOSITORY'] != REPO or os.environ['GITHUB_REF'] != f'refs/tags/{tag}'
            or not re.fullmatch(r'qt-v[0-9]+\.[0-9]+\.[0-9]+\.[1-9][0-9]*', tag)):
        raise ValueError('Run the prerelease on the original QT tag.')
    commit = command('git', 'rev-parse', 'HEAD')
    remote = command('git', 'ls-remote', '--exit-code', f'https://github.com/{REPO}.git',
                     f'refs/tags/{tag}', f'refs/tags/{tag}^{{}}')
    if remote.splitlines()[-1].split()[0] != commit:
        raise ValueError('The release tag no longer matches this commit.')
    return commit


def select(run, artifacts, tag, commit, targets, current, windows_id):
    if (run['path'] != WORKFLOW or run['repository']['full_name'] != REPO
            or run['head_repository']['full_name'] != REPO or run['head_sha'] != commit
            or run['head_branch'] not in (tag, 'qt') or run['event'] not in ('push', 'workflow_dispatch')):
        raise ValueError('Expected QT Build from this fork and the exact tagged commit.')
    if current:
        if run['event'] != 'push' or run['head_branch'] != tag or targets != TARGETS['windows'] or not windows_id:
            raise ValueError('Only the current Windows tag build can publish automatically.')
    elif run['status'] != 'completed' or run['conclusion'] not in ('success', 'failure') or windows_id:
        raise ValueError('Choose a finished QT Build run.')
    result = []
    for target in targets:
        pattern = re.compile(re.escape(f'{tag}-{target}-') + r'([1-9][0-9]*)')
        candidates = []
        for artifact in artifacts:
            match = pattern.fullmatch(artifact['name'])
            if not match:
                continue
            if current and str(artifact['id']) != windows_id:
                continue
            attempt = int(match[1])
            if not 1 <= attempt <= run['run_attempt']:
                raise ValueError('Unexpected artifact attempt.')
            candidates.append((attempt, artifact))
        if not candidates or len({n for n, _ in candidates}) != len(candidates):
            raise ValueError(f'No unambiguous tested download for {target}.')
        artifact = max(candidates, key=lambda a: a[0])[1]
        source = artifact['workflow_run']
        if (source['id'] != run['id'] or source['head_sha'] != commit or artifact['expired']
                or not re.fullmatch('[1-9][0-9]*', str(artifact['id']))
                or not re.fullmatch(r'sha256:[a-f0-9]{64}', artifact.get('digest') or '')
                or (current and str(artifact['id']) != windows_id)):
            raise ValueError(f'Invalid or expired download for {target}.')
        result.append(str(artifact['id']))
    return result


def find_previews(tag, commit):
    sources = {}
    runs = api(f'actions/workflows/qt-build.yml/runs?head_sha={commit}&branch=qt&event=workflow_dispatch&per_page=20')
    for run in runs['workflow_runs']:
        if (run['head_sha'] != commit or run['head_branch'] != 'qt' or run['event'] != 'workflow_dispatch'
                or run['status'] != 'completed' or run['conclusion'] not in ('success', 'failure')):
            continue
        listing = api(f"actions/runs/{run['id']}/artifacts?per_page=100")
        if listing['total_count'] != len(listing['artifacts']):
            continue
        for platform, target in [('windows', 'win64'), ('linux', 'linux64'), ('macos', 'macos-arm64-test')]:
            if platform in sources:
                continue
            try:
                artifact, = select(run, listing['artifacts'], tag, commit, (target,), False, '')
            except ValueError:
                continue
            sources[platform] = (run['id'], artifact)
        if len(sources) == 3:
            break
    return sources


def reuse(tag, commit):
    try:
        sources = find_previews(tag, commit)
    except (subprocess.CalledProcessError, KeyError, TypeError, ValueError):
        print('::warning::Could not confirm a matching preview. Building from source.')
        return
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output, \
            open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as summary:
        for platform, (run, artifact) in sources.items():
            print(f'{platform}={run}', file=output)
            link = f'https://github.com/{REPO}/actions/runs/{run}/artifacts/{artifact}'
            print(f'* Reusing [{platform} from preview {run}]({link})', file=summary)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify(tag, targets, signed=False):
    files = []
    for target in targets:
        archive = Path('dist') / f'{tag}-{target}.zip'
        checksum = archive.with_suffix('.zip.sha256')
        if checksum.read_bytes() != f'{digest(archive)}  {archive.name}\n'.encode():
            raise ValueError(f'Checksum mismatch for {archive.name}.')
        files.extend((archive, checksum))
        if signed:
            files.append(Path('dist') / f'qt-update-{target}.json')
    if set(Path('dist').iterdir()) != set(files) or any(
            path.is_symlink() or not path.is_file() or not path.stat().st_size for path in files):
        raise ValueError('Unexpected release files.')
    return files


def publish(tag, files):
    view = subprocess.run(['gh', 'release', 'view', tag, '-R', REPO, '--json', 'isDraft,isPrerelease,assets'],
                          text=True, capture_output=True)
    if view.returncode:
        if view.returncode != 1 or view.stderr.strip().lower() != 'release not found':
            raise ValueError('Could not confirm the prerelease status on GitHub.')
        notes = Path('docs/qt-release-notes.md')
        if not notes.read_text(encoding='utf-8').strip():
            raise ValueError('Missing release notes.')
        command('gh', 'release', 'create', tag, '-R', REPO, '--verify-tag', '--prerelease', '--latest=false',
                '--title', f'QT (Quantum-Tele) {tag[3:]}', '--notes-file', str(notes), *map(str, files))
        return
    release = json.loads(view.stdout)
    if not release['isPrerelease'] or release['isDraft']:
        raise ValueError('Only an existing public prerelease can receive additional downloads.')
    existing = {a['name']: a['digest'] for a in release['assets']}
    missing = []
    for path in files:
        if path.name not in existing:
            missing.append(path)
        elif existing[path.name] != 'sha256:' + digest(path):
            raise ValueError(f'Refusing to overwrite {path.name}.')
    if missing:
        command('gh', 'release', 'upload', tag, '-R', REPO, *map(str, missing))


def main(mode):
    tag = os.environ['TAG']
    commit = check_ref(tag)
    if mode == 'reuse':
        reuse(tag, commit)
        return
    targets = TARGETS[os.environ['PLATFORMS']]
    if mode == 'select':
        source = os.environ['FROM_RUN']
        if not re.fullmatch('[1-9][0-9]{0,18}', source):
            raise ValueError('Invalid source run ID.')
        run = api(f'actions/runs/{source}')
        for delay in (0, 2, 4, 8):
            if delay:
                time.sleep(delay)
            listing = api(f'actions/runs/{source}/artifacts?per_page=100')
            requested = os.environ.get('WINDOWS_ID')
            if not requested or any(str(a['id']) == requested for a in listing['artifacts']):
                break
        if str(run['id']) != source or listing['total_count'] != len(listing['artifacts']):
            raise ValueError('Unexpected run or incomplete artifact list.')
        ids = select(run, listing['artifacts'], tag, commit, targets, source == os.environ['GITHUB_RUN_ID'],
                     os.environ.get('WINDOWS_ID'))
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output:
            print('artifacts=' + ','.join(ids), file=output)
            print('platforms=' + ' '.join(targets), file=output)
    elif mode == 'verify':
        verify(tag, targets)
    elif mode == 'publish':
        publish(tag, verify(tag, targets, signed=True))
    else:
        raise ValueError('Unknown prerelease step.')


if __name__ == '__main__':
    try:
        main(sys.argv[1])
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
