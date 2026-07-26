"""Generate sources/manifest.json -- the hash-pinned external-corpus manifest (task #41's core
promise): WHICH exact snapshots of the external answer key every validation verdict refers to.
Until now the pins lived scattered in commit messages; this file is the single mechanical anchor.
The corpora themselves stay LOCAL (never redistributed); env vars point at them.

Usage: python3 gen_sources_manifest.py     (env: ANYONWIKI_DIR, GANNONHOEHN_DIR, KAC_BIN)

This command is the full validation-source pin, not a partial diagnostic.  It
refuses to overwrite the current manifest unless all three configured sources
are present and structurally nonempty.
"""
import hashlib
import json
import os
import re
import subprocess
import tempfile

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


def _resolve_anyonwiki(configured):
    for candidate in (
            configured,
            os.path.join(configured or "", "anyonwiki.github.io")):
        if os.path.isdir(os.path.join(candidate, "data", "FusionRings")):
            return candidate
    raise RuntimeError(
        "ANYONWIKI_DIR does not locate data/FusionRings")


def _git_head(root):
    proc = subprocess.run(
        ["git", "-C", root, "rev-parse", "HEAD"],
        capture_output=True, text=True, timeout=30, check=True)
    head = proc.stdout.strip()
    if not re.fullmatch(r"[0-9a-fA-F]{40,64}", head):
        raise RuntimeError("AnyonWiki git HEAD is not a commit hash")
    return head.lower()


def _build_manifest(aw, gh, kac, git_head_reader=_git_head):
    """Build a complete three-source pin without writing it."""
    aw = _resolve_anyonwiki(aw)
    if not gh or not os.path.isdir(gh):
        raise RuntimeError("GANNONHOEHN_DIR is not a directory")
    if not kac or not os.path.isfile(kac):
        raise RuntimeError("KAC_BIN is not a file")

    aw_data = os.path.join(aw, "data")
    aw_hash, aw_files = _tree_sha(
        aw_data, exts=(".csv", ".txt", ".json"))
    n_aw_rings = sum(
        name.startswith("FR_") and
        os.path.isdir(os.path.join(aw_data, "FusionRings", name))
        for name in os.listdir(os.path.join(aw_data, "FusionRings")))
    if not aw_files or not n_aw_rings:
        raise RuntimeError("AnyonWiki source tree is structurally empty")

    gh_hash, gh_files = _tree_sha(
        gh, exts=(".std", ".m", ".html"))
    if not gh_files:
        raise RuntimeError("Gannon-Hoehn source tree is structurally empty")

    return {
        "schema": "sources-manifest@v2",
        "role": (
            "Hash-pinned snapshots for external validation only. The product "
            "database carries no external data; local paths are intentionally "
            "not persisted."),
        "source_set_complete": True,
        "sources": {
            "anyonwiki": {
                "kind": "git clone plus content-tree pin",
                "url": "https://github.com/anyonwiki/anyonwiki.github.io",
                "git_head": git_head_reader(aw),
                "tree_sha256": aw_hash,
                "n_hashed_files": aw_files,
                "n_fusion_ring_directories": n_aw_rings,
                "env": "ANYONWIKI_DIR",
                "note": (
                    "The content hash, not git HEAD alone, binds the actual "
                    "source bytes used by the validation sweep."),
            },
            "gannon_hoehn": {
                "kind": "file snapshot",
                "url": "https://www.math.ksu.edu/~gerald/voas/mtc/",
                "tree_sha256": gh_hash,
                "n_files": gh_files,
                "env": "GANNONHOEHN_DIR",
                "note": (
                    "Gannon-Hoehn-Yamauchi source snapshot; km* records share "
                    "a generation mode with the Kac source."),
            },
            "kac": {
                "kind": "program binary",
                "binary_sha256": _sha(kac),
                "env": "KAC_BIN",
                "note": (
                    "Schellekens' Kac executable used to recompute the finite "
                    "reference sweep; the binary is not redistributed."),
            },
        },
    }


def main():
    m = _build_manifest(
        os.environ.get("ANYONWIKI_DIR"),
        os.environ.get("GANNONHOEHN_DIR"),
        os.environ.get("KAC_BIN"))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fd, tmp = tempfile.mkstemp(
        prefix=".sources_manifest.", suffix=".json",
        dir=os.path.dirname(OUT))
    try:
        with os.fdopen(fd, "w") as fh:
            json.dump(m, fh, indent=1, sort_keys=True)
        os.replace(tmp, OUT)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    print("wrote", os.path.relpath(OUT, os.path.dirname(_HERE)))
    for k, v in m["sources"].items():
        pin = v.get("git_head") or v.get("tree_sha256") or v.get("binary_sha256")
        print("  %-14s %s" % (k, (pin or "?")[:16]))


if __name__ == "__main__":
    main()
