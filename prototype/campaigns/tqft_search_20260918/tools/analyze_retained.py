"""Post-hoc, authority-free reading of retained scalar N/F/R roots under dsh run roots.

For every validations/NNNN/SPEC.json it reports rank, Frobenius-Perron dimensions,
global dimension, pointedness, the transparent (Mueger-central) objects computed
from the gauge-invariant monodromy R(a,b,c)*R(b,a,c), invertibility of the
monodromy-weighted S-matrix S~_{ab} = sum_c N_ab^c d_c M_ab^c, fusion rules, and
the worker-ledger identity/outcome/method provenance.  Floating point only; it
decides nothing and is not evidence.
"""
import json, sys, os, glob, cmath
import numpy as np

def literal_value(lit):
    if "rat" in lit:
        p, q = lit["rat"]; return complex(p / q)
    coeffs = lit["coeffs"]                       # ascending
    roots = np.roots(list(reversed(coeffs)))
    roots = sorted(roots, key=lambda z: (round(z.real, 9), round(z.imag, 9)))
    return complex(roots[lit["root_index"] - 1])

def read_root(vroot):
    spec = json.load(open(os.path.join(vroot, "SPEC.json")))
    labels = spec["labels"]; unit = spec["unit"]; idx = {l: i for i, l in enumerate(labels)}
    n = len(labels)
    N = np.zeros((n, n, n), dtype=int)           # N[a,b,c] = N_ab^c
    for a, b, c, m in spec["N"]:
        N[idx[a], idx[b], idx[c]] = m
    Rval = {k: literal_value(v) for k, v in spec["R"].items()}
    u = idx[unit]
    def R(a, b, c):
        if a == u or b == u: return 1.0
        return Rval[labels[a] + "|" + labels[b] + "|" + labels[c]]
    M = N.sum(axis=0).astype(float)              # sum_a N_a
    w, v = np.linalg.eig(M.T)                    # left/right irrelevant for symmetric-ish; use PF on M
    w, v = np.linalg.eig(M)
    i = int(np.argmax(w.real)); pf = np.abs(v[:, i].real); pf = pf / pf[u]
    d = np.array([sum(N[a, b, u] * pf[b] for b in range(n)) for a in range(n)])
    dims = [round(float(x), 6) for x in d]
    D2 = float(sum(x * x for x in d))
    pointed = all(abs(x - 1) < 1e-9 for x in d)
    transparent = []
    for a in range(n):
        ok = True
        for b in range(n):
            for c in range(n):
                if N[a, b, c] and abs(R(a, b, c) * R(b, a, c) - 1) > 1e-8: ok = False
        if ok: transparent.append(labels[a])
    S = np.zeros((n, n), dtype=complex)
    for a in range(n):
        for b in range(n):
            S[a, b] = sum(N[a, b, c] * d[c] * R(a, b, c) * R(b, a, c) for c in range(n) if N[a, b, c])
    sv = np.linalg.svd(S, compute_uv=False)
    nondeg = sv[-1] > 1e-7 * sv[0]
    duals = {labels[a]: next(labels[b] for b in range(n) if N[a, b, u]) for a in range(n)}
    rules = []
    for a in range(n):
        for b in range(a, n):
            if a == u or b == u: continue
            rules.append("%s*%s=%s" % (labels[a], labels[b], "+".join(labels[c] for c in range(n) if N[a, b, c])))
    return dict(rank=n, labels=labels, unit=unit, dims=dims, D2=round(D2, 6), pointed=pointed,
                transparent=transparent, nondegenerate=bool(nondeg), smin_ratio=float(sv[-1] / sv[0]),
                nF=len(spec["F"]), nR=len(spec["R"]), duals=duals, rules=rules,
                ring=spec.get("ring"), cat=spec.get("cat"))

def scan(run_root):
    ledger = json.load(open(os.path.join(run_root, "worker", "ledger.json")))
    cands = {c["candidate_record_id"]: c for c in ledger.get("candidates", [])}
    out = []
    for val in ledger.get("validations", []):
        rec = dict(run=os.path.basename(run_root), ordinal=val["ordinal"], outcome=val["outcome"],
                   stage=val.get("stage"), identity=(val.get("identity") or {}).get("id"),
                   seconds=val.get("seconds"), cpu=val.get("cpu_seconds"))
        c = cands.get(val["candidate_record_id"], {})
        rec.update(method=c.get("method"), version=c.get("version"), experiment=c.get("experiment"),
                   ruleset=c.get("ruleset"))
        vroot = os.path.join(run_root, val.get("retained_root") or "")
        if val.get("retained_root") and os.path.exists(os.path.join(vroot, "SPEC.json")):
            try: rec.update(read_root(vroot))
            except Exception as e: rec["analysis_error"] = repr(e)
        out.append(rec)
    return out

