"""Released L0 canon <-> corpus reconciliation (task #46's validation annex):
does our independently replayed ring list per rank exactly match AnyonWiki's,
up to ring isomorphism?

Both sides are pushed through the SAME canonical key (Enumerate.canonical_key semantics,
re-implemented here in Python for the corpus side -- an intentional second implementation of the
canonicalization, so a key bug on either side surfaces as a mismatch): key = (pair_count,
lex-min cell vector over all duality-layout-compatible relabelings). Any diff is a FINDING:
either our pruning is unsound / canonicity wrong, or the corpus list has a gap or duplicate.

Usage: python3 enum_reconcile.py <rings_dir> <lo-hi>     (env: ANYONWIKI_DIR)
Writes fixtures/enumerator_reconciliation.json.
"""
import itertools
import json
import os
import sys

import category_l0_release as CANON
import db_anyonwiki as AW
import db_numeric_categories as DNC

_HERE = os.path.dirname(os.path.abspath(__file__))


def corpus_rings(rank):
    """AnyonWiki rings of a rank via the ESTABLISHED parser (the 353/353 campaign's
    db_anyonwiki.parse_ring -- covers rings with or without NumericCategories data; the earlier
    structconst-only loader silently missed 5 rank-5 rings, a reconciler bug caught BY the
    reconciliation itself). parse_ring labels are 0-based; shift to 1-based (unit = 1)."""
    root = AW.corpus_dir()
    frdir = os.path.join(root, "data", "FusionRings")
    out = {}
    for ring in sorted(os.listdir(frdir)):
        if not ring.startswith("FR_%d_1_" % rank):
            continue
        rec = AW.parse_ring(os.path.join(frdir, ring))
        N = {(a + 1, b + 1, c + 1): m for (a, b, c), m in rec["N"].items() if m}
        if any(m > 1 for m in N.values()):
            continue                                       # mult>1 rings are outside the v1 enumerator scope
        out[ring] = N
    return out


def dual_of(n, N):
    d = {1: 1}
    for a in range(2, n + 1):
        st = [b for b in range(2, n + 1) if N.get((a, b, 1), 0) == 1]
        if len(st) != 1:
            return None
        d[a] = st[0]
    return d


def layout(n, p):
    s = (n - 1) - 2 * p
    d = list(range(n + 1))                                 # 1-indexed; d[0] unused
    base = 1 + s
    for k in range(1, p + 1):
        i, j = base + 2 * k - 1, base + 2 * k
        d[i], d[j] = j, i
    return d


def canonical_key(n, N):
    d = dual_of(n, N)
    if d is None:
        return None
    selfd = [a for a in range(2, n + 1) if d[a] == a]
    pairs = [(a, d[a]) for a in range(2, n + 1) if d[a] > a]
    p = len(pairs)
    lay = layout(n, p)
    selfd_dst = [a for a in range(2, n + 1) if lay[a] == a]
    pairs_dst = [(a, lay[a]) for a in range(2, n + 1) if lay[a] > a]
    best = None
    for sp in itertools.permutations(selfd_dst):
        for pp in itertools.permutations(range(p)):
            for mask in range(1 << p):
                sig = {1: 1}
                for i, a in enumerate(selfd):
                    sig[a] = sp[i]
                for i, (a, b) in enumerate(pairs):
                    ta, tb = pairs_dst[pp[i]]
                    if (mask >> i) & 1:
                        ta, tb = tb, ta
                    sig[a], sig[b] = ta, tb
                inv = {v: k for k, v in sig.items()}
                vec = tuple(N.get((inv[a], inv[b], inv[c]), 0)
                            for a in range(2, n + 1) for b in range(2, n + 1) for c in range(2, n + 1))
                if best is None or vec < best:
                    best = vec
    return (p, best)


def main(rings_dir, lo, hi):
    rings_dir = os.path.realpath(rings_dir)
    if os.path.basename(rings_dir) != "rings":
        raise ValueError("reconciliation input must be the repository rings tree")
    _canon_manifest, canon_documents = CANON.load_canon(
        os.path.dirname(rings_dir))
    if not set(range(lo, hi + 1)) <= set(canon_documents):
        raise ValueError("reconciliation window exceeds the released L0 canon")
    report = {"schema": "enum-reconciliation@v1", "ranks": {}}
    ok_all = True
    for n in range(lo, hi + 1):
        doc = canon_documents[n]
        ours = {}
        for r in doc["replay"]["rings"]:
            key = (r["pair_count"], tuple(r["canonical_cellvec"]))
            assert key not in ours, "ENUMERATOR DUPLICATE at rank %d" % n
            ours[key] = True
        corp = corpus_rings(n)
        theirs = {}
        dup = []
        for rid, N in corp.items():
            key = canonical_key(n, N)
            if key in theirs:
                dup.append((theirs[key], rid))
            theirs[key] = rid
        only_ours = [k for k in ours if k not in theirs]
        only_theirs = [rid for k, rid in theirs.items() if k not in ours]
        row = {"our_count": len(ours), "corpus_count": len(corp),
               "corpus_distinct": len(theirs), "corpus_internal_duplicates": dup,
               "only_ours": len(only_ours), "only_theirs": sorted(only_theirs),
               "match": not only_ours and not only_theirs}
        ok_all = ok_all and row["match"]
        report["ranks"][str(n)] = row
        print("rank %d: ours=%d corpus=%d distinct=%d  %s" %
              (n, len(ours), len(corp), len(theirs),
               "EXACT MATCH" if row["match"] else "MISMATCH only_ours=%d only_theirs=%s" %
               (len(only_ours), sorted(only_theirs))))
    report["all_match"] = ok_all
    out = os.path.join(_HERE, "fixtures", "enumerator_reconciliation.json")
    json.dump(report, open(out, "w"), indent=1, sort_keys=True)
    print("wrote", os.path.relpath(out, _HERE))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], *map(int, sys.argv[2].split("-"))))
