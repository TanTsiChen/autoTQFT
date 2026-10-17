"""Archive public sources and failures; run with python in instrMCPdev.

Usage: python scripts/fetch_sources.py NAME URL [NAME URL ...]
The response bytes, extracted text, status, timestamp, and SHA-256 are saved.
No input files are modified. Independent HTTP reads run concurrently.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'literature'


def fetch(item):
    name, url = item
    OUT.mkdir(parents=True, exist_ok=True)
    record = {'name': name, 'url': url,
              'accessed_utc': datetime.now(timezone.utc).isoformat()}
    try:
        r = requests.get(url, timeout=35, headers={'User-Agent': 'Mozilla/5.0'})
        data = r.content
        suffix = '.pdf' if data.startswith(b'%PDF') else '.html'
        path = OUT / (name + suffix)
        path.write_bytes(data)
        record.update(status=r.status_code, final_url=r.url, bytes=len(data),
                      sha256=hashlib.sha256(data).hexdigest(),
                      file=str(path.relative_to(ROOT)))
        if suffix == '.pdf':
            p = subprocess.run(['pdftotext', '-layout', str(path),
                                str(OUT / (name + '.txt'))],
                               capture_output=True, text=True, timeout=30)
            record['pdftotext_exit'] = p.returncode
        else:
            (OUT / (name + '.txt')).write_text(
                BeautifulSoup(r.text, 'html.parser').get_text(' ', strip=True))
    except Exception as e:
        record['error'] = str(e)
    (OUT / (name + '.metadata.json')).write_text(json.dumps(record, indent=2) + '\n')
    return record


if __name__ == '__main__':
    args = sys.argv[1:]
    if len(args) % 2:
        raise SystemExit('Supply NAME URL pairs')
    with ThreadPoolExecutor(max_workers=6) as pool:
        for record in pool.map(fetch, zip(args[::2], args[1::2])):
            print(json.dumps(record), flush=True)
