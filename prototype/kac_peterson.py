"""kac_peterson: exact-margin WZW modular data from the Kac-Peterson formula (G2 family).

A DETERMINATION STATION, not a certificate lane: it settles window-attribution questions
(does this affine object's fusion ring carry multiplicity?) with an independent recompute --
S from the Kac-Peterson Weyl sum, N from Verlinde, at 60-digit precision with a 1e-30
integer-rounding margin (30 orders below tolerance; unitarity checked to the same margin).
The emitted fixture is consumed by union_ledger's wall attribution; the ledger never
re-litigates a determination this station made.

Conventions (G2): alpha1 LONG (d1=1), alpha2 SHORT (d2=1/3); Cartan [[2,-1],[-3,2]];
Gram [[2,-1],[-1,2/3]] on the root basis; theta = 2a1+3a2 = Lambda1; h_dual = 4;
level-k integrable weights (m1,m2): 2*m1+m2 <= k; kappa = k + 4.
Identity cross-check against the GH record (twist multiset mod 1, qdims) runs when
GANNONHOEHN_DIR is set; the fixture records both sides.

Usage: python3 kac_peterson.py            emit fixtures/kac_peterson_mult.json (G2 level 3)
"""
import json
import os
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 60
_HERE = os.path.dirname(os.path.abspath(__file__))
TOL = mp.mpf("1e-30")

GRAM = [[F(2), F(-1)], [F(-1), F(2, 3)]]
RHO = (F(3), F(5))                                         # to_roots(1, 1)


def _ip(u, v):
    return sum(GRAM[i][j] * u[i] * v[j] for i in range(2) for j in range(2))


def _to_roots(m1, m2):
    return (F(2 * m1 + m2), F(3 * m1 + 2 * m2))


def _s1(c):
    m = 2 * c[0] - c[1]
    return (c[0] - m, c[1])


def _s2(c):
    m = -3 * c[0] + 2 * c[1]
    return (c[0], c[1] - m)


def _weyl_words():
    """Closure of {s1, s2} acting on a generic probe; G2 gives exactly 12 words."""
    def act(word, c):
        for g in reversed(word):
            c = _s1(c) if g == 1 else _s2(c)
        return c
    probe = (F(1, 7), F(1, 11))
    seen, words, frontier = set(), [], [()]
    while frontier:
        nxt = []
        for w in frontier:
            img = act(w, probe)
            if img not in seen:
                seen.add(img)
                words.append(w)
                nxt += [w + (1,), w + (2,)]
        frontier = nxt
    assert len(words) == 12, len(words)
    return words


def g2_modular_data(k):
    """(weights, twists, S) for affine G2 at level k; S unitary to TOL."""
    kappa = F(k + 4)
    weights = [(a, b) for a in range(k + 1) for b in range(k + 1) if 2 * a + b <= k]
    weights.sort()
    coords = [_to_roots(*m) for m in weights]
    twists = [_ip(c, (c[0] + 2 * RHO[0], c[1] + 2 * RHO[1])) / (2 * kappa) for c in coords]
    words = _weyl_words()

    def act(word, c):
        for g in reversed(word):
            c = _s1(c) if g == 1 else _s2(c)
        return c

    def phase(x):
        return mp.e ** (-2j * mp.pi * mp.mpf(x.numerator) / mp.mpf(x.denominator))

    def stilde(la, mu):
        a = (la[0] + RHO[0], la[1] + RHO[1])
        b = (mu[0] + RHO[0], mu[1] + RHO[1])
        return sum((-1) ** len(w) * phase(_ip(act(w, a), b) / kappa) for w in words)

    n = len(coords)
    St = [[stilde(coords[i], coords[j]) for j in range(n)] for i in range(n)]
    norm = mp.sqrt(sum(abs(St[0][j]) ** 2 for j in range(n)))
    S = [[St[i][j] / norm for j in range(n)] for i in range(n)]
    uerr = max(abs(sum(S[i][x] * mp.conj(S[j][x]) for x in range(n)) - (1 if i == j else 0))
               for i in range(n) for j in range(n))
    assert uerr < TOL, "unitarity failed: %s" % mp.nstr(uerr, 5)
    return weights, twists, S, uerr


