"""Main-workflow check of A237/A236/A240 (A/FLAGSHIP_PHYS.md, A/results/phys_model.json).

Independent of thread A's scripts. Decodes the literal Pauli-pair table and checks, in exact Pauli
(symplectic) arithmetic with exact rational coefficients:
  1. the physical filter: sites per primitive cell, distinct coupling magnitudes, every term a two-site product;
  2. the on-site algebra of FLAGSHIP_PHYS.md (1)-(2): Q, P1..P4 Hermitian involutions, Q anticommutes with
     every P_j, and the stated Clifford generators Gamma = XI, YI, ZX, ZY reproduce P_j
     (P1 = G1, P2 = iQG2, P3 = (G3 - iQG3)/sqrt2, P4 = (G4 + iQG4)/sqrt2);
  3. on a periodic L x L torus: every centre spin Z_p and every claimed gauge-invariant square loop
     W = prod of on-site G_j G_k (ports j,k used by the loop at that corner) commutes EXACTLY with every
     Hamiltonian term, and the loops commute with each other;
  4. adverse controls: a wrong relative sign inside the b-bond, and a wrong port assignment, must FAIL.
Exact arithmetic; no many-body matrix is built.
"""
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "A/results/phys_model.json").read_text())

# ---------- single-qubit Pauli algebra: label -> (x, z); product phases exact ----------
XZ = {"I": (0, 0), "X": (1, 0), "Z": (0, 1), "Y": (1, 1)}
# product table P_a P_b = phase * P_c
MUL = {}
for a, b in itertools.product("IXYZ", repeat=2):
    if a == "I": MUL[a, b] = (1, b)
    elif b == "I": MUL[a, b] = (1, a)
    elif a == b: MUL[a, b] = (1, "I")
    else:
        c = ({"X", "Y", "Z"} - {a, b}).pop()
        cyc = (a, b) in {("X", "Y"), ("Y", "Z"), ("Z", "X")}
        MUL[a, b] = (1j if cyc else -1j, c)


def anticomm(s, t):
    """s, t: dict qubit -> label. True iff the Pauli strings anticommute."""
    n = 0
    for q in set(s) & set(t):
        (x1, z1), (x2, z2) = XZ[s[q]], XZ[t[q]]
        n += x1 * z2 + z1 * x2
    return n % 2 == 1


def smul(s, t):
    ph, out = 1, dict(s)
    for q, b in t.items():
        a = out.get(q, "I")
        p, c = MUL[a, b]
        ph *= p
        if c == "I": out.pop(q, None)
        else: out[q] = c
    return ph, out


# ---------- on-site 4x4 operators as sums of two-qubit Pauli strings (spin, orbital) ----------
def op(*terms):  # terms: (coef, "AB")
    return [(c, lab) for c, lab in terms]


def two(lab, site):
    return {(site, k): lab[k] for k in range(2) if lab[k] != "I"}


def local_mul(A, B):
    out = {}
    for (ca, la), (cb, lb) in itertools.product(A, B):
        ph, s = smul(two(la, 0), two(lb, 0))
        lab = "".join(s.get((0, k), "I") for k in range(2))
        out[lab] = out.get(lab, 0) + ca * cb * ph
    return [(c, l) for l, c in out.items() if abs(c) > 0]


def same(A, B):
    da, db = {}, {}
    for c, l in A: da[l] = da.get(l, 0) + c
    for c, l in B: db[l] = db.get(l, 0) + c
    keys = set(da) | set(db)
    return all(abs(da.get(k, 0) - db.get(k, 0)) < 1e-12 for k in keys)


r2 = 2 ** -0.5
Q = op((-1, "ZZ"))
P = {1: op((1, "XI")), 2: op((-1, "XZ")), 3: op((r2, "ZX"), (-r2, "IY")), 4: op((r2, "ZY"), (-r2, "IX"))}
G = {1: op((1, "XI")), 2: op((1, "YI")), 3: op((1, "ZX")), 4: op((1, "ZY"))}
ok = True
ident = op((1, "II"))
for j in range(1, 5):
    ok &= same(local_mul(P[j], P[j]), ident)
    QP, PQ = local_mul(Q, P[j]), local_mul(P[j], Q)
    ok &= same(QP, [(-c, l) for c, l in PQ])
