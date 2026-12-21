#!/usr/bin/env python
"""Polite, cached literature lookup for novelty checks (stdlib only).

Usage (from a thread directory):
  python ../tools/lit.py arxiv   'all:"string-net" AND all:"two-body"'   [--max 50]
  python ../tools/lit.py openalex 'two-body Hamiltonian Fibonacci string-net' [--max 50]
  python ../tools/lit.py s2      'frustration-free two-body topological order' [--max 50]
  python ../tools/lit.py inspire 'refersto:arxiv:1107.2697'                [--max 100]
  python ../tools/lit.py crossref 'two-body Hamiltonian string-net'        # journals (no arXiv-only)
  python ../tools/lit.py cites   1107.2697      # forward citations: union of Semantic Scholar and INSPIRE
  python ../tools/lit.py refs    1107.2697      # backward references (Semantic Scholar)
  python ../tools/lit.py abs     1107.2697      # title + abstract (arXiv)

Output: one line per record, "id | year | title", plus abstract with --abstracts.
Every response is cached under ./litcache/ (keyed by URL), so repeated queries cost nothing.
Rate limits: >= 3.5 s between arXiv calls, >= 1.2 s for others; on HTTP 429/5xx it backs off
(10, 30, 90 s) and then reports FAILED. A failed or empty query is NOT evidence of absence.
No personal data is sent; the User-Agent is generic.
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = "autotqft-litcheck/0.1 (research novelty check)"
CACHE = os.path.join(os.getcwd(), "litcache")
GAP = {"export.arxiv.org": 3.5}
_last = {}


def fetch(url, accept="application/json"):
    os.makedirs(CACHE, exist_ok=True)
    key = os.path.join(CACHE, hashlib.sha256(url.encode()).hexdigest()[:24])
    if os.path.exists(key):
        with open(key, "rb") as f:
            return f.read()
    host = urllib.parse.urlparse(url).netloc
    for wait in (0, 10, 30, 90):
        if wait:
            print(f"# backoff {wait}s on {host}", file=sys.stderr)
            time.sleep(wait)
        gap = GAP.get(host, 1.2) - (time.time() - _last.get(host, 0))
        if gap > 0:
            time.sleep(gap)
        _last[host] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(key, "wb") as f:
                f.write(data)
            with open(os.path.join(CACHE, "index.tsv"), "a") as f:
                f.write(f"{time.strftime('%F %T')}\t{os.path.basename(key)}\t{url}\n")
            return data
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                continue
            print(f"# FAILED HTTP {e.code}: {url}", file=sys.stderr)
            return None
        except Exception as e:  # timeouts, DNS
            print(f"# error {type(e).__name__}: {e}", file=sys.stderr)
            continue
    print(f"# FAILED after retries: {url}", file=sys.stderr)
    return None


def out(rows, abstracts):
    for r in rows:
        print(f"{r.get('id','?')} | {r.get('year','?')} | {(r.get('title') or '').strip()}")
        if abstracts and r.get("abstract"):
            print("    " + " ".join(r["abstract"].split())[:1500])
    print(f"# {len(rows)} records", file=sys.stderr)


def arxiv(q, n):
    url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": 0, "max_results": n, "sortBy": "relevance"})
    data = fetch(url, "application/atom+xml")
    if data is None:
        return None
    ns = {"a": "http://www.w3.org/2005/Atom"}
    rows = []
    for e in ET.fromstring(data).findall("a:entry", ns):
        rows.append({"id": "arXiv:" + e.find("a:id", ns).text.rsplit("/abs/", 1)[-1],
                     "year": e.find("a:published", ns).text[:4],
                     "title": e.find("a:title", ns).text,
                     "abstract": e.find("a:summary", ns).text})
    return rows


def _oa_rows(js):
    rows = []
    for w in js.get("results", []):
        ab = w.get("abstract_inverted_index")
        abstract = None
        if ab:
            pos = sorted((p, word) for word, ps in ab.items() for p in ps)
            abstract = " ".join(word for _, word in pos)
        ids = w.get("ids", {})
        rows.append({"id": ids.get("doi") or w.get("id"), "year": w.get("publication_year"),
                     "title": w.get("title"), "abstract": abstract})
    return rows


def openalex(q, n):
    data = fetch("https://api.openalex.org/works?" + urllib.parse.urlencode({"search": q, "per-page": min(n, 200)}))
    return None if data is None else _oa_rows(json.loads(data))


def _s2_rows(items, key=None):
    rows = []
    for it in items:
        p = it.get(key) if key else it
        if not p:
            continue
        ext = p.get("externalIds") or {}
        pid = ("arXiv:" + ext["ArXiv"]) if ext.get("ArXiv") else (ext.get("DOI") or p.get("paperId"))
        rows.append({"id": pid, "year": p.get("year"), "title": p.get("title"), "abstract": p.get("abstract")})
    return rows


def s2(q, n):
    data = fetch("https://api.semanticscholar.org/graph/v1/paper/search?" + urllib.parse.urlencode(
        {"query": q, "limit": min(n, 100), "fields": "title,year,externalIds,abstract"}))
    return None if data is None else _s2_rows(json.loads(data).get("data", []))


def inspire(q, n):
    data = fetch("https://inspirehep.net/api/literature?" + urllib.parse.urlencode(
        {"q": q, "size": min(n, 250), "fields": "titles,arxiv_eprints,abstracts,publication_info,earliest_date"}))
    if data is None:
        return None
    rows = []
    for h in json.loads(data).get("hits", {}).get("hits", []):
        m = h["metadata"]
        ax = m.get("arxiv_eprints", [{}])[0].get("value")
        rows.append({"id": ("arXiv:" + ax) if ax else f"inspire:{h['id']}",
                     "year": (m.get("earliest_date") or "?")[:4],
                     "title": m.get("titles", [{}])[0].get("title"),
                     "abstract": (m.get("abstracts") or [{}])[0].get("value")})
    return rows


def inspire_recid(axid):
    data = fetch(f"https://inspirehep.net/api/arxiv/{axid}?fields=control_number")
    if data is None:
        return None
    return json.loads(data).get("metadata", {}).get("control_number")


def cites(axid, n):
    """Union of Semantic Scholar and INSPIRE forward citations (coverage differs)."""
    rows, seen, ok = [], set(), False
    data = fetch(f"https://api.semanticscholar.org/graph/v1/paper/arXiv:{axid}/citations?" + urllib.parse.urlencode(
        {"limit": min(n, 1000), "fields": "title,year,externalIds,abstract"}))
    if data is not None:
        ok = True
        s2rows = _s2_rows(json.loads(data).get("data", []), "citingPaper")
        print(f"# Semantic Scholar: {len(s2rows)} citing records", file=sys.stderr)
        for r in s2rows:
            seen.add(str(r["id"]).lower()); rows.append(r)
    recid = inspire_recid(axid)
    if recid:
        irows = inspire(f"refersto:recid:{recid}", max(n, 250))
        if irows is not None:
            ok = True
            new = [r for r in irows if str(r["id"]).lower() not in seen]
            print(f"# INSPIRE recid {recid}: {len(irows)} citing records, {len(new)} not in S2", file=sys.stderr)
            rows += new
    else:
        print("# INSPIRE: arXiv id not indexed (non-HEP) or lookup failed", file=sys.stderr)
    return rows if ok else None


def crossref(q, n):
    data = fetch("https://api.crossref.org/works?" + urllib.parse.urlencode(
        {"query": q, "rows": min(n, 100), "select": "DOI,title,issued,abstract"}))
    if data is None:
        return None
    rows = []
    for it in json.loads(data).get("message", {}).get("items", []):
        rows.append({"id": "doi:" + it.get("DOI", "?"), "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
                     "title": (it.get("title") or [""])[0], "abstract": it.get("abstract")})
    return rows


def refs(axid, n):
    data = fetch(f"https://api.semanticscholar.org/graph/v1/paper/arXiv:{axid}/references?" + urllib.parse.urlencode(
        {"limit": min(n, 1000), "fields": "title,year,externalIds,abstract"}))
    return None if data is None else _s2_rows(json.loads(data).get("data", []), "citedPaper")


def abstract(axid, n):
    return _arxiv_id(axid)


def _arxiv_id(axid):
    url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": axid})
    data = fetch(url, "application/atom+xml")
    if data is None:
        return None
    ns = {"a": "http://www.w3.org/2005/Atom"}
    return [{"id": "arXiv:" + e.find("a:id", ns).text.rsplit("/abs/", 1)[-1], "year": e.find("a:published", ns).text[:4],
             "title": e.find("a:title", ns).text, "abstract": e.find("a:summary", ns).text}
            for e in ET.fromstring(data).findall("a:entry", ns)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["arxiv", "openalex", "s2", "inspire", "crossref", "cites", "refs", "abs"])
    ap.add_argument("query")
    ap.add_argument("--max", type=int, default=50)
    ap.add_argument("--abstracts", action="store_true")
    a = ap.parse_args()
    fn = {"arxiv": arxiv, "openalex": openalex, "s2": s2, "inspire": inspire, "crossref": crossref, "cites": cites,
          "refs": refs, "abs": abstract}[a.cmd]
    rows = fn(a.query, a.max)
    if rows is None:
        print("# QUERY FAILED - no evidentiary weight", file=sys.stderr)
        sys.exit(2)
    out(rows, a.abstracts or a.cmd == "abs")


if __name__ == "__main__":
    main()
