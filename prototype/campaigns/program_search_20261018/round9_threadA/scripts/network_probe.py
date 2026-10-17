"""Retrieve search endpoints and log both successes and failures, without exact tests."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import json
import requests
from bs4 import BeautifulSoup

OUT = Path("results/literature")
OUT.mkdir(parents=True, exist_ok=True)
Q = "fusion category norm global dimension squarefree"
URLS = {
    "arxiv_listing": "https://arxiv.org/list/math.QA/recent",
    "arxiv_search": "https://arxiv.org/search/?query=fusion+category+norm+global+dimension&searchtype=all",
    "arxiv_api": "https://export.arxiv.org/api/query?search_query=all:fusion+AND+all:norm&max_results=10",
    "scholar": "https://scholar.google.com/scholar?q=" + requests.utils.quote(Q),
    "google": "https://www.google.com/search?q=" + requests.utils.quote(Q),
    "bing": "https://www.bing.com/search?q=" + requests.utils.quote(Q),
    "openalex": "https://api.openalex.org/works?search=" + requests.utils.quote(Q) + "&per-page=5",
    "crossref": "https://api.crossref.org/works?query=" + requests.utils.quote(Q) + "&rows=5",
    "semantic": "https://api.semanticscholar.org/graph/v1/paper/search?query=" + requests.utils.quote(Q) + "&limit=5",
    "arxiv_known": "https://arxiv.org/abs/0809.3031",
}

def get(item):
    name, url = item
    record = {"name": name, "url": url, "utc": datetime.now(timezone.utc).isoformat()}
    try:
        r = requests.get(url, timeout=(6, 12), headers={"User-Agent": "Mozilla/5.0 (research literature audit)"})
        record.update(status=r.status_code, final_url=r.url, bytes=len(r.content))
        (OUT / ("probe_" + name + ".raw")).write_bytes(r.content)
        t = BeautifulSoup(r.text, "html.parser").get_text(" ", strip=True)
        (OUT / ("probe_" + name + ".txt")).write_text(t)
        record["preview"] = t[:1600]
    except requests.RequestException as e:
        record["error"] = str(e)
    return record

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as pool:
        records = list(pool.map(get, URLS.items()))
    (OUT / "network_probe.json").write_text(json.dumps(records, indent=2))
    print(json.dumps(records, indent=2))
