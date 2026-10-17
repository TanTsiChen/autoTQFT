"""Save reproducible network searches and paper text; run in instrMCPdev."""
import argparse, concurrent.futures, datetime, hashlib, json, pathlib, re
import requests
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'literature'
OUT.mkdir(parents=True, exist_ok=True)

def retrieve(task):
    key, url, params = task
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    rec = dict(key=key, url=url, params=params, accessed_utc=stamp)
    try:
        r = requests.get(url, params=params, timeout=35,
                         headers={'User-Agent':'Mozilla/5.0 (academic literature audit)'})
        rec.update(status=r.status_code, final_url=r.url,
                   sha256=hashlib.sha256(r.content).hexdigest())
        suffix = '.pdf' if r.content.startswith(b'%PDF') else '.html'
        dest = OUT / (key+suffix); dest.write_bytes(r.content)
        rec['file'] = str(dest.relative_to(ROOT))
        if suffix == '.pdf':
            from pypdf import PdfReader
            text = '\n'.join(p.extract_text() or '' for p in PdfReader(dest).pages)
        else:
            soup = BeautifulSoup(r.text, 'html.parser')
            for tag in soup(['script','style']): tag.decompose()
            text = soup.get_text(' ', strip=True)
            links = [{'text':a.get_text(' ',strip=True), 'href':a.get('href')}
                     for a in soup.find_all('a',href=True)]
            (OUT/(key+'.links.json')).write_text(json.dumps(links,ensure_ascii=False,indent=2))
        (OUT/(key+'.txt')).write_text(text)
        rec['text_length'] = len(text)
        rec['retrieval_grade'] = ('BLOCKED_OR_STUB' if r.status_code != 200 or len(text)<800
                                  or 'unusual traffic' in text.lower() else 'RETRIEVED_NEEDS_REVIEW')
        rec['excerpt'] = text[:1800]
    except Exception as e: rec.update(error=str(e), retrieval_grade='ERROR')
    return rec

def run(tasks):
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for rec in ex.map(retrieve,tasks):
            with (OUT/'search_log.jsonl').open('a') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
            print(json.dumps(rec,ensure_ascii=False),flush=True)

if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('task_file'); args=p.parse_args()
    run(json.loads(pathlib.Path(args.task_file).read_text()))
