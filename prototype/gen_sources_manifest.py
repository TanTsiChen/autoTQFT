"""Generate sources/manifest.json -- the hash-pinned external-corpus manifest (task #41's core
promise): WHICH exact snapshots of the external answer key every validation verdict refers to.
Until now the pins lived scattered in commit messages; this file is the single mechanical anchor.
The corpora themselves stay LOCAL (never redistributed); env vars point at them.

Usage: python3 gen_sources_manifest.py     (env: ANYONWIKI_DIR, GANNONHOEHN_DIR, KAC_BIN optional)
"""
import hashlib
import json
import os
import subprocess

_HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(_HERE), "sources", "manifest.json")


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _tree_sha(root, exts=None):
    """Deterministic aggregate: sha256 over sorted (relpath, file-sha) lines."""
    lines = []
    for dp, _, fns in os.walk(root):
        for fn in sorted(fns):
            if exts and not any(fn.endswith(e) for e in exts):
                continue
            p = os.path.join(dp, fn)
            lines.append("%s %s" % (os.path.relpath(p, root), _sha(p)))
    lines.sort()
    return hashlib.sha256("\n".join(lines).encode()).hexdigest(), len(lines)


def main():
    m = {"schema": "sources-manifest@v1",
         "role": "hash-pinned snapshot anchors for the external answer key (validation ANNEX "
                 "only; the product DB carries no external data). Corpora stay local -- "
                 "never redistributed; env vars locate them.",
         "sources": {}}
    aw = os.environ.get("ANYONWIKI_DIR")
    if aw and os.path.isdir(aw):
        try:
            head = subprocess.run(["git", "-C", aw, "rev-parse", "HEAD"],
                                  capture_output=True, text=True).stdout.strip()
        except Exception:                                  # noqa: BLE001
            head = None
        m["sources"]["anyonwiki"] = {
            "kind": "git clone", "url": "https://github.com/anyonwiki/anyonwiki.github.io",
            "git_head": head, "env": "ANYONWIKI_DIR",
            "note": "fusion rings + NumericCategories numerics; 353 rings ranks 1-9"}
    gh = os.environ.get("GANNONHOEHN_DIR")
    if gh and os.path.isdir(gh):
        agg, n = _tree_sha(gh, exts=(".std", ".m", ".html"))
        m["sources"]["gannon_hoehn"] = {
            "kind": "file snapshot", "url": "https://www.math.ksu.edu/~gerald/voas/mtc/",
            "tree_sha256": agg, "n_files": n, "env": "GANNONHOEHN_DIR",
            "note": "the online VOA/MTC database (Gannon-Hoehn-Yamauchi), Version 0.5; "
                    "km* records are Kac-generated (common-mode with the Kac source)"}
    kac = os.environ.get("KAC_BIN")
    if kac and os.path.exists(kac):
        m["sources"]["kac"] = {
            "kind": "program binary", "binary_sha256": _sha(kac), "env": "KAC_BIN",
            "note": "Schellekens' Kac; we RECOMPUTE entries locally (a program, not a table) -- "
                    "fixtures/kac_reference.json is our generated reference"}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(m, open(OUT, "w"), indent=1, sort_keys=True)
    print("wrote", os.path.relpath(OUT, os.path.dirname(_HERE)))
    for k, v in m["sources"].items():
        pin = v.get("git_head") or v.get("tree_sha256") or v.get("binary_sha256")
        print("  %-14s %s" % (k, (pin or "?")[:16]))


if __name__ == "__main__":
    main()