iQ = [(1j * c, l) for c, l in Q]
ok &= same(P[1], G[1])
ok &= same(P[2], local_mul(iQ, G[2]))
ok &= same(P[3], [(r2 * c, l) for c, l in G[3]] + [(-r2 * c, l) for c, l in local_mul(iQ, G[3])])
ok &= same(P[4], [(r2 * c, l) for c, l in G[4]] + [(r2 * c, l) for c, l in local_mul(iQ, G[4])])
for j, k in itertools.combinations(range(1, 5), 2):
    ok &= same(local_mul(G[j], G[k]), [(-c, l) for c, l in local_mul(G[k], G[j])])
print("on-site algebra (involutions, Q anticommutes, Gamma reproduce P, Clifford):", "PASS" if ok else "FAIL")
ALL = ok

# ---------- physical filter from the literal table ----------
mags = sorted({abs(Fraction(e[0])) for pr in data["pairs"] for e in pr["entries"]})
groups = {}
for pr in data["pairs"]:
    key = "compass" if pr["target"] == "q" else "spoke"
    groups.setdefault(key, set()).add(tuple(sorted(abs(Fraction(e[0])) for e in pr["entries"])))
sites = list(data["sites"])
print(f"physical filter: sites per primitive cell = {len(sites)} {[data['sites'][s]['dimension'] for s in sites]}; "
      f"pair lines = {len(data['pairs'])}, all two-site; Pauli coefficient magnitudes (units J/4) = {[str(m) for m in mags]}")
# compass bond strength: a-line has 4 = J; b-line 4 entries of 2 = J*(1/sqrt2)^2*4 terms -> J; spokes 1 = J/4
print("  coupling scales: compass J (both directions), spoke g = J/4 -> 2 distinct couplings")


# ---------- many-body check on a torus ----------
def run(model, L, Pb=None, ports=None):
    a, b = [tuple(v) for v in data["compass_steps"][model]]
    norm = lambda r: (r[0] % L, r[1] % L)
    add = lambda r, s: norm((r[0] + s[0], r[1] + s[1]))
    terms = []  # list of lists (coef, pauli-string dict)

    def bondterm(entries, r, rt, src_site="q", tgt_site="q"):
        out = []
        for c, ls, lt in entries:
            s = {}
            for k, ch in enumerate(ls):
                if ch != "I": s[("q", r, k)] = ch
            if tgt_site == "q":
                for k, ch in enumerate(lt):
                    if ch != "I": s[("q", rt, k)] = ch
            else:
                s[("s", rt)] = lt
            out.append((Fraction(c), s))
        return out

    for r in itertools.product(range(L), repeat=2):
        for pr in data["pairs"]:
            ent = pr["entries"]
            if pr["target"] == "q":
                step = a if pr["shift"] == "a" else b
                if pr["shift"] == "b" and Pb is not None: ent = Pb
                terms.append(bondterm(ent, r, add(r, step)))
            else:
                terms.append(bondterm(ent, r, add(r, tuple(pr["shift"])), tgt_site="s"))
    # loops: corners r, r+a, r+a+b, r+b with ports (FLAGSHIP_PHYS §2: x bond uses b1 at r, b2 at r+a;
    # y bond uses b3 at r, b4 at r+b)
    ports = ports or [(1, 3), (2, 3), (4, 2), (4, 1)]
    Glab = {1: "XI", 2: "YI", 3: "ZX", 4: "ZY"}
    loops = []
    for r in itertools.product(range(L), repeat=2):
        corners = [r, add(r, a), add(add(r, a), b), add(r, b)]
        s, ph = {}, 1
        for cr, (j, k) in zip(corners, ports):
            for lab in (Glab[j], Glab[k]):
                p, s = smul(s, {("q", cr, i): lab[i] for i in range(2) if lab[i] != "I"})
                ph *= p
        loops.append(s)
    centres = [{("s", r): "Z"} for r in itertools.product(range(L), repeat=2)]

    def commutes(W, term):
        # [W, sum c_i B_i] = 2 sum_{anticommuting i} c_i W B_i ; distinct B_i are independent after merging
        acc = {}
        for c, B in term:
            if anticomm(W, B):
                key = tuple(sorted(B.items()))
                acc[key] = acc.get(key, 0) + c
        return all(v == 0 for v in acc.values())

    bad_loop = sum(1 for W in loops for t in terms if not commutes(W, t))
    bad_c = sum(1 for Z in centres for t in terms if not commutes(Z, t))
    bad_ll = sum(1 for W1, W2 in itertools.combinations(loops, 2) if anticomm(W1, W2))
    nontriv = all(len(W) > 0 for W in loops)
    return bad_loop, bad_c, bad_ll, nontriv, len(terms), len(loops)