def verlinde(S):
    """Integer N from unitary S (unit object = index 0); asserts the 1e-30 margin."""
    n = len(S)
    N, maxdev = {}, mp.mpf(0)
    for a in range(n):
        for b in range(n):
            for c in range(n):
                z = sum(S[a][x] * S[b][x] * mp.conj(S[c][x]) / S[0][x] for x in range(n))
                kk = int(mp.nint(mp.re(z)))
                dev = max(abs(mp.re(z) - kk), abs(mp.im(z)))
                maxdev = max(maxdev, dev)
                assert dev < TOL and kk >= 0, (a, b, c, mp.nstr(z, 5))
                if kk:
                    N[(a, b, c)] = kk
    return N, maxdev


def _gh_crosscheck(twists, S):
    """Identity check vs GH kmG2_3 when the corpus is available; None when it is not."""
    if not os.environ.get("GANNONHOEHN_DIR"):
        return None
    import db_gannonhoehn as GH
    recs, _ = GH.load_all(GH.corpus_dir())
    r = recs.get("kmG2_3")
    if not r:
        return {"status": "GH record kmG2_3 absent"}
    ours_h = sorted(str(t - int(t)) for t in twists)
    theirs_h = sorted(str(F(w)) for w in r["weights"])
    n = len(S)
    ours_qd = sorted(float(mp.re(S[0][j] / S[0][0])) for j in range(n))
    theirs_qd = sorted(r["qdims"]) if r["qdims"] else None
    qd_ok = (theirs_qd is not None
             and max(abs(a - b) for a, b in zip(ours_qd, theirs_qd)) < 1e-9)
    return {"gh_id": "kmG2_3", "twists_mod1_ours": ours_h, "twists_mod1_gh": theirs_h,
            "twists_match": ours_h == theirs_h, "qdims_match": bool(qd_ok)}


def main():
    weights, twists, S, uerr = g2_modular_data(3)
    N, maxdev = verlinde(S)
    maxN = max(N.values())
    mult = sorted([list(a) for a in (wa, wb, wc)] + [n]
                  for (a, b, c), n in N.items() if n > 1
                  for wa, wb, wc in [(weights[a], weights[b], weights[c])])
    doc = {
        "schema": "kac-peterson-mult@v1",
        "object": {"family": "G2", "level": 3, "rank": len(weights),
                   "ids": ["GH:kmG2_3", "KAC:(G2)_3"]},
        "determination": {
            "max_multiplicity": maxN,
            "multiplicity_triples": mult,
            "nonzero_N": len(N),
            "window_attribution": "out-of-window:multiplicity (D3 release, milestone B)"
                                  if maxN > 1 else "in-window:multiplicity-free",
        },
        "checks": {"unitarity_maxerr": mp.nstr(uerr, 3),
                   "verlinde_int_maxdev": mp.nstr(maxdev, 3),
                   "precision_dps": mp.mp.dps, "tolerance": "1e-30",
                   "gh_identity": _gh_crosscheck(twists, S)},
        "twists": [str(t) for t in twists],
        "weights": [list(w) for w in weights],
    }
    out = os.path.join(_HERE, "fixtures", "kac_peterson_mult.json")
    json.dump(doc, open(out, "w"), indent=1, sort_keys=True)
    print("(G2)_3: max multiplicity %d  (%d nonzero N; unitarity %s; int dev %s)"
          % (maxN, len(N), doc["checks"]["unitarity_maxerr"],
             doc["checks"]["verlinde_int_maxdev"]))
    print("wrote", out)


if __name__ == "__main__":
    main()
