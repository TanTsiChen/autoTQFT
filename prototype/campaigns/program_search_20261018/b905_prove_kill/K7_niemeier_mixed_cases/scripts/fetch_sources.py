"""Optional source archive; not needed for the arithmetic reproduction."""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
import os
from pathlib import Path
import subprocess
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {"yu":"https://arxiv.org/pdf/1108.2398v2",
           "triply_even":"https://arxiv.org/pdf/1012.4134"}
HTML_SOURCES = {
    "bakalov_kac": ("https://arxiv.org/html/math/0402315", "Section 4: lattice twisted modules"),
    "vems": ("https://arxiv.org/html/1507.08142", "Theorems 4.2, 5.16, and 7.6"),
    "regularity": ("https://arxiv.org/html/1603.05645", "Finite solvable fixed-point regularity"),
    "mcrae_equivariant": ("https://arxiv.org/html/1910.13226", "Theorems 4.15 and 4.17: twisted sectors and equivariantization"),
}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    dest = ROOT/"results/sources"
    dest.mkdir(exist_ok=True)
    records = []
    for name,url in SOURCES.items():
        p = dest/(name+".pdf")
        if not p.exists():
            r = requests.get(url,timeout=45)
            r.raise_for_status()
            assert r.content.startswith(b"%PDF")
            p.write_bytes(r.content)
        subprocess.run(["pdftotext","-layout",str(p),str(p.with_suffix(".txt"))],check=True)
        records.append(dict(name=name,url=url,file=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    for name, (url, used) in HTML_SOURCES.items():
        p = dest/(name+".html")
        if not p.exists():
            r = requests.get(url, timeout=45)
            r.raise_for_status()
            p.write_bytes(r.content)
        plain = BeautifulSoup(p.read_text(), "html.parser").get_text(" ", strip=True)
        p.with_suffix(".txt").write_text(plain)
        records.append(dict(name=name, url=url, file=str(p.relative_to(ROOT)),
                            sha256=hashlib.sha256(p.read_bytes()).hexdigest(), proof_passages=used,
                            text_file=str(p.with_suffix(".txt").relative_to(ROOT)),
                            text_sha256=hashlib.sha256(p.with_suffix(".txt").read_bytes()).hexdigest()))
    (dest/"manifest.json").write_text(json.dumps(records,indent=2)+"\n")
    print("Archived",len(records),"classification and orbifold sources.")


if __name__ == "__main__":
    main()
