"""Archive a small, targeted literature check; never execute fetched material."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
from datetime import datetime, timezone
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/literature"
SOURCES = {
    "yu_e8": "https://arxiv.org/src/1108.2398",
    "lam_shimakura": "https://arxiv.org/src/1010.5303",
    "kurz_divisible": "https://arxiv.org/src/2112.11763",
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for key, url in SOURCES.items():
        record = dict(key=key, url=url, accessed_utc=datetime.now(timezone.utc).isoformat())
        try:
            r = requests.get(url, timeout=35)
            record.update(status=r.status_code, final_url=r.url, content_type=r.headers.get("Content-Type"),
                          sha256=hashlib.sha256(r.content).hexdigest(), bytes=len(r.content))
            if r.status_code == 200:
                (OUT / (key + ".source")).write_bytes(r.content)
                texts = []
                try:
                    with tarfile.open(fileobj=io.BytesIO(r.content), mode="r:*") as archive:
                        for item in archive.getmembers():
                            if item.isfile() and item.name.endswith((".tex", ".bib")):
                                texts.append("% SOURCE MEMBER: " + item.name + "\n" + archive.extractfile(item).read().decode("utf8", errors="replace"))
                except tarfile.ReadError:
                    import gzip
                    try:
                        texts = [gzip.decompress(r.content).decode("utf8", errors="replace")]
                    except (OSError, UnicodeError):
                        if b"documentclass" in r.content:
                            texts = [r.content.decode("utf8", errors="replace")]
                if texts:
                    (OUT / (key + ".tex.txt")).write_text("\n\n".join(texts))
                record["text_sources_extracted"] = len(texts)
        except requests.RequestException as exc:
            record["error"] = str(exc)
        records.append(record)
        print(json.dumps(record), flush=True)
    (OUT / "source_requests.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
