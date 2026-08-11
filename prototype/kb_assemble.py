"""Compatibility-only legacy snapshot assembler for ``kb-entry@v1``.

Joins the existing evidence artifacts into ONE complete record per object (the answer to "do we have
a database or just evidence records"):

    legacy spec@v1 payloads (exact N/F/R) x the closed-loop report
    x  the GH third-oracle cross-check (matches + Kac-independence)   ->   kb/objects/<id>.json + index

Every record is complete and self-contained (the full exact payload lives IN the record; provenance
TAGS its origin, never limits coverage). Deterministic: sorted keys, content-derived hashes, no
timestamps -- re-assembly of unchanged inputs is a zero-diff. Debug-phase snapshots carry
phase="debug" and are re-graded at the ledger genesis (full answer key + rule freeze).

The historical implementation below joined producer specs to a separately
named report, but it did not bind each report verdict to the exact spec bytes
or independently replay the category equations.  In particular,
``assemble_solved`` used to turn schema validity into ``pentagon_PROVED``.
Both public entry points therefore fail closed before creating an output
directory.  The code remains readable for migration archaeology; current
proposal capture uses the source-universe adapters, and category records need
the released receipt/current-view/guarded-writer path.

Usage: python3 kb_assemble.py <specs_dir> <kb_out_dir>  # refuses by design
  env: CORPUS_SHA (AnyonWiki git SHA pin), REPORT (default fixtures/db_roundtrip_julia_report.json),
       GANNONHOEHN_DIR (optional -> GH match grades)
"""
import glob
import hashlib
import json
import os
import sys

import jsonschema

import classification_semantics as CS
import db_schema as DBS

_HERE = os.path.dirname(os.path.abspath(__file__))
KB_SCHEMA = json.load(open(os.path.join(_HERE, "schemas", "kb_entry.schema.json")))


class LegacyAssemblerCompatibilityOnly(ValueError):
    """The v1 assembler has no authority to mint a scientific KB record."""


def _refuse_legacy_assembly():
    raise LegacyAssemblerCompatibilityOnly(
        "kb_assemble@v1 is compatibility-only: schema checks and an unbound "
        "producer report cannot mint category validity; use proposal/source "
        "capture followed by exact receipt admission and the guarded writer")


def assemble(specs_dir, out_dir, corpus_sha, report_path=None):
    _refuse_legacy_assembly()
    report_path = report_path or os.path.join(_HERE, "fixtures", "db_roundtrip_julia_report.json")
    report = json.load(open(report_path))["results"]

    ghmap = {}
    if os.environ.get("GANNONHOEHN_DIR"):
        import db_gannonhoehn as GH
        recs, _ = GH.load_all(GH.corpus_dir())
        for row in GH.crosscheck(recs, report_path):
            ghmap[row["ours"]] = row

    os.makedirs(os.path.join(out_dir, "objects"), exist_ok=True)
    index = []
    for path in sorted(glob.glob(os.path.join(specs_dir, "*__cat*.json"))):
        fname = os.path.basename(path)
        raw = open(path, "rb").read()
        spec = DBS.loads_spec_document(raw.decode("utf-8"))
        DBS.validate_spec(spec)
        ring, cat = spec["ring"], spec["cat"]
        okey = "%s/%s" % (ring, cat)
        res = report.get(fname, {})
        asserted_type = res.get("classifier", "UNCLASSIFIED")
        current_type = CS.effective_type(asserted_type, res)
        entry = {
            "schema": "kb-entry@v1",
            "id": "AW:" + okey,
            "phase": "debug",
            "object": {"rank": len(spec["labels"]), "labels": spec["labels"], "unit": spec["unit"],
                       "N": spec["N"], "F": spec["F"], "R": spec["R"]},
            "classification": {"type": current_type},
            "grades": {},
            "provenance": {
                "f_r_origin": "recognized",
                "source": {"corpus": "AnyonWiki", "git_sha": corpus_sha,
                           "spec_sha256": hashlib.sha256(raw).hexdigest()},
                "engine": {"stack": "Julia Verify.jl classifier (exact over Nemo QQBar)",
                           "pin": "prototype/jl Project+Manifest"},
            },
        }
        if current_type != asserted_type:
            entry["classification"]["detail"] = (
                "historical asserted type %s requires current-profile re-verification"
                % asserted_type)
        elif res.get("detail"):
            entry["classification"]["detail"] = res["detail"]
        if res.get("grade"):
            entry["grades"]["closed_loop"] = res["grade"]
        rt = res.get("roundtrip") or {}
        derived = {}
        if "our_twist_fp" in rt:
            derived["twist_h"] = [float(x) for x in rt["our_twist_fp"]]
        if rt.get("our_twist_fp_exact"):
            derived["twist_h_exact"] = list(rt["our_twist_fp_exact"])
        derived.update(CS.explicit_profile_evidence(res))
        if derived:
            entry["derived"] = derived
        g = ghmap.get(okey)
        if g and g["gh_matches"]:
            entry["grades"]["gh_matches"] = g["gh_matches"]
            entry["grades"]["gh_kac_independent"] = not all(g["gh_kac_common_mode"])
        jsonschema.validate(entry, KB_SCHEMA)
        fn = "%s__%s.json" % (ring, cat)
        with open(os.path.join(out_dir, "objects", fn), "w") as fh:
            json.dump(entry, fh, indent=1, sort_keys=True)
        index.append({"id": entry["id"], "rank": entry["object"]["rank"],
                      "type": entry["classification"]["type"],
                      "grade": entry["grades"].get("closed_loop", ""), "file": "objects/" + fn})

    return index


