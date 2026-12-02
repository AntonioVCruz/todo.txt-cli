"""Opt-in Windows desktop CI; build source, then execute repo definitions."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/desktop-package'
REPORTS = OUT / 'ci'
BUILD = OUT / 'ci-build'
PACKAGE = BUILD / 'todo-cli-desktop-win64.zip'


def configured(environment):
    return (environment.get('TESTRIGOR_E2E_ENABLED') == 'true'
            and bool(environment.get('TESTRIGOR_API_KEY', '').strip())
            and bool(re.fullmatch(r'[A-Za-z0-9_-]+', environment.get('TESTRIGOR_SUITE_ID', ''))))


def gate():
    enabled = 'true' if configured(os.environ) else 'false'
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output:
            output.write(f'enabled={enabled}\n')
    print(f'Desktop E2E enabled: {enabled}. Requires explicit opt-in, suite ID and token.')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build():
    if sys.platform != 'win32':
        raise SystemExit('The portable package must be built and verified on Windows.')
    REPORTS.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location('desktop_builder', ROOT / 'packaging/windows/build.py')
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    builder.OUT = BUILD
    downloads = BUILD / 'downloads'
    downloads.mkdir(parents=True, exist_ok=True)
    inputs = [(builder.RUNTIME_NAME, builder.RUNTIME_URL, builder.RUNTIME_SHA256)]
    inputs += [(name, f'https://raw.githubusercontent.com/git-for-windows/git-sdk-64/{builder.SDK_REVISION}/usr/bin/{name}', sha)
               for name, sha in builder.BUILD_TOOLS.items()]
    for name, url, expected in inputs:
        target = downloads / name
        if not target.exists() or digest(target) != expected:
            with urllib.request.urlopen(url, timeout=120) as response, target.open('wb') as output:
                shutil.copyfileobj(response, output)
        if digest(target) != expected:
            raise SystemExit(f'Download checksum mismatch: {name}')
    builder.main()
    with zipfile.ZipFile(PACKAGE) as archive:
        metadata = json.loads(archive.read('todo-cli-desktop-win64/BUILD-INFO.json'))
    packages = [p for p in BUILD.glob('build-*/todo-cli-desktop-win64')
                if json.loads((p / 'BUILD-INFO.json').read_text(encoding='utf-8')) == metadata]
    package = max(packages, key=lambda p: p.stat().st_mtime)
    built_version = (package / 'app/VERSION-FILE').read_text(encoding='utf-8').strip().split('=', 1)[1].strip('"')
    if built_version != metadata['project_version']:
        raise SystemExit('Built package version differs from its recorded snapshot.')
    environment = os.environ.copy()
    environment['PATH'] = str(package / 'runtime/usr/bin') + os.pathsep + environment.get('PATH', '')
    environment.pop('BASH_ENV', None)
    environment.pop('ENV', None)
    subprocess.run([str(package / 'runtime/usr/bin/bash.exe'), '--noprofile', '--norc',
                    str(package / 'e2e/windows/install-todo.sh'), 'verify'],
                   cwd=package, env=environment, check=True)
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    if metadata['project_commit'] != source:
        raise SystemExit('Built package source does not match checkout.')
    files = sorted((ROOT / 'e2e/testrigor').glob('test-cases/*.yaml'))
    files += sorted((ROOT / 'e2e/testrigor').glob('rules/*.txt'))
    files += [ROOT / 'e2e/testrigor/ci.py', ROOT / 'e2e/testrigor/collect-junit.cjs',
              ROOT / '.github/workflows/e2e-tests.yml']
    identity = {'source_commit': source, 'package_sha256': digest(PACKAGE),
                'cli_version': '3.0.0', 'build_info': metadata,
                'harness_sha256': {p.relative_to(ROOT).as_posix(): digest(p) for p in files}}
    (REPORTS / 'identity.json').write_text(json.dumps(identity, indent=2) + '\n', encoding='utf-8')


def run():
    suite = os.environ.get('TESTRIGOR_SUITE_ID', '')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', suite) or not os.environ.get('TESTRIGOR_API_KEY', '').strip():
        raise SystemExit('Missing or invalid testRigor configuration.')
    identity = json.loads((REPORTS / 'identity.json').read_text(encoding='utf-8'))
    if identity['source_commit'] != os.environ.get('SOURCE_COMMIT') or digest(PACKAGE) != identity['package_sha256']:
        raise SystemExit('Package identity differs from workflow source.')
    cli = shutil.which('testrigor')
    if not cli:
        raise SystemExit('Install @testrigor/testrigor-cli@3.0.0 first.')
    # No authoritative replacement in routine CI. Only active directories are sent.
    command = [cli, 'test-suite', 'run', suite,
               '--file-path', str(PACKAGE),
               '--test-cases-path', 'e2e/testrigor/test-cases/*.yaml',
               '--rules-path', 'e2e/testrigor/rules/*.txt',
               '--branch', os.environ['SOURCE_BRANCH'], '--commit', os.environ['SOURCE_COMMIT'],
               '--junit-report-save-path', str(REPORTS / 'junit.xml')]
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    token = os.environ['TESTRIGOR_API_KEY']
    output = (result.stdout or '').replace(token, '[REDACTED]')
    (REPORTS / 'cli.log').write_text(output, encoding='utf-8')
    print(output.encode('ascii', errors='replace').decode('ascii'))
    report = REPORTS / 'junit.xml'
    match = re.search(r'https://app\.testrigor\.com/(?:test-suites|suites)/([A-Za-z0-9_-]+)/runs/([A-Za-z0-9_-]+)', output)
    if not report.exists():
        run_id = match.group(2) if match and match.group(1) == suite else '-'
        subprocess.run(['node', str(ROOT / 'e2e/testrigor/collect-junit.cjs'),
                        suite, run_id, str(report)], cwd=ROOT)
    if result.returncode == 0:
        if not report.exists():
            raise SystemExit('CLI passed but JUnit report is missing.')
        xml = ET.parse(report).getroot()
        expected = len(list((ROOT / 'e2e/testrigor/test-cases').glob('*.yaml')))
        if (len(xml.findall('.//testcase')) != expected
                or any(xml.findall('.//' + tag) for tag in ('failure', 'error', 'skipped'))):
            raise SystemExit('CLI passed but JUnit does not confirm the full suite.')
    raise SystemExit(result.returncode)


if __name__ == '__main__':
    commands = {'gate': gate, 'build': build, 'run': run}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit('Usage: ci.py {gate|build|run}')
    commands[sys.argv[1]]()
