"""Download public source/data files into this workspace, recording hashes."""
from pathlib import Path
import hashlib
import json
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'sources'
SOURCES = {
    'catalogue.html': 'https://www.math.rwth-aachen.de/~Gabriele.Nebe/LATTICES/',
    'binary_codes.html': 'https://www.math.is.tohoku.ac.jp/~munemasa/research/codes/sd2.htm',
    'krr.html': 'https://arxiv.org/html/2411.13646v2',
    '32-II.magma': 'https://www.math.is.tohoku.ac.jp/~munemasa/research/codes/data/2/32-II.magma',
    'liu_thesis.pdf': 'https://thesis.caltech.edu/2055/1/thesis.pdf',
}
for name in ['Q32','Q32a','KV32RM','KV32QR','KV32G','KV32F','KV32U',
             'KV32C1','KV32C2','KV32C3','KV32C4','KV32C5',
             'KV32G1','KV32G2','KV32G3','KV32G4','KV32S3']:
    SOURCES[name+'.html']='https://www.math.rwth-aachen.de/~Gabriele.Nebe/LATTICES/'+name+'.html'

def fetch(name, url):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    if not path.exists():
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        path.write_bytes(response.content)
    body = path.read_bytes()
    if name.endswith('.html'):
        soup = BeautifulSoup(body, 'html.parser')
        path.with_suffix('.txt').write_text(soup.get_text(' ', strip=True))
    return {'file': str(path.relative_to(ROOT)), 'url': url,
            'sha256': hashlib.sha256(body).hexdigest(), 'bytes': len(body)}

if __name__ == '__main__':
    manifest = [fetch(name, url) for name, url in SOURCES.items()]
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    for entry in manifest:
        print(entry['file'], entry['bytes'])