def assemble_solved(solved_dir, out_dir, note, corpus_sha):
    """SOLVER-produced candidates -> SOLVED:<ring>/<k> entries (f_r_origin=solver, pre-gauge-dedup).
    The F-data here exists in NO external DB -- the first fully-ours records (storage ruling)."""
    _refuse_legacy_assembly()
    os.makedirs(os.path.join(out_dir, "objects"), exist_ok=True)
    index = []
    for path in sorted(glob.glob(os.path.join(solved_dir, "solved_*.json"))):
        stem = os.path.basename(path)[len("solved_"):-len(".json")]
        ring, k = stem.rsplit("_", 1)
        raw = open(path, "rb").read()
        spec = DBS.loads_spec_document(raw.decode("utf-8"))
        DBS.validate_scalar_spec(spec)
        entry = {
            "schema": "kb-entry@v1",
            "id": "SOLVED:%s/%s" % (ring, k),
            "phase": "debug",
            "object": {"rank": len(spec["labels"]), "labels": spec["labels"], "unit": spec["unit"],
                       "N": spec["N"], "F": spec["F"], "R": spec.get("R", {})},
            "classification": {"type": "pentagon_PROVED", "detail": note},
            "grades": {"notes": ["pre-gauge-dedup slice candidate (class dedup pending the R3c port)"]},
            "provenance": {
                "f_r_origin": "solver",
                "source": {"corpus": "AnyonWiki", "git_sha": corpus_sha,
                           "spec_sha256": hashlib.sha256(raw).hexdigest()},
                "engine": {"stack": "Solve.jl (Singular stdfglm + Nemo QQBar) -> certified by "
                                    "Verify.verify_fusion_category",
                           "pin": "prototype/jl Project+Manifest"},
            },
        }
        jsonschema.validate(entry, KB_SCHEMA)
        fn = "SOLVED__%s__%s.json" % (ring, k)
        with open(os.path.join(out_dir, "objects", fn), "w") as fh:
            json.dump(entry, fh, indent=1, sort_keys=True)
        index.append({"id": entry["id"], "rank": entry["object"]["rank"],
                      "type": "pentagon_PROVED", "grade": "", "file": "objects/" + fn})
    return index


def write_index(out_dir, index):
    with open(os.path.join(out_dir, "index.json"), "w") as fh:
        json.dump({"schema": "kb-index@v1", "phase": "debug", "n": len(index), "entries": index},
                  fh, indent=1, sort_keys=True)
    print("KB assembled: %d entries -> %s" % (len(index), out_dir))
    from collections import Counter
    for k, v in sorted(Counter(e["type"] for e in index).items(), key=lambda kv: -kv[1]):
        print("  %-22s %d" % (k, v))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__.strip().splitlines()[-4].strip()); raise SystemExit(2)
    sha = os.environ.get("CORPUS_SHA", "unpinned")
    idx = assemble(sys.argv[1], sys.argv[2], sha)
    if os.environ.get("SOLVED_DIR"):
        idx += assemble_solved(os.environ["SOLVED_DIR"], sys.argv[2],
                               os.environ.get("SOLVED_NOTE", "solver-produced candidate"), sha)
    write_index(sys.argv[2], sorted(idx, key=lambda e: e["id"]))
