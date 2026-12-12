#!/usr/bin/env python3
"""Check the catalog and signed release archives on macOS. SPDX-License-Identifier: LGPL-3.0-only"""
import argparse
import hashlib
import json
import plistlib
import re
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

INDEX = Path(__file__).resolve().parents[1] / 'index.json'
EXTENSIONS = ('.isixplugin', '.horosplugin', '.osirixplugin')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def https(url):
    parsed = urlsplit(url)
    require(parsed.scheme == 'https' and parsed.hostname and not parsed.username, 'HTTPS URL required')
    return parsed


class SecureRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        https(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def schema(entry):
    def text(value):
        return isinstance(value, str) and bool(value.strip())

    for key in ('identifier', 'name', 'author', 'license', 'bundle', 'version', 'minimumIsiXVersion'):
        require(text(entry[key]), key)
    for key in ('version', 'minimumIsiXVersion'):
        require(re.fullmatch(r'[0-9]+(?:\.[0-9]+)*', entry[key]), key)
    require(text(entry['summary']['en']) and all(map(text, entry['summary'].values())), 'summary')
    require(Path(entry['bundle']).name == entry['bundle'] and entry['bundle'].endswith(EXTENSIONS), 'bundle')
    arch = entry['architectures']
    require(isinstance(arch, list) and arch and len(arch) == len(set(arch))
            and set(arch) <= {'arm64', 'x86_64'}, 'architectures')
    source = https(entry['source']['url'])
    require(re.fullmatch('[a-fA-F0-9]{40}', entry['source']['revision']), 'source commit')
    download = entry['download']
    url = https(download['url'])
    match = re.fullmatch(r'/([^/]+/[^/]+)/releases/download/([^/]+)/([^/]+\.zip)', url.path)
    require(url.hostname == 'github.com' and match and unquote(match[2]).lower() != 'latest'
            and not url.query and not url.fragment, 'tagged GitHub release required')
    require(match[1].lower() == 'thalesmms/isixplugins' or
            (source.hostname == 'github.com' and source.path.strip('/').lower() == match[1].lower()),
            'release must be hosted here or by the source repository')
    require(type(download['size']) is int and download['size'] > 0, 'size')
    require(re.fullmatch('[a-f0-9]{64}', download['sha256']), 'sha256')


def inspect(path, directory):
    with zipfile.ZipFile(path) as archive:
        roots = set()
        for item in archive.infolist():
            name = PurePosixPath(item.filename)
            require(name.parts and not name.is_absolute() and '..' not in name.parts
                    and not stat.S_ISLNK(item.external_attr >> 16), 'unsafe ZIP member')
            roots.add(name.parts[0])
        require(len(roots) == 1 and next(iter(roots)).endswith(EXTENSIONS), 'expected one root bundle')
    bundle = directory / roots.pop()
    subprocess.run(['ditto', '-x', '-k', path, directory], check=True)
    info = plistlib.loads((bundle / 'Contents/Info.plist').read_bytes())
    exe = info['CFBundleExecutable']
    require(Path(exe).name == exe, 'invalid executable name')
    arch = subprocess.check_output(['lipo', '-archs', bundle / 'Contents/MacOS' / exe], text=True).split()
    subprocess.run(['codesign', '--verify', '--deep', '--strict', bundle], check=True)
    signer = subprocess.check_output(['codesign', '-dv', '--verbose=4', bundle], stderr=subprocess.STDOUT, text=True)
    require('Authority=Developer ID Application:' in signer, 'Developer ID Application required')
    subprocess.run(['xcrun', 'stapler', 'validate', bundle], check=True, stdout=sys.stderr)
    return dict(bundle=bundle.name, identifier=info['CFBundleIdentifier'], architectures=sorted(arch),
                version=info.get('CFBundleShortVersionString') or info['CFBundleVersion'])


def verify(entry):
    download = entry['download']
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'release.zip'
        digest = hashlib.sha256()
        with build_opener(SecureRedirect).open(download['url'], timeout=30) as response, path.open('wb') as out:
            while chunk := response.read(1024 * 1024):
                require(out.tell() + len(chunk) <= download['size'], 'oversized release')
                digest.update(chunk)
                out.write(chunk)
        require(path.stat().st_size == download['size'] and digest.hexdigest() == download['sha256'], 'size or hash mismatch')
        for key, value in inspect(path, Path(tmp) / 'stage').items():
            require(value == (sorted(entry[key]) if key == 'architectures' else entry[key]), 'mismatch in ' + key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entry', type=Path)
    args = parser.parse_args()
    if args.entry:
        def ask(label):
            print(label, file=sys.stderr, end=' ', flush=True)
            return input().strip()

        with tempfile.TemporaryDirectory() as tmp:
            entry = inspect(args.entry, Path(tmp) / 'stage')
        entry.update(name=ask('Name'), author=ask('Author'), summary={'en': ask('Summary in English')},
                     license=ask('License'), source=dict(url=ask('Source URL'), revision=ask('Commit SHA')),
                     minimumIsiXVersion=ask('Minimum IsiX version'),
                     download=dict(url=ask('Tagged download URL'), size=args.entry.stat().st_size,
                                   sha256=hashlib.sha256(args.entry.read_bytes()).hexdigest()))
        schema(entry)
        print(json.dumps(entry, indent=2, ensure_ascii=False))
        return
    data = json.loads(INDEX.read_text(encoding='utf-8'))
    require(type(data['format']) is int and data['format'] == 1 and isinstance(data['plugins'], list), 'invalid catalog')
    seen = set()
    for entry in data['plugins']:
        schema(entry)
        require(entry['identifier'] not in seen, 'duplicate identifier')
        seen.add(entry['identifier'])
        verify(entry)
    print(f'Verified {len(seen)} plugins')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError, AttributeError, KeyError, zipfile.BadZipFile, subprocess.CalledProcessError) as exc:
        sys.exit(f'Invalid catalog or release: {exc}')