if __name__ == "__main__":
    roots = []
    for arg in sys.argv[1:]:
        if os.path.exists(os.path.join(arg, "worker", "ledger.json")): roots.append(arg)
        else: roots += [r for r in sorted(glob.glob(os.path.join(arg, "*"))) if os.path.exists(os.path.join(r, "worker", "ledger.json"))]
    seen = {}
    for r in roots:
        for rec in scan(r):
            ident = rec.get("identity")
            dup = seen.get(ident) if ident else None
            if ident: seen.setdefault(ident, "%s#%s" % (rec["run"], rec["ordinal"]))
            print("== %s #%s %s stage=%s method=%s v%s exp=%s" % (rec["run"], rec["ordinal"], rec["outcome"], rec.get("stage"), rec.get("method"), rec.get("version"), rec.get("experiment")))
            if rec.get("identity"): print("   identity %s%s" % (rec["identity"][:32], ("  DUPLICATE of " + dup) if dup else ""))
            if "rank" in rec:
                print("   rank %d dims %s D2=%s pointed=%s nondegenerate=%s transparent=%s (smin/smax=%.2e) F=%d R=%d ring=%s cat=%s" % (
                    rec["rank"], rec["dims"], rec["D2"], rec["pointed"], rec["nondegenerate"], rec["transparent"], rec["smin_ratio"], rec["nF"], rec["nR"], rec["ring"], rec["cat"]))
                print("   rules: " + "; ".join(rec["rules"])[:1500])
            if rec.get("analysis_error"): print("   analysis_error", rec["analysis_error"])


# ---- structural placement helpers (rank > 9, where AnyonWiki lists no rings) ----
def _closed_subring(N, S, u):
    """S (set of label indices containing u) is closed under fusion and duals."""
    for a in S:
        for b in S:
            for c in range(N.shape[0]):
                if N[a, b, c] and c not in S: return False
    return True

def product_decompositions(N, u):
    """All ways the fusion ring splits as S x T with S∩T={u}, every label = s*t uniquely, and N factorising."""
    n = N.shape[0]; found = []
    others = [i for i in range(n) if i != u]
    from itertools import combinations
    for k in range(1, len(others)):
        for comb in combinations(others, k):
            S = set(comb) | {u}
            if not _closed_subring(N, S, u): continue
            # T candidates: labels commuting-product-wise; try the complement closure
            T = {u} | {i for i in others if i not in S}
            if len(S) * len(T) != n or not _closed_subring(N, T, u): continue
            ok = True; prod = {}
            for s in S:
                for t in T:
                    cs = [c for c in range(n) if N[s, t, c]]
                    if len(cs) != 1 or cs[0] in prod.values() and (s, t) not in prod: ok = False; break
                    prod[(s, t)] = cs[0]
                if not ok: break
            if not ok or len(set(prod.values())) != n: continue
            inv = {v: k2 for k2, v in prod.items()}
            for a in range(n):
                for b in range(n):
                    (s1, t1), (s2, t2) = inv[a], inv[b]
                    for c in range(n):
                        s3, t3 = inv[c]
                        if N[a, b, c] != N[s1, s2, s3] * N[t1, t2, t3]: ok = False; break
                    if not ok: break
                if not ok: break
            if ok: found.append((sorted(S), sorted(T)))
    return found

def placement(vroot):
    spec = json.load(open(os.path.join(vroot, "SPEC.json")))
    labels = spec["labels"]; idx = {l: i for i, l in enumerate(labels)}; n = len(labels); u = idx[spec["unit"]]
    N = np.zeros((n, n, n), dtype=int)
    for a, b, c, m in spec["N"]: N[idx[a], idx[b], idx[c]] = m
    M = N.sum(axis=0).astype(float); w, v = np.linalg.eig(M); i = int(np.argmax(w.real)); pf = np.abs(v[:, i].real); pf = pf / pf[u]
    d = np.array([sum(N[a, b, u] * pf[b] for b in range(n)) for a in range(n)])
    invertible = [labels[a] for a in range(n) if abs(d[a] - 1) < 1e-9]
    decomp = product_decompositions(N, u)
    return dict(rank=n, dims=sorted(round(float(x), 5) for x in d), D2=round(float((d * d).sum()), 5), invertibles=invertible,
                product_splits=[([labels[a] for a in S], [labels[b] for b in T]) for S, T in decomp])
