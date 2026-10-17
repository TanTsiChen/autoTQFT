"""Logged literature requests for B905. Run in conda instrMCPdev."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import threading
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "literature"
LOCK = threading.Lock()


def fetch(label, url, params=None):
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"label": label, "time_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
           "url": url, "params": params}
    try:
        r = requests.get(url, params=params, timeout=35,
                         headers={"User-Agent": "B905-research-audit/1.0"})
        suffix = ".pdf" if r.content.startswith(b"%PDF") else ".json" if "json" in r.headers.get("Content-Type", "") else ".html"
        path = OUT / (label + suffix)
        path.write_bytes(r.content)
        rec.update(status=r.status_code, final_url=r.url, bytes=len(r.content),
                   file=str(path.relative_to(ROOT)), sha256=hashlib.sha256(r.content).hexdigest())
        if suffix == ".pdf":
            subprocess.run(["pdftotext", "-layout", str(path), str(OUT / (label + ".txt"))], check=True)
        elif suffix == ".html":
            parser = "xml" if "xml" in r.headers.get("Content-Type", "") else "html.parser"
            soup = BeautifulSoup(r.text, parser)
            for tag in soup(["script", "style", "nav", "header", "footer"]):
                tag.decompose()
            (OUT / (label + ".txt")).write_text(soup.get_text(" ", strip=True))
    except Exception as exc:
        rec["error"] = str(exc)
    with LOCK:
        with (OUT / "requests.jsonl").open("a") as f:
            f.write(json.dumps(rec) + "\n")
    return rec


def search(provider, label, query):
    if provider == "openalex":
        rec = fetch(label, "https://api.openalex.org/works", {"search": query, "per-page": 12})
        if rec.get("status") == 200:
            raw = json.loads((ROOT / rec["file"]).read_text())
            hits = [{"title": x["title"], "year": x["publication_year"], "doi": x.get("doi"),
                     "id": x["id"], "authors": [a["author"]["display_name"] for a in x["authorships"]],
                     "locations": x.get("locations"), "abstract_inverted_index": x.get("abstract_inverted_index")}
                    for x in raw.get("results", [])]
        else:
            hits = []
    elif provider == "arxiv":
        rec = fetch(label, "https://export.arxiv.org/api/query", {"search_query": query, "max_results": 15})
        hits = []
        if rec.get("status") == 200:
            ns = {"a": "http://www.w3.org/2005/Atom"}
            for e in ET.fromstring((ROOT / rec["file"]).read_text()).findall("a:entry", ns):
                hits.append({k: " ".join(e.find("a:" + v, ns).itertext()).strip() for k, v in [("title", "title"), ("url", "id"), ("abstract", "summary")]})
    elif provider == "semantic":
        rec = fetch(label, "https://api.semanticscholar.org/graph/v1/paper/search",
                    {"query": query, "limit": 10, "fields": "title,year,authors,url,openAccessPdf,externalIds"})
        hits = json.loads((ROOT / rec["file"]).read_text()).get("data", []) if rec.get("status") == 200 else []
    else:
        raise ValueError(provider)
    (OUT / (label + ".hits.json")).write_text(json.dumps(hits, indent=2))
    print(json.dumps({"label": label, "query": query, "status": rec.get("status"), "error": rec.get("error"),
                      "hits": [{k: h.get(k) for k in ("title", "year", "url", "doi")} for h in hits]}), flush=True)
    return rec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", help="JSON list of [provider,label,query]")
    ap.add_argument("--provider", choices=["openalex", "arxiv", "semantic"])
    ap.add_argument("--label")
    ap.add_argument("--query")
    ap.add_argument("--url")
    args = ap.parse_args()
    if args.batch:
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(lambda t: search(*t), json.loads(Path(args.batch).read_text())))
    elif args.url:
        print(json.dumps(fetch(args.label, args.url)), flush=True)
    else:
        search(args.provider, args.label, args.query)