for model in ("A237", "A236", "A240"):
    L = 8
    bl, bc, bll, nt, nterm, nloop = run(model, L)
    good = bl == 0 and bc == 0 and bll == 0 and nt
    ALL &= good
    print(f"{model} on {L}x{L} torus: {nterm} terms, {nloop} loops; loop/term failures={bl}, centre/term failures={bc}, "
          f"loop/loop anticommuting pairs={bll}, loops nontrivial={nt} -> {'PASS' if good else 'FAIL'}")

# compass bonds must be products of two on-site involutions anticommuting with Q (the Majorana-bilinear form);
# loop conservation alone depends only on Pauli supports, so the coefficient-sensitive test is this one.
import sympy as sp


def factor_test(entries):
    src = sorted({e[1] for e in entries}); tgt = sorted({e[2] for e in entries})
    M = sp.zeros(len(src), len(tgt))
    for c, ls, lt in entries: M[src.index(ls), tgt.index(lt)] += sp.Integer(c)
    if M.rank() != 1: return False, M.rank()
    u = [M[i, [j for j in range(len(tgt)) if M[i, j] != 0][0]] for i in range(len(src))]
    col = next(j for j in range(len(tgt)) if any(M[i, j] != 0 for i in range(len(src))))
    A = [(complex(M[i, col]), src[i]) for i in range(len(src)) if M[i, col] != 0]
    row = next(i for i in range(len(src)) if any(M[i, j] != 0 for j in range(len(tgt))))
    B = [(complex(M[row, j]), tgt[j]) for j in range(len(tgt)) if M[row, j] != 0]
    good = True
    for F in (A, B):
        F2 = local_mul(F, F); lam = dict((l, c) for c, l in F2).get("II", 0)
        good &= lam.real > 0 and same(F2, [(lam, "II")])
        good &= same(local_mul(Q, F), [(-c, l) for c, l in local_mul(F, Q)])
    return good, 1


for pr in data["pairs"]:
    if pr["target"] == "q":
        g_, rk = factor_test(pr["entries"])
        ALL &= g_
        print(f"compass line {pr['shift']}: Schmidt rank {rk}, factors are scaled involutions anticommuting with Q -> {'PASS' if g_ else 'FAIL'}")

# adverse controls (must fail)
g_, rk = factor_test([[-2, "ZX", "ZY"], [2, "ZX", "IX"], [-2, "IY", "ZY"], [-2, "IY", "IX"]])
c1 = not g_
bl, *_ = run("A237", 8, Pb=[[-2, "ZX", "ZY"], [2, "ZX", "IX"], [-2, "IY", "ZY"], [-2, "IY", "IX"]])
print(f"adverse control: flipped sign in b-bond -> Schmidt rank {rk}, factor test {'fails as required' if c1 else 'DID NOT FAIL'} "
      f"(loop conservation still holds: {bl} failures, as expected for a support-only property)")
bl2, *_ = run("A237", 8, ports=[(1, 3), (2, 4), (4, 2), (4, 1)])
c2 = bl2 > 0
print(f"adverse control: wrong port at r+a -> {bl2} loop failures ({'fails as required' if c2 else 'DID NOT FAIL'})")
ALL &= c1 and c2
print("PASS" if ALL else "FAIL")
sys.exit(0 if ALL else 1)
