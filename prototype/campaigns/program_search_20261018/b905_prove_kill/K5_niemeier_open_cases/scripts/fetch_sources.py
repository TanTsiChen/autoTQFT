"""Archive precisely the primary sources used in K5; writes stay in K5."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import subprocess
import requests

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "yu": "https://arxiv.org/pdf/1108.2398v2",
    "adl": "https://arxiv.org/pdf/2303.02364",
    "triply_even": "https://arxiv.org/pdf/1012.4134",
    "niemeier": "https://arxiv.org/pdf/1307.5793",
}


def fetch(item):
    name, url = item
    dest = ROOT / "results" / "sources" / (name + ".pdf")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        response = requests.get(url, timeout=45)
        response.raise_for_status()
        assert response.content.startswith(b"%PDF")
        dest.write_bytes(response.content)
    subprocess.run(["pdftotext", "-layout", str(dest), str(dest.with_suffix(".txt"))], check=True)
    return {"name": name, "url": url, "file": str(dest.relative_to(ROOT)),
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest()}


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch, SOURCES.items()))
    (ROOT / "results/sources/manifest.json").write_text(json.dumps(records, indent=2) + "\n")
    print(json.dumps(records, indent=2))
