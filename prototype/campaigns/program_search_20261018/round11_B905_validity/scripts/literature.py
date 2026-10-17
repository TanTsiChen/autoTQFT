"""Download auditable primary sources and discovery pages inside this workspace."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import threading

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'literature'
LOCK = threading.Lock()


def fetch(job):
    label, url, *rest = job
    params = rest[0] if rest else None
    OUT.mkdir(parents=True, exist_ok=True)
    record = dict(label=label, url=url, params=params,
                  utc=dt.datetime.now(dt.timezone.utc).isoformat())
    try:
        response = requests.get(url, params=params, timeout=45,
                                headers={'User-Agent': 'B905-validity-research/1.0'})
        data = response.content
        suffix = '.pdf' if data.startswith(b'%PDF') else '.djvu' if data.startswith(b'AT&TFORM') else '.zip' if data.startswith(b'PK\x03\x04') else '.json' if 'json' in response.headers.get('content-type', '') else '.html'
        path = OUT / (label + suffix)
        path.write_bytes(data)
        record.update(status=response.status_code, final_url=response.url,
                      file=str(path.relative_to(ROOT)), bytes=len(data),
                      sha256=hashlib.sha256(data).hexdigest())
        if suffix == '.pdf':
            subprocess.run(['pdftotext', '-layout', str(path), str(path.with_suffix('.txt'))], check=True)
        elif suffix == '.html':
            soup = BeautifulSoup(response.text, 'html.parser')
            for tag in soup(['script', 'style']):
                tag.decompose()
            path.with_suffix('.txt').write_text(soup.get_text(' ', strip=True))
    except Exception as error:
        record['error'] = repr(error)
    with LOCK:
        with (OUT / 'requests.jsonl').open('a') as stream:
            stream.write(json.dumps(record) + '\n')
        print(json.dumps(record), flush=True)
    return record


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--batch', required=True)
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=6) as executor:
        list(executor.map(fetch, json.loads(Path(args.batch).read_text())))
