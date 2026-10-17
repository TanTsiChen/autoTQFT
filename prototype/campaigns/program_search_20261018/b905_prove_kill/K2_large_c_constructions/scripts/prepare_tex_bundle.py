"""Fetch a report-sized subset of the official Tectonic bundle into this workspace.

This optional typesetting helper coalesces public byte ranges and downloads
them concurrently. It never changes TeX source files or personal configuration.
Pass --extra NAME for a missing bundle file on a later build.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import re
import tempfile
import threading

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
TAR = "https://data1.fullyjustified.net/tlextras-2022.0r0.tar"
TARGET = ROOT / "tools/tex-bundle"
PACKAGES = """geometry amsmath amssymb amsfonts amsthm amsopn amstext amsgen amsbsy booktabs longtable hyperref
fontenc atbegshi-ltx atveryend-ltx infwarerr kvoptions kvsetkeys ltxcmds etexcmds
pdftexcmds iftex ifvtex ifpdf ifxetex ifluatex keyval color graphics graphicx auxhook
bitset intcalc bigintcalc rerunfilecheck uniquecounter gettitlestring stringenc
letltxmacro kvdefinekeys nameref refcount hycolor xcolor url inputenc fixltx2e
everyshi atbegshi atveryend expl3 xparse xpatch xkeyval""".split()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra", action="append", default=[])
    args = ap.parse_args()
    TARGET.mkdir(exist_ok=True)
    index_file = TARGET / "bundle.index"
    if not index_file.exists():
        response = requests.get(TAR + ".index.gz", timeout=40)
        response.raise_for_status()
        index_file.write_bytes(gzip.decompress(response.content))
    index = {}
    for line in index_file.read_text().splitlines():
        name, offset, length = line.rsplit(" ", 2)
        index[name] = (int(offset), int(length))
    names = {"SHA256SUM", "article.cls", "size11.clo", "tectonic-format-latex.tex",
             "xelatex.ini", "latex.ltx", "texsys.cfg", "UnicodeData.txt", "CaseFolding.txt",
             "SpecialCasing.txt", "hyphen.tex", "hyphen.cfg", "language.dat", "language.def",
             "hxetex.def", "hpdftex.def", "xetex.def", "graphics.cfg", "color.cfg",
             "pdftex.map", "kanjix.map", "ckx.map", "texglyphlist.txt", "pdfglyphlist.txt",
             "glyphlist.txt", "tex-text.tec"}
    previous_file = ROOT / "results/latex_local_bundle.json"
    if previous_file.exists():
        names.update(x["name"] for x in json.loads(previous_file.read_text())["files"])
    # The supplied report's successful bundle manifest includes format files
    # that are not named like ordinary .sty packages (e.g. expl3-code.tex).
    supplied_manifest = ROOT / "inputs/A11/results/latex_local_bundle.json"
    if supplied_manifest.exists():
        names.update(x["name"] for x in json.loads(supplied_manifest.read_text())["files"])
    names.update(name + ".sty" for name in PACKAGES)
    log = ROOT / "results/latex_build.txt"
    if log.exists():
        names.update(re.findall(r"note: downloading ([^\s/]+)\s", log.read_text()))
    for name in index:
        if (name.endswith(".ltx") or name.startswith(("loadhyph-", "hyph-"))
                or (name.endswith(".fd") and name.startswith(("ot1", "t1", "tu", "oml", "oms", "omx", "ts1", "u")))
                or (name.endswith(".tfm") and name.startswith(("cm", "ec", "tc", "lm", "msam", "msbm", "line", "lcircle")))
                or (name.endswith(".pfb") and name.startswith(("cm", "lm", "sfrm", "sfbx", "sfti", "sftt", "sfss", "msam", "msbm")))
                or (name.endswith(".enc") and name.startswith("lm"))
                or (name.endswith(".otf") and name.startswith(("lmroman", "lmmono", "lmsans")))):
            names.add(name)
    names.update(args.extra)
    for name in args.extra:
        assert name in index, f"Not in official index: {name}"
    selected = sorted((index[name][0], index[name][1], name) for name in names
                      if name in index and not (TARGET / name).exists())
    # Avoid duplicate bytes for nearby resources, with at most 64 KiB gap.
    groups = []
    for offset, length, name in selected:
        end = offset + length
        if groups and offset - groups[-1][1] <= 65536 and end - groups[-1][0] <= 4 * 1024 ** 2:
            groups[-1][1] = max(groups[-1][1], end)
            groups[-1][2].append((offset, length, name))
        else:
            groups.append([offset, end, [(offset, length, name)]])
    print(json.dumps({"files": len(selected), "range_requests": len(groups),
                      "download_bytes": sum(end - start for start, end, _ in groups)}), flush=True)

    local = threading.local()

    def fetch(group):
        start, end, members = group
        if not hasattr(local, "session"):
            local.session = requests.Session()
            local.session.mount("https://", HTTPAdapter(max_retries=Retry(
                total=4, backoff_factor=0.3, status_forcelist=(429, 500, 502, 503, 504))))
        response = local.session.get(TAR, headers={"Range": f"bytes={start}-{end - 1}",
                                                   "Accept-Encoding": "identity"}, timeout=60)
        response.raise_for_status()
        assert response.status_code == 206 and len(response.content) == end - start
        records = []
        for offset, length, name in members:
            data = response.content[offset - start:offset - start + length]
            (TARGET / name).write_bytes(data)
            records.append({"name": name, "bytes": length, "sha256": hashlib.sha256(data).hexdigest()})
        return records

    with ThreadPoolExecutor(max_workers=6) as pool:
        downloaded = [record for records in pool.map(fetch, groups) for record in records]
    records = []
    for name in sorted(names):
        path = TARGET / name
        if name in index and path.exists():
            assert path.stat().st_size == index[name][1]
            records.append({"name": name, "bytes": path.stat().st_size,
                            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    previous_file.write_text(json.dumps({"origin": TAR, "directory": str(TARGET),
                                         "files": records},
                                        indent=2) + "\n")
    print("Prepared", TARGET, flush=True)


if __name__ == "__main__":
    main()
