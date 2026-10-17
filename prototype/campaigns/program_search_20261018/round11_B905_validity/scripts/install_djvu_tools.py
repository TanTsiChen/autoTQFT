"""Install just the public conda-forge DjVu command-line tools locally.

No global environment is mutated. Run from conda instrMCPdev. Package metadata
and hashes are saved with the research evidence.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import zipfile

import requests
import zstandard

ROOT = Path(__file__).resolve().parents[1]
PREFIX = ROOT / 'tools' / 'djvu'
CACHE = ROOT / 'tools' / 'packages'


def install(name):
    response = requests.get(f'https://api.anaconda.org/package/conda-forge/{name}', timeout=45)
    response.raise_for_status()
    metadata = response.json()
    candidates = [f for f in metadata['files'] if f.get('attrs', {}).get('subdir') == 'osx-arm64']
    candidate = candidates[-1]
    url = 'https:' + candidate['download_url']
    archive = CACHE / candidate['basename'].split('/')[-1]
    data = requests.get(url, timeout=60).content
    archive.write_bytes(data)
    print(name, len(data), flush=True)
    if archive.suffix == '.conda':
        with zipfile.ZipFile(archive) as z:
            member = next(x for x in z.namelist() if x.startswith('pkg-'))
            with zstandard.ZstdDecompressor().stream_reader(z.open(member)) as stream:
                with tarfile.open(fileobj=stream, mode='r|') as t:
                    t.extractall(PREFIX, filter='data')
    else:
        with tarfile.open(archive) as t:
            t.extractall(PREFIX, filter='data')
    return dict(name=name, url=url, file=str(archive.relative_to(ROOT)),
                sha256=hashlib.sha256(data).hexdigest(), depends=candidate['attrs'].get('depends'))


if __name__ == '__main__':
    PREFIX.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    # Independent downloads; extraction of distinct packages to the same prefix
    # is done sequentially to avoid metadata races.
    records = [install(name) for name in ('djvulibre', 'libjpeg-turbo', 'libtiff', 'libcxx',
                                         'libwebp-base', 'lerc', 'libdeflate', 'liblzma', 'libzlib', 'zstd')]
    (ROOT/'results/djvu_toolchain.json').write_text(json.dumps(records, indent=2)+'\n')
    subprocess.run(['otool', '-L', str(PREFIX/'lib/libdjvulibre.21.dylib')], check=True)
