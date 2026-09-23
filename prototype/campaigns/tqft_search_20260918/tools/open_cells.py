"""Post-hoc, authority-free mining of *open braided cells* in the locally cached
AnyonWiki ring list: multiplicity-free fusion rings of rank <= 9 whose BFC
(braided fusion category) flag is blank, i.e. the catalogue records no decision.

For each such ring it reports commutativity (a non-commutative fusion ring admits
no braiding at all, so those cells are closed for a trivial reason), the
Frobenius-Perron dimensions, the global dimension, the group formed by the
invertible objects, and the dimension field generators -- the data needed to
restate the cell as an intrinsic mathematical question for a source-blind
proposer.  Web-cached HTML and floating point only; it decides nothing and is
not evidence.
"""
import json, os, re, sys, itertools
import numpy as np
import match_anyonwiki as M

F = ["FC", "PFC", "UFC", "BFC", "MFC"]

def fpdims(N):
    n = N.shape[0]
    Mm = N.sum(axis=0).astype(float)
    w, v = np.linalg.eig(Mm)
    i = int(np.argmax(w.real)); pf = np.abs(v[:, i].real); pf = pf / pf[0]
    return np.array([sum(N[a, b, 0] * pf[b] for b in range(n)) for a in range(n)])

def invertible_group(N, d):
    n = N.shape[0]
    g = [a for a in range(n) if abs(d[a] - 1) < 1e-9]
    if len(g) <= 1: return "trivial", g
    tab = {(a, b): next(c for c in range(n) if N[a, b, c]) for a in g for b in g}
    abelian = all(tab[(a, b)] == tab[(b, a)] for a in g for b in g)
    order = {}
    for a in g:
        x, k = a, 1
        while x != 0 and k < 100: x = tab[(x, a)]; k += 1
        order[a] = k
    m = len(g); mx = max(order.values())
    if not abelian: name = "nonabelian order %d" % m
    elif mx == m: name = "Z%d" % m
    else: name = "abelian order %d exponent %d" % (m, mx)
    return name, g

def scan():
    rings = json.load(open(os.path.join(M.A, "rings.json")))
    out = []
    for r in rings:
        fl = dict(zip(F, r["flags"]))
        if fl["BFC"] != "" or r["rank"] < 7: continue
        try: N = M.ring_table(r["page"])
        except Exception as e:
            out.append(dict(page=r["page"], error=str(e))); continue
        n = N.shape[0]
        comm = all(np.array_equal(N[a, b], N[b, a]) for a in range(n) for b in range(n))
        d = fpdims(N)
        grp, g = invertible_group(N, d)
        nd = sorted({round(float(x), 6) for x in d if abs(x - 1) > 1e-9})
        out.append(dict(page=r["page"], name=re.sub(r"\\\\[a-zA-Z]+|[\\\\{}$]", "", r["name"])[:60],
                        rank=n, flags=fl, commutative=comm, D2=round(float((d * d).sum()), 5),
                        n_invertible=len(g), invertible_group=grp, nonunit_dims=nd,
                        selfdual=sum(1 for a in range(n) if N[a, a, 0])))
    return out

if __name__ == "__main__":
    rows = [r for r in scan() if "error" not in r]
    live = [r for r in rows if r["commutative"]]
    print("open braided cells (BFC blank) at rank 7-9: %d; commutative (braiding not ruled out): %d"
          % (len(rows), len(live)))
    for r in sorted(live, key=lambda r: (r["D2"], r["rank"])):
        print("rank %d %-14s D2=%-9s FC=%-1s inv=%-18s dims>1=%s  %s"
              % (r["rank"], r["page"], r["D2"], r["flags"]["FC"] or "_",
                 "%s(%d)" % (r["invertible_group"], r["n_invertible"]), r["nonunit_dims"], r["name"]))
    print("\nnon-commutative (no braiding exists, cell closed for a trivial reason): %d"
          % (len(rows) - len(live)))
    for r in sorted(rows, key=lambda r: r["D2"]):
        if not r["commutative"]:
            print("   rank %d %-14s D2=%-9s inv=%s" % (r["rank"], r["page"], r["D2"], r["invertible_group"]))
