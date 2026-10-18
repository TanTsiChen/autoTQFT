"""Archive the primary sources actually used; optional for arithmetic reproduction."""
from pathlib import Path
import hashlib
import json
import subprocess
import requests

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "BK_math0402315": "https://arxiv.org/pdf/math/0402315",
    "vEMS_1507.08142": "https://arxiv.org/pdf/1507.08142",
    "Moller_1803.03702": "https://arxiv.org/pdf/1803.03702",
}


def main():
    (ROOT / "sources").mkdir(exist_ok=True)
    manifest = []
    for name, url in SOURCES.items():
        path = ROOT / "sources" / (name + ".pdf")
        if not path.exists():
            response = requests.get(url, timeout=45)
            response.raise_for_status()
            assert response.content.startswith(b"%PDF"), url
            path.write_bytes(response.content)
        subprocess.run(["pdftotext", "-layout", str(path), str(path.with_suffix(".txt"))], check=True)
        manifest.append({"file": str(path.relative_to(ROOT)), "url": url,
                         "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    (ROOT / "results" / "sources.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
