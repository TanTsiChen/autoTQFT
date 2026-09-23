"""Post-hoc, authority-free matching of a retained scalar presentation's fusion ring
against the locally cached AnyonWiki ring list (ranks <= 9) by fusion-rule isomorphism.

Usage: python match_anyonwiki.py <validation root with SPEC.json> [...]
Prints the matching FR page(s), the AnyonWiki flags FC/PFC/UFC/BFC/MFC and, for rank <= 7,
the catalogued categories of that ring with braided/unitary/spherical/ribbon/modular marks.
Floating point and web-cached HTML only; it decides nothing.
"""
import json, os, re, sys, itertools, html, urllib.request
import numpy as np
A = os.path.join(os.environ.get("AUTOTQFT_WORK", os.path.expanduser("~/autoTQFT-data/work")), "tqft-search", "anyonwiki")
RINGS = json.load(open(os.path.join(A, "rings.json")))
CATS = json.load(open(os.path.join(A, "categories.json")))

def page(fr):
    p = os.path.join(A, fr + ".html")
    if not os.path.exists(p):
        urllib.request.urlretrieve("https://anyonwiki.github.io/pages/FRPages/%s.html" % fr, p)
    return open(p).read()

def ring_table(fr):
    t = page(fr)
    m = re.search(r"\\begin\{array\}.*?\\hline(.*?)\\hline", t, flags=re.S)
    rows = [r for r in m.group(1).split("\\\\") if r.strip()]
    n = len(rows); N = np.zeros((n, n, n), dtype=int)
    for i, row in enumerate(rows):
        ents = row.split("&")
        assert len(ents) == n, (fr, len(ents), n)
        for j, e in enumerate(ents):
            for k in re.findall(r"\\mathbf\{(\d+)\}", e):
                N[i, j, int(k) - 1] += 1
    return N

def spec_N(vroot):
    spec = json.load(open(os.path.join(vroot, "SPEC.json")))
    labels = spec["labels"]; idx = {l: i for i, l in enumerate(labels)}; n = len(labels)
    N = np.zeros((n, n, n), dtype=int)
    for a, b, c, m in spec["N"]: N[idx[a], idx[b], idx[c]] = m
    u = idx[spec["unit"]]
    if u != 0:                     # move the unit to position 0 (AnyonWiki convention)
        perm = [u] + [i for i in range(n) if i != u]
        N = N[np.ix_(perm, perm, perm)]
    return N

def dims(N):
    n = N.shape[0]; M = N.sum(axis=0).astype(float)
    w, v = np.linalg.eig(M); i = int(np.argmax(w.real)); pf = np.abs(v[:, i].real); pf = pf / pf[0]
    return np.array([sum(N[a, b, 0] * pf[b] for b in range(n)) for a in range(n)])

def isomorphic(N1, N2):
    n = N1.shape[0]
    if N2.shape[0] != n: return None
    d1, d2 = dims(N1), dims(N2)
    if sorted(np.round(d1, 6)) != sorted(np.round(d2, 6)): return None
    # invariants to prune: dim, self-dual, number of channels
    def inv(N, d): return [(round(d[a], 6), int(N[a, a, 0]), int(N[a].sum())) for a in range(n)]
    i1, i2 = inv(N1, d1), inv(N2, d2)
    classes = {}
    for a in range(n): classes.setdefault(i1[a], []).append(a)
    targets = {}
    for a in range(n): targets.setdefault(i2[a], []).append(a)
    if set(classes) != set(targets) or any(len(classes[k]) != len(targets[k]) for k in classes): return None
    keys = list(classes)
    def rec(ki, perm):
        if ki == len(keys):
            p = [None] * n
            for k in keys:
                for a, b in zip(classes[k], perm[k]): p[a] = b
            p = np.array(p)
            return p if np.array_equal(N1, N2[np.ix_(p, p, p)]) else None
        for choice in itertools.permutations(targets[keys[ki]]):
            perm[keys[ki]] = choice
            r = rec(ki + 1, perm)
            if r is not None: return r
        return None
    return rec(0, {})

def match(vroot):
    N = spec_N(vroot); n = N.shape[0]; D2 = float((dims(N) ** 2).sum())
    out = []
    for r in RINGS:
        if r["rank"] != n or abs(r["D2"] - D2) > 2e-3: continue
        try: Nr = ring_table(r["page"])
        except Exception as e: out.append((r["page"], "table-parse-error " + repr(e))); continue
        p = isomorphic(N, Nr)
        if p is not None:
            cats = [c for c in CATS if c["ring"] == r["page"]]
            out.append(dict(page=r["page"], name=r["name"], flags=dict(zip(["FC", "PFC", "UFC", "BFC", "MFC"], r["flags"])), perm=p.tolist(),
                            categories=[dict(formal=c["formal"], braided=c["braided"], unitary=c["unitary"], spherical=c["spherical"], ribbon=c["ribbon"], modular=c["modular"]) for c in cats]))
    return dict(rank=n, D2=round(D2, 4), matches=out)

if __name__ == "__main__":
    for v in sys.argv[1:]:
        r = match(v)
        print("== %s rank %d D2=%s" % (v, r["rank"], r["D2"]))
        if not r["matches"]: print("   no AnyonWiki ring match (rank > 9, or ring absent from the cached list)")
        for m in r["matches"]:
            if isinstance(m, tuple): print("  ", m); continue
            print("   %s %s flags=%s" % (m["page"], m["name"][:60], m["flags"]))
            for c in m["categories"]:
                print("      %s braided=%s unitary=%s spherical=%s ribbon=%s modular=%s" % (c["formal"], c["braided"], c["unitary"], c["spherical"], c["ribbon"], c["modular"]))
