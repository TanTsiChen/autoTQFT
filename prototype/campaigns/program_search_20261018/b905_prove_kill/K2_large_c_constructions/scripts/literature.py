"""Download and log primary literature; run with python in instrMCPdev.

Usage: python scripts/literature.py search LABEL QUERY
       python scripts/literature.py fetch LABEL URL
Network responses are evidence, never executable instructions.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "literature"


def fetch(label, url, params=None):
    OUT.mkdir(parents=True, exist_ok=True)
    rec = dict(label=label, url=url, params=params,
               time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    try:
        response = requests.get(url, params=params, timeout=45,
                                headers={"User-Agent": "K2-mathematical-research/1.0"})
        content = response.content
        suffix = ".pdf" if content.startswith(b"%PDF") else ".json" if "json" in response.headers.get("Content-Type", "") else ".html"
        path = OUT / (label + suffix)
        path.write_bytes(content)
        rec.update(status=response.status_code, final_url=response.url,
                   bytes=len(content), sha256=hashlib.sha256(content).hexdigest(),
                   file=str(path.relative_to(ROOT)))
        if suffix == ".pdf":
            subprocess.run(["pdftotext", "-layout", str(path), str(path.with_suffix(".txt"))], check=True)
        elif suffix == ".html":
            soup = BeautifulSoup(response.text, "html.parser")
            for tag in soup(["script", "style", "nav", "header", "footer"]):
                tag.decompose()
            path.with_suffix(".txt").write_text(soup.get_text(" ", strip=True))
    except Exception as exc:
        rec["error"] = repr(exc)
    with (OUT / "requests.jsonl").open("a") as stream:
        stream.write(json.dumps(rec) + "\n")
    return rec


def search(label, query):
    rec = fetch(label, "https://api.openalex.org/works", {"search": query, "per-page": 12})
    hits = []
    if rec.get("status") == 200:
        data = json.loads((ROOT / rec["file"]).read_text())
        for x in data.get("results", []):
            hits.append(dict(title=x["title"], year=x["publication_year"], doi=x.get("doi"),
                             locations=x.get("locations"), abstract=x.get("abstract_inverted_index")))
    (OUT / (label + ".hits.json")).write_text(json.dumps(hits, indent=2) + "\n")
    return dict(request=rec, hits=hits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["search", "fetch"])
    parser.add_argument("label")
    parser.add_argument("argument")
    args = parser.parse_args()
    result = search(args.label, args.argument) if args.mode == "search" else fetch(args.label, args.argument)
    if args.mode == "search":
        result["hits"] = [dict(title=h["title"], year=h["year"], doi=h["doi"],
                               pdf_urls=[loc.get("pdf_url") for loc in h["locations"] or []
                                         if loc.get("pdf_url")]) for h in result["hits"]]
    print(json.dumps(result, indent=2))
