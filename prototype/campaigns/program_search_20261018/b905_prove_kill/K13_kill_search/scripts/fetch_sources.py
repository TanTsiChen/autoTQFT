"""Archive the exact public code data used in the finite search."""
from pathlib import Path
import hashlib
import json
import requests

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "32-II.magma": "https://www.math.is.tohoku.ac.jp/~munemasa/research/codes/data/2/32-II.magma",
    "40-II8.magma": "https://www.math.is.tohoku.ac.jp/~munemasa/research/codes/data/2/40-II8.magma",
    "catalogue.html": "https://www.math.rwth-aachen.de/~Gabriele.Nebe/LATTICES/",
}


def main():
    dest = ROOT / "results" / "sources"
    dest.mkdir(parents=True, exist_ok=True)
    records = []
    for name, url in SOURCES.items():
        path = dest / name
        if not path.exists():
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            path.write_bytes(r.content)
        data = path.read_bytes()
        records.append({"file": name, "url": url, "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest()})
        print(name, len(data), flush=True)
    (dest / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
