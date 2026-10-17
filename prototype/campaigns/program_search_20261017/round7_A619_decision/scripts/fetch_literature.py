"""Fetch a source with a local URL/status/hash record; no browser state is used."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup


def fetch(name, url):
    root = Path(__file__).resolve().parents[1] / 'results' / 'literature'
    root.mkdir(parents=True, exist_ok=True)
    record = {'name': name, 'url': url, 'accessed': datetime.now(timezone.utc).isoformat()}
    try:
        response = requests.get(url, timeout=45, headers={'User-Agent': 'Mozilla/5.0'})
        body = response.content
        suffix = '.pdf' if body.startswith(b'%PDF') else '.html'
        path = root / (name + suffix)
        path.write_bytes(body)
        record.update(status=response.status_code, final_url=response.url,
                      sha256=hashlib.sha256(body).hexdigest(), bytes=len(body), file=str(path.relative_to(root.parent.parent)))
        if suffix == '.pdf':
            subprocess.run(['pdftotext', '-layout', str(path), str(root / (name + '.txt'))], check=True)
        else:
            (root / (name + '.txt')).write_text(BeautifulSoup(response.text, 'html.parser').get_text(' ', strip=True))
    except Exception as exc:
        record['error'] = str(exc)
    (root / (name + '.metadata.json')).write_text(json.dumps(record, indent=2) + '\n')
    return record


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('url')
    args = parser.parse_args()
    print(json.dumps(fetch(args.name, args.url), indent=2))
