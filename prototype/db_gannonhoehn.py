"""Gannon--Hoehn source parser and historical internal consistency helpers.

The current source-universe reader and Kac comparisons consume the same literal
record parser. A local GANNONHOEHN_DIR mirror is never redistributed. Raw fields,
rational weights, parse failures and Kac common-mode provenance stay explicit;
the old rounded signature is not exact source identity or category equivalence.

The fixed fingerprint cross/grade report producer and its CLI are retired.
Original reports and producing sources remain historical evidence. Current
source occurrence accounting and scoped exact mathematical comparisons have
their own consumers; no replacement campaign or writer is provided here.
"""
import glob
import os
from fractions import Fraction


def corpus_dir():
    return os.environ.get("GANNONHOEHN_DIR")


def _parse_std(path):
    """A .std file as {tag: [lines]} / {tag: {subtag: [lines]}} (tags = %..., subtags = %%...)."""
    rec, tag, sub = {}, None, None
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("%%"):
            sub = line[2:].strip()
            if not isinstance(rec.get(tag), dict):
                rec[tag] = {}
            rec[tag].setdefault(sub, [])
        elif line.startswith("%"):
            tag, sub = line[1:].strip(), None
            rec.setdefault(tag, [])
        elif tag is not None:
            (rec[tag][sub] if sub is not None else rec[tag]).append(line)
    return rec


def _fractions(lines):
    toks = [t.strip() for t in ",".join(lines).split(",") if t.strip()]
    return [Fraction(t) for t in toks]


def _floats(lines):
    toks = [t.strip() for t in ",".join(lines).split(",") if t.strip()]
    return [float(t) for t in toks]


def record(path):
    """One GH object as a structured record; None (with reason) if it lacks the simple-object data."""
    r = _parse_std(path)
    simple = r.get("simple")
    if not isinstance(simple, dict) or "weights" not in simple:
        return None, "no %simple/%%weights block"
    try:
        rid = r.get("id", ["?"])[0]
        weights = _fractions(simple["weights"])
        num = int(simple.get("number", [str(len(weights))])[0])
        cc = Fraction(r.get("central_charge", ["0"])[0])
    except Exception as exc:                               # noqa: BLE001  (malformed -> skip, listed)
        return None, "parse: %s" % exc
    try:                                                   # qdims may be SYMBOLIC (Sqrt[2], 2*Cos[Pi/7]);
        qdims = _floats(simple.get("qdims", []))           # the fingerprint match doesn't need them --
    except Exception:                                      # noqa: BLE001  keep the record, qdims raw
        qdims = []
    src = " ".join(r.get("source", []))
    modular = r.get("modular")                             # S-LEVEL data (raw Mathematica strings; the
    s_raw = modular.get("S") if isinstance(modular, dict) else None    # gh_s_level lane evaluates them)
    return {
        "id": rid, "file": os.path.basename(path), "rank": num,
        "weights": weights, "qdims": qdims, "c": cc,
        "conjugate": r.get("conjugate", [""])[0].split()[0] if r.get("conjugate") else "",
        "properties": r.get("properties", []),
        "kac_common_mode": ("Kac" in src) or ("Schelleken" in src) or rid.startswith("km"),
        "source": src,
        # raw S-level payload (only 7/476 records carry %modular/%%S; 401 carry qdims, 472 discriminant)
        "s_raw": s_raw,                                    # list of row lines (order = %%weights order)
        "qdims_raw": simple.get("qdims", []),
        "discriminant_raw": r.get("discriminant", []),
        "simple_note": simple.get("note", []),             # GH's own caveats (e.g. 3fieldsx: "order may
    }, None                                                # be wrong, missprint in RSW")


def load_all(root):
    recs, skipped = {}, []
    for path in sorted(glob.glob(os.path.join(root, "*.std"))):
        rec, why = record(path)
        if rec is None:
            skipped.append((os.path.basename(path), why))
        else:
            recs[rec["id"]] = rec
    return recs, skipped


def _h_fp(weights):
    """Twist fingerprint: sorted multiset of h mod 1 (rounded 5dp) -- the shared matcher convention."""
    return tuple(sorted(round(float(h % 1), 5) for h in weights))


def selfcheck(recs):
    """GH-internal mechanical consistency; every failure is listed, never silently dropped."""
    bad = []
    n_conj = 0
    for rid, r in recs.items():
        if not (r["rank"] == len(r["weights"]) and (not r["qdims"] or r["rank"] == len(r["qdims"]))):
            bad.append((rid, "rank=%d != #weights=%d / #qdims=%d"
                        % (r["rank"], len(r["weights"]), len(r["qdims"]))))
        if all(h % 1 != 0 for h in r["weights"]):
            bad.append((rid, "no vacuum (no weight = 0 mod 1)"))
        cj = r["conjugate"]
        if cj and cj in recs:
            n_conj += 1
            q = recs[cj]
            if _h_fp([-h for h in r["weights"]]) != _h_fp(q["weights"]):
                bad.append((rid, "conjugate %s weights != -h mod 1" % cj))
            if (r["c"] + q["c"]) % 8 != 0:
                bad.append((rid, "conjugate %s c != -c mod 8 (%s + %s)" % (cj, r["c"], q["c"])))
    return bad, n_conj
