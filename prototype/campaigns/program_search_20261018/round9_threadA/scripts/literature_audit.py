"""Logged pre-test arXiv/Scholar searches and primary-paper downloads.

Search retrieval is not a novelty certificate. Inspect the saved material.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
import requests
from bs4 import BeautifulSoup

OUT = Path("results/literature")
QUERIES = {
    "A901": ('all:"fusion categories" AND (all:"norm" OR all:"square-free")', '"fusion categories" "square-free norm"'),
    "A902": ('all:"exponent" AND (all:"Morita" OR all:"group-theoretical")', 'fusion category exponent cyclic subcategories Morita'),
    "A903": ('all:"fusion categories" AND (all:"cyclotomic" OR all:"defining field")', '"integral" "modular categories" "cyclotomic" field definition'),
    "A904": ('all:"braid" AND (all:"finite" AND all:"dimension")', '"Rowell" "Tuba" "finite" "B_3"'),
    "A905": ('all:"braid" AND all:"Galois"', '"Fibonacci" "braid" "algebraic integers"'),
    "A906": ('all:"braid" AND all:"monomial"', '"Ising" "monomial" "braid"'),
    "A907": ('all:"Haagerup-Izumi"', '"Haagerup" "stretched"'),
    "A908": ('all:"quadratic" AND all:"fusion categories"', '"fusion categories" "same" "dimension" "generalized near-group"'),
    "A909": ('all:"multiplicity-free" AND all:"fusion"', '"multiplicity-free" "integral" "weakly group"'),
    "A910": ('all:"near-group" AND (all:"Izumi" OR all:"Gannon")', '"near-group" "2n" "conjecture"'),
    "A911": ('all:"Davydov" AND all:"modular invariants"', '"etale" "algebra" "Frobenius" "fusion"'),
    "A912": ('ti:"Weakly group-theoretical and solvable fusion categories"', '"fusion categories" "Morita" "simple group" "weakly"'),
}
PAPERS = {
    "schopieray_norm": "2005.13760",
    "ng_schauenburg_exponent": "math/0601012",
    "czenky_plavnik_schopieray": "2404.06643",
    "eno_wgt": "0809.3031",
    "evans_gannon_neargroup": "1208.1500",
    "izumi_neargroup": "1512.04288",
    "gannon_schopieray_yadav": "2609.25185",
}

def fetch(job):
    name, url, kind = job
    rec = {"id": name, "url": url, "kind": kind, "utc": datetime.now(timezone.utc).isoformat()}
    try:
        r = requests.get(url, timeout=(8, 25), headers={"User-Agent": "Mozilla/5.0 (literature research)", "Accept-Language": "en-US,en;q=0.9"})
        ext = ".pdf" if r.content.startswith(b"%PDF") else ".raw"
        path = OUT / (name + ext)
        path.write_bytes(r.content)
        rec.update(status=r.status_code, bytes=len(r.content), final_url=r.url,
                   file=str(path), sha256=hashlib.sha256(r.content).hexdigest())
        if ext == ".pdf":
            p = OUT / (name + ".txt")
            run = subprocess.run(["pdftotext", "-layout", str(path), str(p)], capture_output=True, text=True)
            rec["pdftotext_returncode"] = run.returncode
        else:
            soup = BeautifulSoup(r.text, "xml" if kind == "arxiv_query" else "html.parser")
            t = soup.get_text(" ", strip=True)
            (OUT / (name + ".txt")).write_text(t)
            if kind == "arxiv_query":
                ns = {"a": "http://www.w3.org/2005/Atom"}
                try:
                    root = ET.fromstring(r.content)
                    rec["hits"] = [{"id": e.findtext("a:id", namespaces=ns),
                                    "title": e.findtext("a:title", namespaces=ns),
                                    "abstract": e.findtext("a:summary", namespaces=ns)}
                                   for e in root.findall("a:entry", ns)]
                except ET.ParseError:
                    rec["parse_error"] = "Not Atom XML"
            elif kind == "scholar":
                blocks = soup.select(".gs_r.gs_or.gs_scl")
                rec["hits"] = [{"text": b.get_text(" ", strip=True),
                                "links": [a.get("href") for a in b.select("h3 a")]} for b in blocks]
                rec["result_blocks"] = len(blocks)
                rec["challenge"] = "captcha" in t.lower() or "unusual traffic" in t.lower()
            else:
                rec["preview"] = t[:800]
    except (requests.RequestException, OSError) as e:
        rec["error"] = str(e)
    return rec

def run(jobs, log):
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for record in pool.map(fetch, jobs):
            records.append(record)
            (OUT / log).write_text(json.dumps(records, indent=2, ensure_ascii=False))
            hits = record.get("hits", [])
            print(record["id"], record.get("status", "ERROR"),
                  [(h.get("title") or h.get("text", ""))[:160] for h in hits[:6]], flush=True)
    return records

if __name__ == "__main__":
    jobs = []
    for card, (aq, sq) in QUERIES.items():
        jobs.append((card + "_arxiv", "https://export.arxiv.org/api/query?" + urlencode({"search_query": aq, "max_results": 12, "sortBy": "relevance"}), "arxiv_query"))
        jobs.append((card + "_scholar", "https://scholar.google.com/scholar?" + urlencode({"q": sq, "hl": "en", "num": 10}), "scholar"))
    for name, aid in PAPERS.items():
        jobs.append((name, "https://arxiv.org/pdf/" + aid, "paper"))
    run(jobs, "stage2_search_log.json")
