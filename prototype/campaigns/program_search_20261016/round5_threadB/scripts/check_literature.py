"""Optional access check; no failed retrieval is counted as a literature review."""
from pathlib import Path
import json
import os
import requests

assert os.environ.get("CONDA_DEFAULT_ENV") == "<local-python-env>"
sources = [
    ("DMNO", "https://arxiv.org/abs/1009.2117"),
    ("Davydov-Simmons", "https://arxiv.org/abs/1603.04650"),
    ("FS-exponent search", "https://www.google.com/search?q=%22Frobenius-Schur+exponent%22+%22dimension%22+bound"),
]
rows = []
for title, url in sources:
    try:
        response = requests.get(url, timeout=12)
        rows.append({"source": title, "url": url, "status": response.status_code,
                     "read_full_text": False, "response_bytes": len(response.content)})
    except requests.RequestException as error:
        rows.append({"source": title, "url": url, "error": str(error), "read_full_text": False})
# The separate browser attempt was observed during the research turn, not rerun here.
rows.append({"source": "Chrome browser attempt", "url": "https://arxiv.org/abs/1009.2117",
             "error": "unsupported Codex auth method: apikey", "read_full_text": False,
             "provenance": "manual browser tool attempt during this round"})
path = Path(__file__).resolve().parents[1] / "results" / "literature_access.json"
path.write_text(json.dumps(rows, indent=2) + "\n")
print([(r["source"], r.get("status", "unavailable")) for r in rows])
