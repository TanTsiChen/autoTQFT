"""Archive primary sources in this directory; no writes to inputs/."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import datetime, hashlib, json, subprocess
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'sources'
SOURCES = {
    'ms': 'https://users.math.msu.edu/users/meierfra/Preprints/2monster/maxmon.pdf',
    'meier_ii': 'https://users.math.msu.edu/users/meierfra/Preprints/2monster/2MNC.pdf',
    'huang': 'https://arxiv.org/pdf/hep-th/9406190',
    'yamauchi': 'https://arxiv.org/pdf/math/0312164',
    'vems': 'https://arxiv.org/pdf/1507.08142',
    'golay_niemeier': 'https://arxiv.org/pdf/1307.5793',
    'bls': 'https://arxiv.org/pdf/2203.15992',
    'adl': 'https://arxiv.org/pdf/2303.02364',
    'triply_even': 'https://arxiv.org/pdf/1012.4134',
}

def fetch(item):
    name, url = item
    record = {'name': name, 'url': url, 'utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        r = requests.get(url, timeout=45)
        record.update(status=r.status_code, final_url=r.url)
        r.raise_for_status()
        assert r.content.startswith(b'%PDF'), 'not PDF'
        path = OUT / (name + '.pdf')
        path.write_bytes(r.content)
        record.update(file=str(path.relative_to(ROOT)), sha256=hashlib.sha256(r.content).hexdigest())
        subprocess.run(['pdftotext', '-layout', str(path), str(path.with_suffix('.txt'))], check=True)
    except Exception as e:
        record['error'] = repr(e)
    return record

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        records = list(pool.map(fetch, SOURCES.items()))
    (OUT / 'manifest.json').write_text(json.dumps(records, indent=2) + '\n')
    for record in records:
        print(json.dumps(record), flush=True)
