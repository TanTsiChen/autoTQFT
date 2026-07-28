"""convention_sweep: the refutation-epistemics ESCALATION LADDER, step 2 (ROADMAP 2026-07-22).

A refutation graded only AS-PARSED is not a verdict.  This station sweeps CONVENTION VARIANTS
of the accused external data -- systematic re-readings under which their numbers might satisfy
the axioms after all (the self-suspicion prior: on any mismatch, OUR misreading is hypothesis
one).  Outcomes per accused cat:
  RETRACTED             some variant PASSES -> the violation was our convention error; the
                        refutation is withdrawn and the variant becomes the declared mapping;
  CONVENTION-ROBUST     every variant fails -> the refutation climbs to the second-highest
                        confidence grade (dossier records the full variant list).

Variant space for a mult-free F-table F^{abc}_d[e,f] (curated, convention-complete for the
readings seen in the wild): identity; e<->f swap; complex conjugation; value inversion
(F -> 1/F entrywise, the F vs F^-1 reading for the abelian-block case); abc reversal
(a,b,c)->(c,b,a) with e<->f; and their compositions.  Each variant emits a spec@v1; the exact
checker (Verify.verify_fusion_category) judges each -- the sweep itself is untrusted plumbing.

Usage: python3 convention_sweep.py <ring> <out_dir>       (env ANYONWIKI_DIR; then run the jl
       sweep driver on <out_dir> and feed the verdicts back with `report <out_dir>`)
"""
import json
import os
import sys

import db_anyonwiki as AW
import db_numeric_categories as DNC
import db_schema as DBS
import export_spec


def _variants():
    """(name, key_transform, value_transform) -- transforms on ('a','b','c','d','e','f') keys
    and on exact algnum dicts."""
    def conj(v):
        if "rat" in v:
            return v
        return {"coeffs": v["coeffs"], "re": v["re"], "im": -v["im"]}

    def inv(v):                                            # 1/x for a NONZERO algebraic number:
        if "rat" in v:                                     # rational p/q -> q/p; general: leave to
            p, q = v["rat"]                                # the checker via minpoly reversal
            return {"rat": [q, p]}
        c = list(reversed(v["coeffs"]))                    # minpoly of 1/x = reversed coeffs
        w = complex(v["re"], v["im"])
        w = 1 / w
        return {"coeffs": c, "re": w.real, "im": w.imag}

    ident = lambda k: k
    swap_ef = lambda k: (k[0], k[1], k[2], k[3], k[5], k[4])
    rev_abc = lambda k: (k[2], k[1], k[0], k[3], k[5], k[4])
    keep = lambda v: v
    out = [("as-declared", ident, keep),
           ("ef-swap", swap_ef, keep),
           ("conjugate", ident, conj),
           ("ef-swap+conjugate", swap_ef, conj),
           ("value-inverse", ident, inv),
           ("ef-swap+value-inverse", swap_ef, inv),
           ("abc-reversal", rev_abc, keep),
           ("abc-reversal+conjugate", rev_abc, conj)]
    return out


def emit(ring, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    root = AW.corpus_dir()
    ncdir = os.path.join(root, "data", "NumericCategories", ring)
    import glob as g
    manifest = []
    for cdir in sorted(g.glob(os.path.join(ncdir, "cat_*"))):
        cat = os.path.basename(cdir)
        base = export_spec.export(ring, os.path.join(out_dir, "%s__base.json" % cat), cat)
        spec = DBS.load_spec_document(
            os.path.join(out_dir, "%s__base.json" % cat))
        DBS.validate_spec(spec)
        for name, kt, vt in _variants():
            F = {}
            ok = True
            for k, v in spec["F"].items():
                kk = tuple(k.split("|"))
                try:
                    F["|".join(kt(kk))] = vt(v)
                except Exception:                          # noqa: BLE001 (zero inversion etc.)
                    ok = False
                    break
            if not ok:
                continue
            o = dict(spec)
            o["F"] = F
            o["R"] = {}
            o["cat"] = "%s@%s" % (cat, name)
            DBS.validate_spec(o)
            fn = "%s__%s.json" % (cat, name.replace("+", "_"))
            json.dump(o, open(os.path.join(out_dir, fn), "w"))
            manifest.append({"cat": cat, "variant": name, "file": fn})
    json.dump({"schema": "convention-sweep@v1", "ring": ring, "variants": manifest},
              open(os.path.join(out_dir, "sweep_manifest.json"), "w"), indent=1, sort_keys=True)
    print("sweep specs: %d (ring %s, %d cats x variants)" %
          (len(manifest), ring, len({m['cat'] for m in manifest})))


def report(out_dir):
    """After the jl driver writes verdicts.jsonl (file -> verdict), grade each cat."""
    man = json.load(open(os.path.join(out_dir, "sweep_manifest.json")))
    verd = {}
    for line in open(os.path.join(out_dir, "verdicts.jsonl")):
        if line.strip():
            r = json.loads(line)
            verd[r["file"]] = r["verdict"]
    cats = {}
    for m in man["variants"]:
        cats.setdefault(m["cat"], []).append((m["variant"], verd.get(m["file"], "MISSING")))
    out = {}
    for cat, vs in sorted(cats.items()):
        passing = [n for n, v in vs if v == "PROVED"]
        missing = [n for n, v in vs if v == "MISSING"]
        if missing:
            grade = "INCOMPLETE_SWEEP (%d missing)" % len(missing)
        elif passing:
            grade = "RETRACTED: variant(s) %s PASS -- our convention error, refutation withdrawn" % passing
        else:
            grade = "CONVENTION-ROBUST: all %d variants violate" % len(vs)
        out[cat] = {"grade": grade, "variants": dict(vs)}
        print("%-14s %s" % (cat, grade))
    doc = {"schema": "convention-sweep-report@v1", "ring": man["ring"], "cats": out}
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures",
                     "convention_sweep_%s.json" % man["ring"])
    json.dump(doc, open(p, "w"), indent=1, sort_keys=True)
    print("wrote", p)


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report(sys.argv[2])
    else:
        emit(sys.argv[1], sys.argv[2])
