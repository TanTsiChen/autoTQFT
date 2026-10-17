"""Reproducible, logged literature discovery; no mathematical tests here."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "literature"
QUERIES = {
    "B901": "commuting projector higher central charge",
    "B902": "intrinsic sign problems topological quantum field theories",
    "B903": "double semion intrinsic sign problem",
    "B904": "vertex operator algebra sqrt 2 E8 orbifold fusion",
    "B905": "holomorphic vertex operator algebra elementary abelian orbifold central charge",
    "B906": "reconstruction modular tensor categories vertex operator algebras central charge",
    "B907": "braided tensor categories extensions vertex operator algebras",
    "B908": "rank modular category cyclic Tannakian subcategory",
    "B909": "soft braided autoequivalences topological quantum gates",
    "B910": "anomalous symmetries quantum double obstruction",
    "B911": "symmetry preserved gapped boundary stacking obstruction",
    "B912": "anyon condensation continuous phase transition",
    "B913": "intrinsic sign problem non abelian quantum dimension",
}

def fetch(label, url, params=None):
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    record = {"label": label, "started_utc": stamp, "url": url, "params": params}
    try:
        r = requests.get(url, params=params, timeout=40)
        record.update(status=r.status_code, final_url=r.url, bytes=len(r.content))
        suffix = ".pdf" if r.content.startswith(b"%PDF") else ".html"
        path = OUT / (label + suffix)
        path.write_bytes(r.content)
        record.update(file=str(path.relative_to(ROOT)), sha256=hashlib.sha256(r.content).hexdigest())
        if suffix == ".html":
            soup = BeautifulSoup(r.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            body = soup.get_text(" ", strip=True)
            (OUT / (label + ".txt")).write_text(body)
            record["text_excerpt"] = body[:1200]
            hits = []
            for item in soup.select("li.arxiv-result"):
                title = item.select_one("p.title")
                abstract = item.select_one("span.abstract-full")
                link = item.select_one("p.list-title a")
                hits.append({"title": title.get_text(" ", strip=True) if title else "",
                             "url": link.get("href") if link else None,
                             "abstract": abstract.get_text(" ", strip=True) if abstract else ""})
            record["arxiv_hits"] = hits
    except Exception as e:
        record["error"] = str(e)
    with (OUT / "requests.jsonl").open("a") as f:
        f.write(json.dumps(record) + "\n")
    return record

def listing(card, query):
    out = fetch(card + "_arxiv", "https://arxiv.org/search/",
                {"query": query, "searchtype": "all", "abstracts": "show", "order": "-announced_date_first", "size": 50})
    print(card, out.get("status"), [(x["title"], x["url"]) for x in out.get("arxiv_hits", [])[:12]], flush=True)
    time.sleep(1)
    return out

def api(label, query, count=12):
    out = fetch(label + "_api", "https://export.arxiv.org/api/query",
                {"search_query": query, "max_results": count})
    if out.get("status") == 200:
        soup = BeautifulSoup((ROOT / out["file"]).read_text(), "xml")
        hits = [{"title": e.title.get_text(" ", strip=True),
                 "url": e.id.get_text(strip=True),
                 "abstract": e.summary.get_text(" ", strip=True)} for e in soup.find_all("entry")]
        (OUT / (label + "_api.entries.json")).write_text(json.dumps(hits, indent=2))
        print(label, hits, flush=True)
    else:
        print(label, out.get("status"), out.get("error"), flush=True)
    time.sleep(3)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--card", action="append")
    ap.add_argument("--query")
    ap.add_argument("--label")
    ap.add_argument("--url")
    args = ap.parse_args()
    if args.url:
        r = fetch(args.label, args.url)
        print(json.dumps(r, indent=2))
    elif args.query:
        listing(args.label, args.query)
    else:
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda c: listing(c, QUERIES[c]), args.card or QUERIES))
