"""Archive primary sources without modifying the supplied input directory."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "sources"
SOURCES = {
    "bls": "https://arxiv.org/pdf/2203.15992v3",
    "chen": "https://arxiv.org/pdf/1307.1932",
    "adl": "https://arxiv.org/pdf/2303.02364",
    "li": "https://arxiv.org/pdf/q-alg/9504026",
    "yu": "https://arxiv.org/pdf/1108.2398v2",
    "triply_even": "https://arxiv.org/pdf/1012.4134",
    "shimakura_orbifold": "https://arxiv.org/pdf/1811.05119",
    "hohn_moller": "https://arxiv.org/pdf/2010.00849",
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    for name in sys.argv[1:] or SOURCES:
        url = SOURCES[name]
        target = OUT / f"{name}.pdf"
        if not target.exists():
            request = urllib.request.Request(url, headers={"User-Agent": "K6-VOA-research/1.0"})
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
                assert data.startswith(b"%PDF"), f"Non-PDF response for {url}"
                target.write_bytes(data)
                manifest[name] = {"url": url, "final_url": response.url, "status": response.status}
        data = target.read_bytes()
        manifest.setdefault(name, {"url": url}).update(
            bytes=len(data), sha256=hashlib.sha256(data).hexdigest()
        )
        try:
            import fitz
            with fitz.open(target) as doc:
                text = "\n".join(f"\n=== PDF PAGE {i + 1} ===\n" + page.get_text(sort=True)
                                 for i, page in enumerate(doc))
                (OUT / f"{name}.txt").write_text(text)
                manifest[name]["pages"] = len(doc)
        except ImportError:
            import subprocess
            subprocess.run(["pdftotext", "-layout", str(target), str(OUT / f"{name}.txt")], check=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
        print(name, manifest[name])


if __name__ == "__main__":
    main()
